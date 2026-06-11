# Bay Area Clipper Speedrun — 24 Agencies in 24 Hours

**Goal:** at least one ride on every one of the 24 Bay Area transit agencies that accept Clipper, within a single 24-hour window.

> **➡️ For the timetable-validated, minute-by-minute version of this route — built from live GTFS and verified leg-by-leg — see [SCHEDULE.md](SCHEDULE.md).** This file explains the route logic and service windows; SCHEDULE.md is the executable itinerary for a concrete date (Wed 2026-06-10, 05:30→22:49, all real trips).

The 24 agencies (the official MTC *Clipper BayPass* list): BART, Muni (SFMTA), AC Transit, VTA, Caltrain, SamTrans, Golden Gate Transit, Golden Gate Ferry, SF Bay Ferry, County Connection, Dumbarton Express, FAST, Marin Transit, Petaluma Transit, Santa Rosa CityBus, SMART, SolTrans, Sonoma County Transit, Tri Delta Transit, Union City Transit, Vacaville City Coach, Napa Valley VINE, WestCAT, Wheels (LAVTA).

---

## The optimal order

Solved as an open-path TSP over a representative boarding hub for each agency (great-circle distance, nearest-neighbor + 2-opt). The result is a single clean **NW → SE sweep** of ~**224 straight-line miles** with no backtracking. The two endpoints (Santa Rosa and San Jose) are the geographic extremes, so starting at either end is optimal.

| # | Agency | Board at | Region |
|---|--------|----------|--------|
| 1 | Santa Rosa CityBus | Santa Rosa downtown | North Bay |
| 2 | SMART | Santa Rosa → Petaluma (rail) | North Bay |
| 3 | Petaluma Transit | Petaluma | North Bay |
| 4 | Sonoma County Transit | Petaluma ↔ Sonoma | North Bay |
| 5 | Napa Valley VINE | Sonoma → Napa | North Bay |
| 6 | Vacaville City Coach | Vacaville | Solano |
| 7 | FAST | Fairfield Transportation Center | Solano |
| 8 | SolTrans | Fairfield → Vallejo | Solano |
| 9 | WestCAT | Vallejo → Hercules Transit Center | W. Contra Costa |
| 10 | Golden Gate Transit | (cross to) San Rafael | North Bay |
| 11 | Marin Transit | San Rafael Transit Center | Marin |
| 12 | Golden Gate Ferry | Larkspur → SF Ferry Building | Marin → SF |
| 13 | Muni | San Francisco | SF |
| 14 | SF Bay Ferry | SF Ferry Building → Oakland | Regional |
| 15 | BART | Oakland | Regional |
| 16 | AC Transit | Oakland | East Bay |
| 17 | County Connection | Walnut Creek BART | C. Contra Costa |
| 18 | Tri Delta Transit | Antioch BART | E. Contra Costa |
| 19 | Wheels (LAVTA) | Dublin/Pleasanton BART | Tri-Valley |
| 20 | Union City Transit | Union City BART | East Bay |
| 21 | Dumbarton Express | Union City BART → Palo Alto | Transbay |
| 22 | SamTrans | Peninsula (San Mateo) | Peninsula |
| 23 | Caltrain | Palo Alto → San Jose | Peninsula |
| 24 | VTA | San Jose | South Bay |

---

## Why this order, and how to fit it into 24 hours

The hard constraint is **operating hours**, not distance. The North Bay/Solano local buses and the ferries run mostly **daytime only**, while a few services run overnight. So the order above is sequenced to ride the daytime-only stuff while it's running, then lean on the 24-hour-capable core for the night.

**Service-window cheat sheet**
- **Daytime-only (≈6am–8pm), do in daylight:** Santa Rosa CityBus, Sonoma County Transit, Petaluma Transit, VINE, Vacaville City Coach, FAST, SolTrans, WestCAT, Marin Transit, both ferries, SMART, County Connection, Tri Delta, Wheels, Union City Transit, SamTrans.
- **Tightest last-trip pin:** **Dumbarton Express** — last trip **18:42** on the validated day (the live feed runs ~05:20–18:42 *including midday trips*, not strictly commute-peak-only as older schedules suggested). This is the single biggest scheduling pinch point and the one constraint that reorders the distance-optimal path.
- **Long days / late service:** BART (~5am–midnight; Sat 6am, Sun 8am start), Caltrain (early–late), VTA light rail (early–~1am).
- **Overnight bridge:** **Muni** runs a 24-hour **Owl** network; **AC Transit** runs all-nighter Transbay lines (the 800-series) SF ↔ East Bay through the night.

**Suggested timeline (start ~5:30 AM, weekday):**

- **Phase A — North Bay morning (≈5:30–11:00):** Santa Rosa CityBus → SMART (Santa Rosa→Petaluma) → Petaluma Transit → Sonoma County Transit → VINE into Napa. *(Agencies 1–5.)*
- **Phase B — Solano midday (≈11:00–15:00):** VINE/FAST to Vacaville (Vacaville City Coach) → FAST (Fairfield/Suisun) → SolTrans to Vallejo → WestCAT to Hercules. *(Agencies 6–9.)*
- **Phase C — Marin → SF, late afternoon (≈15:00–19:00):** cross to San Rafael → Golden Gate Transit → Marin Transit → **Golden Gate Ferry Larkspur→SF before the last boat** → Muni → **last SF Bay Ferry SF→Oakland**. *(Agencies 10–14.)*
- **Phase D — East Bay evening + overnight (≈19:00–06:00):** BART + AC Transit around Oakland; use Muni Owl / AC Transit all-nighters to ride out the overnight hours and reposition. *(Agencies 15–16.)*
- **Phase E — East Bay → Peninsula → South Bay, Day-2 morning (≈06:00–11:30):** BART to Walnut Creek (County Connection) → Antioch (Tri Delta) → Dublin/Pleasanton (Wheels) → Union City (Union City Transit) → **Dumbarton Express in the AM commute window** to Palo Alto → SamTrans → Caltrain → VTA in San Jose. **Finish.** *(Agencies 17–24.)*

This keeps every daytime-only agency inside daylight and respects every agency's last trip.

> **Note:** the hand-planned phases above were the first pass. After validating against **live GTFS** (see [SCHEDULE.md](SCHEDULE.md)), the route turned out to fit comfortably in a **single ~17.3-hour day with no overnight needed** — and the only change the timetables forced was pulling **Union City Transit + Dumbarton Express earlier** (right after AC Transit) so Dumbarton is caught at 16:49, before its 18:42 last trip.
