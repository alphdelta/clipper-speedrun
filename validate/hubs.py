"""Hub graph for the Clipper speedrun (golden's 'agency = edge' model, finer nodes).

Nodes = ~30 real Bay Area transfer hubs. Edges = a real single-vehicle agency
ride between two hubs, extracted from GTFS: any active trip that stops near hub A
(at time dep) and later near hub B (at time arr) yields a directed edge
A->B labeled with that agency+route and real times. Riding the edge both
QUALIFIES that agency and TRANSPORTS you A->B.

Single-city agencies (Santa Rosa CityBus, Petaluma, Vacaville, Union City) operate
within one hub; for them we also emit SELF edges (board, ride one segment out, walk
back to the hub) so they can be qualified in place. Everything is schedule-real."""
import pickle, time
from common import ID2FILE, reader, active, load, t2m, hav

# name: (lat, lon, radius_mi)
HUBS = {
    "SantaRosa":   (38.4380, -122.7150, 0.8),
    "Petaluma":    (38.2480, -122.6360, 0.9),
    "Novato":      (38.1050, -122.5680, 1.2),
    "SanRafael":   (37.9740, -122.5315, 0.8),
    "Larkspur":    (37.9450, -122.5085, 0.7),
    "Sausalito":   (37.8590, -122.4783, 0.7),
    "SF":          (37.7930, -122.3960, 0.7),   # Salesforce/Embarcadero/Ferry Bldg/Muni
    "SFCaltrain":  (37.7766, -122.3949, 0.5),   # 4th & King
    "Napa":        (38.2980, -122.2870, 1.0),
    "Fairfield":   (38.2637, -122.0586, 1.2),
    "Vacaville":   (38.3583, -121.9648, 1.6),   # Vacaville Transportation Center (SolanoExpress)
    "Vallejo":     (38.1015, -122.2650, 1.0),
    "Hercules":    (38.0150, -122.2870, 0.9),
    "ElCerrito":   (37.9255, -122.3170, 0.6),   # El Cerrito del Norte BART
    "Richmond":    (37.9369, -122.3530, 0.7),
    "Oakland":     (37.7995, -122.2745, 0.9),   # 12th St BART + Jack London ferry
    "Berkeley":    (37.8700, -122.2680, 0.7),
    "SanLeandro":  (37.7220, -122.1610, 0.7),
    "Hayward":     (37.6700, -122.0870, 0.8),
    "Fremont":     (37.5575, -121.9765, 1.0),
    "UnionCity":   (37.5910, -122.0175, 0.9),
    "DalyCity":    (37.7060, -122.4690, 0.8),
    "Millbrae":    (37.6000, -122.3870, 0.6),
    "SanMateo":    (37.5680, -122.3240, 1.0),
    "RedwoodCity": (37.4855, -122.2320, 0.9),
    "PaloAlto":    (37.4439, -122.1650, 1.0),
    "MountainView":(37.3947, -122.0760, 0.9),
    "SanJose":     (37.3340, -121.9020, 1.2),   # Diridon + downtown SJ
    "WalnutCreek": (37.9057, -122.0679, 0.8),
    "Concord":     (37.9730, -122.0290, 0.9),
    "PleasantHill":(37.9280, -122.0560, 0.6),
    "Dublin":      (37.7016, -121.8997, 1.0),
    "Antioch":     (37.9959, -121.7810, 1.4),   # Antioch BART + Tri Delta area
    "Pittsburg":   (38.0180, -121.8890, 1.0),
}
HL = list(HUBS.keys())
HIDX = {h: i for i, h in enumerate(HL)}

BUFFER = 6.0          # min transfer buffer when changing vehicles / boarding
WALK_MPH = 2.8
SELF_WALKBACK_MAX = 1.2   # max miles we will walk back for an out-and-back


def _nearest_hub(la, lo):
    best = None
    for i, h in enumerate(HL):
        hla, hlo, r = HUBS[h]
        d = hav((la, lo), (hla, hlo))
        if d <= r and (best is None or d < best[1]):
            best = (i, d)
    return best[0] if best else None


def build():
    t0 = time.time()
    # edges_from[hub_idx] = list of (dep, arr, agency, dest_hub_idx, route, kind, bname, aname)
    edges = []
    selfedges = []
    agency_hubs = {}     # agency -> set(hub_idx) it touches
    for ag in ID2FILE:
        zf = load(ag); act = active(zf)
        coords = {}
        for r in reader(zf, 'stops.txt'):
            try:
                coords[r['stop_id']] = (float(r['stop_lat']), float(r['stop_lon']), r.get('stop_name', '') or '')
            except (ValueError, KeyError):
                pass
        # map each stop to nearest hub once
        stop_hub = {}
        for s, (la, lo, nm) in coords.items():
            h = _nearest_hub(la, lo)
            if h is not None:
                stop_hub[s] = h
        rname = {}
        for r in reader(zf, 'routes.txt'):
            rname[r['route_id']] = (r.get('route_short_name') or r.get('route_long_name') or r['route_id']).strip()
        trip_route = {}
        for r in reader(zf, 'trips.txt'):
            if r['service_id'] in act:
                trip_route[r['trip_id']] = r['route_id']
        bytrip = {}
        for r in reader(zf, 'stop_times.txt'):
            tid = r['trip_id']
            if tid not in trip_route:
                continue
            dt_ = r.get('departure_time') or r.get('arrival_time')
            at_ = r.get('arrival_time') or r.get('departure_time')
            if not dt_ or not at_:
                continue
            try:
                seq = int(r['stop_sequence'])
            except ValueError:
                continue
            bytrip.setdefault(tid, []).append((seq, r['stop_id'], t2m(dt_), t2m(at_)))
        ah = agency_hubs.setdefault(ag, set())
        for tid, rows in bytrip.items():
            rows.sort()
            rn = rname.get(trip_route[tid], trip_route[tid])
            # sequence of (hub, dep_here, arr_here, stopname) for stops that map to a hub
            seqh = []
            for _, sid, dep, arrv in rows:
                h = stop_hub.get(sid)
                if h is None:
                    continue
                ah.add(h)
                seqh.append((h, dep, arrv, coords[sid][2]))
            # distinct-hub edges (all ordered pairs i<j with different hubs)
            for i in range(len(seqh)):
                hi, depi, _, bni = seqh[i]
                for j in range(i + 1, len(seqh)):
                    hj, _, arrj, anj = seqh[j]
                    if hj == hi:
                        continue
                    if arrj - depi < 1:
                        continue
                    edges.append((depi, arrj, ag, hj, rn, "ride", bni, anj, hi))
            # self out-and-back: ride one segment from a hub stop, walk back
            for i in range(len(rows) - 1):
                _, sa, depa, _ = rows[i]
                _, sb, _, arrb = rows[i + 1]
                ha = stop_hub.get(sa)
                if ha is None or sa not in coords or sb not in coords:
                    continue
                d = hav(coords[sa][:2], coords[sb][:2])
                if d > SELF_WALKBACK_MAX:
                    continue
                ret = arrb + d / WALK_MPH * 60 + BUFFER     # ride out + walk back + buffer
                rn2 = rname.get(trip_route[tid], trip_route[tid])
                selfedges.append((depa, ret, ag, ha, rn2, "outback", coords[sa][2], coords[sb][2], ha))
        zf.close()
    edges.sort(key=lambda e: e[0])
    selfedges.sort(key=lambda e: e[0])
    print(f"hub edges={len(edges)} self/outback={len(selfedges)}  ({time.time()-t0:.0f}s)")
    out = {"HUBS": HUBS, "HL": HL, "edges": edges, "selfedges": selfedges,
           "agency_hubs": {a: sorted(s) for a, s in agency_hubs.items()},
           "BUFFER": BUFFER}
    pickle.dump(out, open("hubs.pkl", "wb"))
    # report coverage
    print("\nagency -> #hubs touched:")
    for a in sorted(agency_hubs):
        hs = sorted(agency_hubs[a])
        tag = "  <-- single hub (out-and-back)" if len(hs) <= 1 else ""
        print(f"  {a:16} {len(hs):2}  {[HL[i] for i in hs]}{tag}")
    return out


if __name__ == "__main__":
    build()
