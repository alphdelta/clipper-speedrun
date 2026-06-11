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

# Merge the timetable-validated schedule (from validate/ pipeline) if present,
# so the map can show the real-GTFS order and per-agency departure/arrival times.
try:
    with open("itinerary.json") as f:
        it = json.load(f)
    out["schedule_order"] = [leg["id"] for leg in it["legs"]]
    out["schedule"] = {
        leg["id"]: {
            "n": leg["n"], "route": leg["route"], "depart": leg["depart"],
            "arrive": leg["arrive"], "board": leg["board"], "alight": leg["alight"],
            "last_trip": leg["last_trip"],
        }
        for leg in it["legs"]
    }
    out["schedule_meta"] = {
        "date": it["date"], "dow": it["dow"], "start": it["start"],
        "end": it["end"], "elapsed_h": it["makespan_h"],
    }
    print(f"Merged validated schedule: {it['dow']} {it['date']} "
          f"{it['start']}->{it['end']} ({it['makespan_h']} h)")
except FileNotFoundError:
    print("No itinerary.json found — emitting distance-optimal order only.")
with open("data.json", "w") as f:
    json.dump(out, f, indent=2)
with open("data.js", "w") as f:
    f.write("window.DATA = " + json.dumps(out) + ";")
print("\nWrote data.json and data.js")
