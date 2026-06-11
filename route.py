"""Solve an open-path TSP over the 24 agency hubs (great-circle distance)
to get a geographically optimal order to ride all 24 agencies."""
import json, math, itertools
from agencies import AGENCIES

def haversine(a, b):
    R = 3958.8  # miles
    lat1, lon1, lat2, lon2 = map(math.radians, [a[0], a[1], b[0], b[1]])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    h = math.sin(dlat/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2
    return 2 * R * math.asin(math.sqrt(h))

n = len(AGENCIES)
pts = [a["hub"] for a in AGENCIES]
D = [[haversine(pts[i], pts[j]) for j in range(n)] for i in range(n)]

def path_len(order):
    return sum(D[order[i]][order[i+1]] for i in range(len(order)-1))

def nearest_neighbor(start):
    unvisited = set(range(n)); unvisited.discard(start)
    order = [start]
    while unvisited:
        last = order[-1]
        nxt = min(unvisited, key=lambda j: D[last][j])
        order.append(nxt); unvisited.discard(nxt)
    return order

def two_opt(order):
    improved = True
    best = order[:]
    while improved:
        improved = False
        for i in range(1, len(best)-1):
            for k in range(i+1, len(best)):
                new = best[:i] + best[i:k+1][::-1] + best[k+1:]
                if path_len(new) < path_len(best) - 1e-9:
                    best = new; improved = True
    return best

best_order, best_len = None, float("inf")
for s in range(n):
    o = two_opt(nearest_neighbor(s))
    L = path_len(o)
    if L < best_len:
        best_len, best_order = L, o

names = [AGENCIES[i]["name"] for i in best_order]
print(f"Optimal open-path length (straight-line great-circle): {best_len:.1f} miles")
print("Order:")
for rank, idx in enumerate(best_order, 1):
    a = AGENCIES[idx]
    print(f"  {rank:2d}. {a['name']:<22} @ {a['hub_name']}")

# emit JSON for the map (full agency data + ordered route)
out = {
    "agencies": AGENCIES,
    "route_order": [AGENCIES[i]["id"] for i in best_order],
    "route_miles": round(best_len, 1),
}

# Merge the GTFS-validated hub-graph itinerary (validate/ pipeline) if present,
# so the map shows the real continuous pure-transit route: qualifying agency
# rides + connector repositioning rides, with real depart/arrive times and the
# hub-to-hub path. Falls back to the older single-day itinerary.json.
import os, pickle
hubs = None
try:
    with open(os.path.join("validate", "hubs.pkl"), "rb") as f:
        hubs = {k: [v[0], v[1]] for k, v in pickle.load(f)["HUBS"].items()}
    out["hubs"] = hubs
except FileNotFoundError:
    pass

try:
    with open("itinerary_hub.json") as f:
        it = json.load(f)
    tl = it["timeline"]
    quals = [s for s in tl if s["role"] == "qualify"]
    out["schedule_order"] = [s["agency"] for s in quals]
    out["schedule"] = {
        s["agency"]: {
            "n": i, "route": s["route"], "depart": s["dep"], "arrive": s["arr"],
            "board": s["from_hub"], "alight": s["to_hub"], "kind": s["kind"],
        }
        for i, s in enumerate(quals, 1)
    }
    out["schedule_meta"] = {
        "date": "2026-06-10", "dow": "Wed (Mon-Thu pattern)",
        "start": it["start"], "end": it["finish"], "elapsed_h": it["makespan_h"],
    }
    # continuous hub path for the map (one segment per timeline step)
    out["hub_path"] = [
        {"role": s["role"], "agency": s["agency_name"], "route": s["route"],
         "kind": s["kind"], "from": s["from_hub"], "to": s["to_hub"],
         "dep": s["dep"], "arr": s["arr"]}
        for s in tl
    ]
    print(f"Merged hub-graph itinerary: {it['start']}->{it['finish']} "
          f"({it['makespan_h']} h), {len(quals)} agencies, {len(tl)} steps")
except FileNotFoundError:
    print("No itinerary_hub.json found — emitting distance-optimal order only.")
with open("data.json", "w") as f:
    json.dump(out, f, indent=2)
with open("data.js", "w") as f:
    f.write("window.DATA = " + json.dumps(out) + ";")
print("\nWrote data.json and data.js")
