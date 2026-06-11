# Bay Area Clipper Speedrun 🚇

Ride **at least one trip on all 24 Bay Area transit agencies that accept Clipper** — within a single 24-hour window.

This repo contains:
- **`index.html`** — an interactive Leaflet map showing each agency's coverage area and the optimal one-pass route (open in a browser, no build step).
- **`agencies.py`** — the 24-agency dataset: representative boarding hub + approximate service-area polygon for each.
- **`route.py`** — solves an open-path TSP over the agency hubs (great-circle distance, nearest-neighbor + 2-opt) and emits `data.json` / `data.js` consumed by the map.
- **`ROUTE.md`** — the optimal order plus a feasible phased 24-hour timeline with operating-hour caveats.

## The 24 agencies
The official MTC *Clipper BayPass* list: BART, Muni (SFMTA), AC Transit, VTA, Caltrain, SamTrans, Golden Gate Transit, Golden Gate Ferry, SF Bay Ferry, County Connection, Dumbarton Express, FAST, Marin Transit, Petaluma Transit, Santa Rosa CityBus, SMART, SolTrans, Sonoma County Transit, Tri Delta Transit, Union City Transit, Vacaville City Coach, Napa Valley VINE, WestCAT, Wheels (LAVTA).

## Optimal order
A clean NW → SE sweep (~224 straight-line miles, no backtracking):

Santa Rosa CityBus → SMART → Petaluma Transit → Sonoma County Transit → VINE → Vacaville City Coach → FAST → SolTrans → WestCAT → Golden Gate Transit → Marin Transit → Golden Gate Ferry → Muni → SF Bay Ferry → BART → AC Transit → County Connection → Tri Delta Transit → Wheels (LAVTA) → Union City Transit → Dumbarton Express → SamTrans → Caltrain → VTA.

See **[ROUTE.md](ROUTE.md)** for the full reasoning and the 24-hour timeline. The hard constraint is operating hours, not distance — daytime-only North Bay/Solano buses + ferries are done in daylight, with the overnight gap bridged by the 24-hour Muni Owl network and AC Transit all-nighter lines. **Dumbarton Express runs weekday commute peaks only.**

## Regenerate the route / data

```bash
python3 route.py   # writes data.json and data.js, prints the optimal order
```

Then open `index.html` in any browser.

> Coverage polygons and boarding hubs are accurate hand-built approximations. For a true minute-by-minute schedule (exact trips, transfers, last-ferry deadlines) on a chosen start date, feed in live GTFS.
