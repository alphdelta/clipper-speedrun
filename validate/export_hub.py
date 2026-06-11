"""Expand the chosen hub-graph route into a continuous, minute-by-minute
itinerary (connector repositioning rides + qualifying rides), then INDEPENDENTLY
re-validate every qualifying leg against the raw 511 GTFS (a real active trip on
that agency+route stops near the board hub at the board time and near the alight
hub at the arrival time). Writes itinerary_hub.json."""
import pickle, json, sys
import hubcsa as H
from common import (ID2FILE, reader, active, load, t2m, hav, dt, DATE)
import hubs as Hb

AGENCY_NAME = {
    'santarosa': 'Santa Rosa CityBus', 'smart': 'SMART', 'petaluma': 'Petaluma Transit',
    'sonomacounty': 'Sonoma County Transit', 'vine': 'Napa Valley VINE',
    'vacaville': 'Vacaville City Coach', 'fast': 'FAST', 'soltrans': 'SolTrans',
    'westcat': 'WestCAT', 'ggtransit': 'Golden Gate Transit', 'marin': 'Marin Transit',
    'ggferry': 'Golden Gate Ferry', 'muni': 'Muni', 'sfbayferry': 'SF Bay Ferry',
    'bart': 'BART', 'actransit': 'AC Transit', 'unioncity': 'Union City Transit',
    'dumbarton': 'Dumbarton Express', 'countyconnection': 'County Connection',
    'tridelta': 'Tri Delta Transit', 'wheels': 'Wheels (LAVTA)', 'samtrans': 'SamTrans',
    'caltrain': 'Caltrain', 'vta': 'VTA',
}


def conn_to_dict(ci, role):
    dep, arr, s, d, ag, rn, kind, bn, an = H._conns[ci]
    return {"role": role, "agency": ag, "agency_name": AGENCY_NAME[ag],
            "route": rn, "kind": kind, "from_hub": H._HL[s], "to_hub": H._HL[d],
            "board_stop": bn, "alight_stop": an,
            "dep": dt(dep), "arr": dt(arr), "dep_min": dep, "arr_min": arr}


def build_timeline(route):
    """Interleave connector rides (repositioning) and qualifying legs in order."""
    tl = []
    for leg in route["legs"]:
        for cci in leg["connect"]:
            tl.append(conn_to_dict(cci, "connector"))
        tl.append(conn_to_dict(leg["ci"], "qualify"))
    return tl


# ---- independent GTFS re-validation -------------------------------------------
def hub_stops(ag):
    """stop_id -> hub_idx for this agency (same nearest-hub mapping as hubs.py)."""
    zf = load(ag); m = {}; coords = {}
    for r in reader(zf, 'stops.txt'):
        try:
            la, lo = float(r['stop_lat']), float(r['stop_lon'])
        except (ValueError, KeyError):
            continue
        coords[r['stop_id']] = (la, lo, r.get('stop_name', ''))
        h = Hb._nearest_hub(la, lo)
        if h is not None:
            m[r['stop_id']] = h
    return zf, m, coords


def agency_trips(ag):
    """List of active trips: each [(seq, stop_id, dep_min, arr_min)], plus route name."""
    zf, sh, coords = hub_stops(ag)
    act = active(zf)
    rname = {}
    for r in reader(zf, 'routes.txt'):
        rname[r['route_id']] = (r.get('route_short_name') or r.get('route_long_name') or r['route_id']).strip()
    trip_route = {r['trip_id']: r['route_id'] for r in reader(zf, 'trips.txt') if r['service_id'] in act}
    bytrip = {}
    for r in reader(zf, 'stop_times.txt'):
        tid = r['trip_id']
        if tid not in trip_route:
            continue
        d_ = r.get('departure_time') or r.get('arrival_time')
        a_ = r.get('arrival_time') or r.get('departure_time')
        if not d_ or not a_:
            continue
        try:
            seq = int(r['stop_sequence'])
        except ValueError:
            continue
        bytrip.setdefault(tid, []).append((seq, r['stop_id'], t2m(d_), t2m(a_)))
    zf.close()
    return bytrip, trip_route, rname, sh


def validate_leg(leg, cache):
    """Confirm a real active trip realises this qualifying leg (times mod 1440)."""
    ag = leg["ag"]
    if ag not in cache:
        cache[ag] = agency_trips(ag)
    bytrip, trip_route, rname, sh = cache[ag]
    # GTFS encodes after-midnight service as 24:xx+ (e.g. 1446 == "24:06"),
    # so a leg at clock-time t may appear in the feed as either t or t+1440.
    b0 = leg["board_min"] % 1440
    a0 = leg["arr_min"] % 1440
    btargets = (b0, b0 + 1440)
    atargets = (a0, a0 + 1440)
    bhub, dhub = leg["board_hub"], leg["dest_hub"]
    kind = leg["kind"]

    def near(x, targets):
        return any(abs(x - t) < 0.5 for t in targets)

    for tid, rows in bytrip.items():
        rows = sorted(rows)
        if kind == "ride":
            for i in range(len(rows)):
                if sh.get(rows[i][1]) == bhub and near(rows[i][2], btargets):
                    for j in range(i + 1, len(rows)):
                        if sh.get(rows[j][1]) == dhub and near(rows[j][3], atargets):
                            return True, rname.get(trip_route[tid], '')
        else:  # outback: board at hub, one segment out, walk back
            for i in range(len(rows) - 1):
                if sh.get(rows[i][1]) == bhub and near(rows[i][2], btargets):
                    return True, rname.get(trip_route[tid], '')
    return False, None


def main():
    H.load(days=2)
    route = pickle.load(open(sys.argv[1] if len(sys.argv) > 1 else "best_c1.pkl", "rb"))
    timeline = build_timeline(route)

    # ---- checks
    quals = [l for l in route["legs"]]
    ags = [l["ag"] for l in quals]
    assert len(ags) == 24, f"have {len(ags)} qualifying legs"
    assert len(set(ags)) == 24, f"duplicate/missing agencies: {sorted(ags)}"

    # continuity + buffer: every step boards after the previous step arrives
    prev = None
    for st in timeline:
        if prev is not None:
            assert st["dep_min"] + 1e-6 >= prev["arr_min"], f"time goes backward at {st}"
        prev = st

    # independent GTFS re-validation of qualifying legs
    cache = {}
    results = []
    allok = True
    for l in quals:
        ok, rn = validate_leg(l, cache)
        allok &= ok
        results.append((l["ag"], l["kind"], dt(l["board_min"]), dt(l["arr_min"]), ok))

    print(f"start {dt(route['start_min'])}  finish {dt(route['end_min'])}  "
          f"makespan {route['makespan_h']}h  steps {len(timeline)}")
    print("GTFS re-validation of 24 qualifying legs:")
    for ag, kind, b, a, ok in results:
        print(f"  {'OK ' if ok else 'XX '} {ag:16} {kind:7} {b} -> {a}")
    print("ALL 24 GTFS-VALID" if allok else "SOME LEGS FAILED VALIDATION")

    out = {
        "date": DATE, "start": dt(route["start_min"]), "finish": dt(route["end_min"]),
        "makespan_h": route["makespan_h"], "n_steps": len(timeline),
        "all_gtfs_valid": bool(allok),
        "qualifying_order": [AGENCY_NAME[a] for a in ags],
        "timeline": timeline,
    }
    json.dump(out, open("itinerary_hub.json", "w"), indent=2)
    print("wrote itinerary_hub.json")
    return allok


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
