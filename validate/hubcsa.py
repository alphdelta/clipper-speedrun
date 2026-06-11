"""Hub-level router + beam search on the 'agency = edge' graph (hubs.pkl).

Every connection is a real single-vehicle agency ride between two hubs (or a
self out-and-back). A transfer BUFFER is charged whenever you board (you always
change vehicles between hub edges). The beam finds a covering walk that qualifies
all 24 agencies, minimizing finish time; connector rides on already-ridden
agencies are allowed for repositioning. Spans 2 days so overnight/owl + next-day
peaks are usable."""
import pickle, bisect
from common import dt, hhmm

_H = None; _conns = None; _deps = None; _agboard = None; _HL = None; BUFFER = 6.0
_HLL = None
DAY = 1440


def _gc(a, b):
    import math
    la1, lo1 = a; la2, lo2 = b
    p = math.pi / 180
    x = (math.sin((la2 - la1) * p / 2) ** 2 +
         math.cos(la1 * p) * math.cos(la2 * p) * math.sin((lo2 - lo1) * p / 2) ** 2)
    return 7917.5 * math.asin(min(1, math.sqrt(x)))


def load(days=2):
    global _H, _conns, _deps, _agboard, _HL, _HLL, BUFFER
    _H = pickle.load(open("hubs.pkl", "rb"))
    _HL = _H["HL"]; BUFFER = _H["BUFFER"]
    _HLL = [(_H["HUBS"][n][0], _H["HUBS"][n][1]) for n in _HL]
    base = []
    for (dep, arr, ag, dst, rn, kind, bn, an, src) in _H["edges"] + _H["selfedges"]:
        base.append((dep, arr, src, dst, ag, rn, kind, bn, an))
    conns = []
    for d in range(days):
        off = d * DAY
        for c in base:
            conns.append((c[0] + off, c[1] + off, c[2], c[3], c[4], c[5], c[6], c[7], c[8]))
    conns.sort(key=lambda c: c[0])
    _conns = conns
    _deps = [c[0] for c in conns]
    _agboard = {}
    for ci, c in enumerate(conns):
        _agboard.setdefault(c[4], {}).setdefault(c[2], ([], []))
        _agboard[c[4]][c[2]][0].append(c[0]); _agboard[c[4]][c[2]][1].append(ci)
    return _H


def agency_last():
    return {ag: max(max(d) for d, _ in b.values()) for ag, b in _agboard.items()}


def _csa(src, t0, hcap):
    """Earliest arrival at every hub from src at t0 using ride edges (with BUFFER)."""
    INF = float("inf")
    arr = {src: t0}; pre = {}
    lo = bisect.bisect_left(_deps, t0)
    hi = bisect.bisect_right(_deps, t0 + hcap)
    g = arr.get
    for ci in range(lo, hi):
        dep, a, s, d, ag, rn, kind, bn, an = _conns[ci]
        if kind != "ride":
            continue
        af = g(s)
        if af is None or af + BUFFER > dep:
            continue
        if a < g(d, INF):
            arr[d] = a; pre[d] = (s, ci)
    return arr, pre


def _earliest_board(ag, arr):
    """Earliest qualifying ride of ag given hub arrivals: (dep, src, dst, arr, ci, kind)."""
    best = None
    for s, (deps, cis) in _agboard.get(ag, {}).items():
        a = arr.get(s)
        if a is None:
            continue
        k = bisect.bisect_left(deps, a + BUFFER)
        if k < len(deps):
            dep = deps[k]
            if best is None or dep < best[0]:
                ci = cis[k]; c = _conns[ci]
                best = (dep, s, c[3], c[1], ci, c[6])
    return best


def _trace(pre, target):
    legs = []; cur = target
    while cur in pre:
        s, ci = pre[cur]
        legs.append(ci); cur = s
    legs.reverse(); return legs


def beam(start_min, start_hub, W=120, K=8, hcap=400, tpen=0.5, verbose=False):
    ALL = frozenset(_agboard.keys())
    LAST = agency_last()
    start = (start_min, start_min, start_hub, frozenset(), 0, tuple())
    B = [start]; best_full = None
    for level in range(len(ALL)):
        nxt = {}
        for (eff, t, hub, done, nl, hist) in B:
            rem = ALL - done
            if any(LAST[a] < t for a in rem):
                continue
            arr, pre = _csa(hub, t, hcap)
            ebs = []
            for b in rem:
                eb = _earliest_board(b, arr)
                if eb is not None:
                    ebs.append((eb[0], b, eb))
            if not ebs:
                continue
            ebs.sort(key=lambda x: x[0])
            chosen = ebs[:K]
            urg = min(ebs, key=lambda x: LAST[x[1]])
            if urg not in chosen:
                chosen.append(urg)
            for dep, ag, (d0, s, dstn, arrn, ci, kind) in chosen:
                connect = _trace(pre, s)            # repositioning rides hub->...->s
                nl2 = nl + len(connect) + 1
                leg = {"ag": ag, "ci": ci, "kind": kind, "board_hub": s, "dest_hub": dstn,
                       "board_min": dep, "arr_min": arrn, "connect": connect,
                       "from_hub": hub, "from_min": t}
                nd = done | {ag}
                neff = arrn + tpen * nl2
                key = (nd, dstn)
                if key not in nxt or neff < nxt[key][0]:
                    nxt[key] = (neff, arrn, dstn, nd, nl2, hist + (leg,))
        if not nxt:
            break
        states = sorted(nxt.values(), key=lambda s: s[0])
        for s in states:
            if len(s[3]) == len(ALL) and (best_full is None or s[1] < best_full[1]):
                best_full = s
        B = states[:W]
        if verbose:
            print(f"  L{level+1:2} states {len(states):4} best t={dt(states[0][1])} done={len(states[0][3])}")
    if best_full is None:
        deep = max(nxt.values(), key=lambda s: (len(s[3]), -s[1])) if nxt else None
        return {"feasible": False, "best_done": len(deep[3]) if deep else 0,
                "missing": sorted(ALL - deep[3]) if deep else sorted(ALL)}
    eff, t, hub, done, nl, hist = best_full
    return {"feasible": True, "start_min": start_min, "end_min": t,
            "makespan_h": round((t - start_min) / 60, 2), "n_legs": nl, "legs": list(hist)}


def assemble_zone(zones, start_min, start_hub, hcap=400, verbose=False):
    """Ride agencies zone-by-zone (NW->SE sweep). Within a zone, greedily qualify
    the earliest-reachable remaining agency (riding its hub edge = real leg) until
    the zone is done, then continue. Connector repositioning uses real hub rides."""
    pos = start_hub; t = start_min
    out = {"start_min": start_min, "legs": [], "feasible": True}
    for zi, zone in enumerate(zones):
        rem = set(zone)
        while rem:
            arr, pre = _csa(pos, t, hcap)
            cand = []
            for a in rem:
                eb = _earliest_board(a, arr)
                if eb is not None:
                    cand.append((eb[0], a, eb))
            if not cand:
                arr, pre = _csa(pos, t, hcap * 3)
                for a in rem:
                    eb = _earliest_board(a, arr)
                    if eb is not None:
                        cand.append((eb[0], a, eb))
            if not cand:
                out["feasible"] = False; out["fail_zone"] = zi
                out["fail_at"] = sorted(rem); out["t"] = t; return out
            cand.sort(key=lambda x: (x[0], _conns[x[2][4]][1]))
            dep, ag, (d0, s, dstn, arrn, ci, kind) = cand[0]
            connect = _trace(pre, s)
            out["legs"].append({"ag": ag, "ci": ci, "kind": kind, "board_hub": s,
                                "dest_hub": dstn, "board_min": dep, "arr_min": arrn,
                                "connect": connect, "from_hub": pos, "from_min": t})
            if verbose:
                print(f"  {len(out['legs']):2} {ag:16} {kind:7} {_HL[s]:12}->{_HL[dstn]:12} "
                      f"{dt(dep)}->{dt(arrn)} (reposition {len(connect)})")
            pos = dstn; t = arrn; rem.discard(ag)
    out["end_min"] = t; out["makespan_h"] = round((t - start_min) / 60, 2)
    return out


def _boards(ag, arr, window=25):
    """All qualifying rides of ag boardable given hub arrivals, each as
    (dep, src, dst, arr, ci, kind). Limited to within `window` of the earliest
    departure at each source hub (keeps it to realistic next-trips)."""
    out = []
    for s, (deps, cis) in _agboard.get(ag, {}).items():
        a = arr.get(s)
        if a is None:
            continue
        k = bisect.bisect_left(deps, a + BUFFER)
        if k >= len(deps):
            continue
        d0 = deps[k]
        j = k
        while j < len(deps) and deps[j] <= d0 + window:
            ci = cis[j]; c = _conns[ci]
            out.append((deps[j], s, c[3], c[1], ci, c[6]))
            j += 1
    return out


def _qualify(pos, t, ag, nexthubs, hcap):
    """Qualify agency `ag` from (pos,t), choosing the boardable ride that lands
    us soonest at one of `nexthubs` (productive progress); ties -> earliest arr.
    Returns (legdict, newpos, newt) or None."""
    arr, pre = _csa(pos, t, hcap)
    cands = _boards(ag, arr)
    if not cands:
        arr, pre = _csa(pos, t, hcap * 3)
        cands = _boards(ag, arr)
    if not cands:
        return None
    best = None
    for (dep, s, dstn, arrn, ci, kind) in cands:
        if nexthubs:
            d2n = min(_gc(_HLL[dstn], _HLL[h]) for h in nexthubs)
            score = (round(d2n, 1), arrn)        # progress toward next zone, then time
        else:
            score = (0, arrn)
        if best is None or score < best[0]:
            connect = _trace(pre, s)
            leg = {"ag": ag, "ci": ci, "kind": kind, "board_hub": s, "dest_hub": dstn,
                   "board_min": dep, "arr_min": arrn, "connect": connect,
                   "from_hub": pos, "from_min": t}
            best = (score, leg, dstn, arrn)
    return best[1], best[2], best[3]


def _zone_hubs(zone):
    hs = set()
    for ag in zone:
        hs |= set(_agboard.get(ag, {}).keys())
    return hs


def assemble_perm(zones, start_min, start_hub, hcap=400, maxperm=120):
    """Zone-by-zone, but within each zone brute-force the agency visit order
    (<=maxperm permutations) and keep the order that exits the zone earliest.
    Each agency is qualified by a productive ride toward the next agency's hubs."""
    import itertools
    pos = start_hub; t = start_min; legs = []
    for zi, zone in enumerate(zones):
        perms = list(itertools.permutations(zone))
        if len(perms) > maxperm:
            perms = perms[:maxperm]
        nextzone_hubs = _zone_hubs(zones[zi + 1]) if zi + 1 < len(zones) else set()
        best = None
        for perm in perms:
            p, tt, ll, ok = pos, t, [], True
            for idx, ag in enumerate(perm):
                nh = (_zone_hubs([perm[idx + 1]]) if idx + 1 < len(perm) else nextzone_hubs)
                r = _qualify(p, tt, ag, nh, hcap)
                if r is None:
                    ok = False; break
                leg, p, tt = r
                ll.append(leg)
            if ok and (best is None or tt < best[0]):
                best = (tt, p, ll)
        if best is None:
            return {"feasible": False, "fail_zone": zi, "fail_at": zone,
                    "t": t, "start_min": start_min, "legs": legs}
        t, pos, zlegs = best
        legs.extend(zlegs)
    return {"feasible": True, "start_min": start_min, "end_min": t,
            "makespan_h": round((t - start_min) / 60, 2), "legs": legs}


def hub_idx(name):
    return _HL.index(name)
