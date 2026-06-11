"""Reproduce the locked hub-graph route (best_c1.pkl).

Zone order C1 (geographic NW->SE sweep); within each zone the agency visit order
is brute-forced by hubcsa.assemble_perm. We sweep the Santa Rosa start time and
keep the feasible run with the smallest makespan, then pickle it for export_hub.py.

Run from this directory after building hubs.pkl:
    python3 hubs.py            # -> hubs.pkl
    python3 run_c1.py          # -> best_c1.pkl
    python3 export_hub.py      # -> itinerary_hub.json
"""
import pickle
import hubcsa as H
from common import dt

# C1 zone order (each inner list is one zone; order WITHIN a zone is optimised).
ZONES_C1 = [
    ["santarosa", "smart", "sonomacounty", "petaluma"],   # North Bay
    ["marin", "ggferry", "ggtransit"],                     # Marin -> SF
    ["muni", "sfbayferry"],                                # San Francisco
    ["vine", "soltrans", "fast", "vacaville"],             # Solano
    ["wheels", "countyconnection", "tridelta"],            # Diablo Valley
    ["westcat", "actransit", "bart"],                      # West Contra Costa / East Bay
    ["samtrans", "caltrain", "vta", "dumbarton", "unioncity"],  # Peninsula / South Bay
]

START_HUB = "SantaRosa"
SWEEP = range(5 * 60, 8 * 60 + 1, 15)   # 05:00 .. 08:00 every 15 min


def main():
    H.load(days=2)
    hub = H.hub_idx(START_HUB)
    best = None
    for sm in SWEEP:
        r = H.assemble_perm(ZONES_C1, sm, hub)
        if not r.get("feasible"):
            print(f"  {dt(sm)}  INFEASIBLE")
            continue
        print(f"  {dt(sm)} -> {dt(r['end_min'])}  {r['makespan_h']}h")
        if best is None or r["makespan_h"] < best["makespan_h"]:
            best = r
    assert best is not None, "no feasible start found"
    pickle.dump(best, open("best_c1.pkl", "wb"))
    print(f"\nBEST {dt(best['start_min'])} -> {dt(best['end_min'])} "
          f"{best['makespan_h']} h  (wrote best_c1.pkl)")


if __name__ == "__main__":
    main()
