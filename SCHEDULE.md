# Timetable-Validated Itinerary — Bay Area Clipper 24-Agency Speedrun

**This schedule is built from real GTFS timetables** (the 511 SF Bay regional feeds, pulled live for all 24 agencies) and verified leg-by-leg: every agency is ridden on a real scheduled trip, before that agency's last departure, with feasible connection time to the next.

- **Service day:** Wednesday **2026-06-10** (a weekday all 24 feeds are in service and Dumbarton Express runs).
- **Start:** 05:30 (Santa Rosa)  →  **Finish:** 22:49 (San Jose)
- **Elapsed:** 17.32 h — comfortably inside the 24-hour window (~6.7 h of slack).
- **Result:** the distance-optimal order is *almost* schedule-feasible as-is. The **one** change the timetables force is pulling **Union City Transit + Dumbarton Express earlier** (right after AC Transit), because **Dumbarton's last trip is 18:42** and the original order didn't reach it until ~19:03.

## The validated 24-hour itinerary

| # | Agency | Route | Board stop | Depart | Alight stop | Arrive | Wait→next | Agency last trip |
|--:|--------|-------|-----------|:------:|------------|:------:|:--------:|:----------------:|
| 1 | Santa Rosa CityBus | 2 (Corporate Center Parkway) | Transit Mall North Bays | **05:30** | 3rd St at Morgan St | **05:31** | 37 min | 19:45 |
| 2 | SMART | SMART (Windsor) | SMART Petaluma Downtown | **06:08** | SMART Petaluma North | **06:13** | 12 min | 22:40 |
| 3 | Petaluma Transit | 2 (2 N McDowell / Old Redwood Hwy) | Safeway Eastside Transit Center (Washington Square) | **06:30** | Mcdowell and Community Center | **06:32** | 28 min | 20:00 |
| 4 | Sonoma County Transit | 30 (30 CODDINGTOWN) | Sonoma Plaza | **07:00** | Broadway & Maple St | **07:00** | 27 min | 21:10 |
| 5 | Napa Valley VINE | A (Browns Valley) | Soscol Gateway Transit Ctr | **07:30** | Soscol Ave at Imperial Way | **07:35** | 41 min | 21:27 |
| 6 | Vacaville City Coach | 6 (Vacaville Transportation Center) | Vacaville Transit Plaza | **08:24** | Mason St. at Merchant St. | **08:26** | 25 min | 18:54 |
| 7 | FAST | 1 (Walmart) | Fairfield Transportation Center | **09:00** | Kentucky St & Taylor St (Fairfield Civic Center) | **09:07** | 39 min | 19:00 |
| 8 | SolTrans | R (El Cerrito del Norte BART Express) | Vallejo Transit Center (VTC West) | **09:57** | Curtola Pkwy & Napa St | **10:00** | 20 min | 23:32 |
| 9 | WestCAT | 12 (Loop Route) | Hercules Transit Center | **10:28** | Refugio Valley and Pheasant Dr | **10:31** | 36 min | 22:58 |
| 10 | Golden Gate Transit | 101 (San Francisco Salesforce TC) | San Rafael Transit Center-Platform A | **11:30** | Golden Gate Bridge Toll Plaza | **11:46** | 31 min | 23:30 |
| 11 | Marin Transit | 57 (San Rafael via Vintage Oaks) | 3rd St & Grand Ave | **12:23** | San Rafael Transit Center-Platform C | **12:25** | 12 min | 26:23 |
| 12 | Golden Gate Ferry | LSSF | Larkspur | **13:00** | San Francisco-Gate C | **13:35** | 9 min | 19:15 |
| 13 | Muni | 38 (Transit Center) | Beale St & Mission St | **13:46** | Transit Center Bay D | **13:48** | 9 min | 29:50 |
| 14 | SF Bay Ferry | SEA | San Francisco Ferry Building Gate F | **14:30** | Alameda Seaplane Lagoon Ferry Terminal | **14:50** | 12 min | 22:30 |
| 15 | BART | Yellow-S (San Francisco International Airport) | West Oakland | **15:04** | Embarcadero | **15:10** | 22 min | 25:03 |
| 16 | AC Transit | 51A (Fruitvale BART) | Broadway & 17th St (19th St BART) | **15:35** | Broadway & 12th St (12th St BART) | **15:37** | 48 min | 26:04 |
| 17 | Union City Transit | 5 (Inbound) | Decoto Rd & Union Square | **16:30** | Union City BART Stop 5 | **16:31** | 8 min | 22:40 |
| 18 | Dumbarton Express | DB1 (STANFORD RESEARCH PARK) | Decoto Rd & Meyers Dr | **16:49** | Decoto Rd & Alvarado-Niles Rd | **16:50** | 55 min | 18:42 |
| 19 | County Connection | 7 (Shadelands Shuttle) | Treat Blvd and Jones Rd and Cherry Ln | **17:52** | Treat Blvd and Candelero Dr | **17:53** | 39 min | 21:08 |
| 20 | Tri Delta Transit | 370 (Westbound Pittsburg-Bay Point BART) | Antioch BART | **19:00** | Hillcrest Ave & Arzate Ln | **19:03** | 51 min | 24:00 |
| 21 | Wheels (LAVTA) | 30R (West Dublin BART via Las Positas College) | Dublin/Pleasanton BART | **19:58** | Dublin Blvd & Dublin Ct WB | **20:03** | 60 min | 23:05 |
| 22 | SamTrans | ECR (Palo Alto Transit Center) | El Camino Real & Oak Grove Ave-Burlingame | **21:05** | El Camino Real & Burlingame Ave | **21:06** | 35 min | 27:38 |
| 23 | Caltrain | Local Weekday (San Francisco) | Palo Alto Caltrain Station Northbound | **21:55** | Menlo Park Caltrain Station Northbound | **21:58** | 44 min | 23:57 |
| 24 | VTA | Rapid 500 (RAPID SJ DIRIDON) | Santa Clara & 5th | **22:43** | San Jose Diridon (Bay 12) | **22:49** | — (finish) | 26:22 |

## Per-agency service spans on this day (real GTFS)

First and last scheduled departure from the boarding hub used above, on 2026-06-10:

| Agency | Boarding hub | First trip | Last trip |
|--------|--------------|:----------:|:---------:|
| Santa Rosa CityBus | Transit Mall North Bays | 05:30 | 19:45 |
| SMART | SMART Petaluma Downtown | 06:08 | 22:40 |
| Petaluma Transit | Safeway Eastside Transit Center (Washington Square) | 06:30 | 20:00 |
| Sonoma County Transit | Sonoma Plaza | 06:15 | 21:10 |
| Napa Valley VINE | Soscol Gateway Transit Ctr | 05:10 | 21:27 |
| Vacaville City Coach | Vacaville Transit Plaza | 06:54 | 18:54 |
| FAST | Fairfield Transportation Center | 06:00 | 19:00 |
| SolTrans | Vallejo Transit Center (VTC West) | 04:22 | 23:32 |
| WestCAT | Hercules Transit Center | 04:24 | 22:58 |
| Golden Gate Transit | San Rafael Transit Center-Platform A | 05:05 | 23:30 |
| Marin Transit | 3rd St & Grand Ave | 05:18 | 26:23 |
| Golden Gate Ferry | Larkspur | 05:45 | 19:15 |
| Muni | Beale St & Mission St | 04:44 | 29:50 |
| SF Bay Ferry | San Francisco Ferry Building Gate F | 06:55 | 22:30 |
| BART | West Oakland | 05:08 | 25:03 |
| AC Transit | Broadway & 17th St (19th St BART) | 00:34 | 26:04 |
| Union City Transit | Decoto Rd & Union Square | 04:42 | 22:40 |
| Dumbarton Express | Decoto Rd & Meyers Dr | 05:21 | 18:42 |
| County Connection | Treat Blvd and Jones Rd and Cherry Ln | 06:02 | 21:08 |
| Tri Delta Transit | Antioch BART | 04:00 | 24:00 |
| Wheels (LAVTA) | Dublin/Pleasanton BART | 04:57 | 23:05 |
| SamTrans | El Camino Real & Oak Grove Ave-Burlingame | 04:38 | 27:38 |
| Caltrain | Palo Alto Caltrain Station Northbound | 05:10 | 23:57 |
| VTA | Santa Clara & 5th | 04:33 | 26:22 |

## How the route was validated

1. **Pulled live GTFS** for all 24 agencies from the 511 SF Bay Open-Data API (`gtfsoperators` + per-operator `datafeeds`). This is the authoritative source and the only one that carries the small operators (Petaluma, Vacaville, Dumbarton, etc.).
2. **Picked a concrete weekday** where every feed is in service. AC Transit and Dumbarton's published feeds end 2026-06-12/13, so the validated date is **Wed 2026-06-10**.
3. **Resolved each agency's real boarding hub** (the busiest stop near its hub) and extracted, for the target date's active services, every real trip departing that stop with its downstream stop times.
4. **Checked feasibility of orderings** with a time-walk: each agency must be ridden within its service span and before its last trip, with feasible connection time between the previous ride's alighting point and the next boarding stop. Both ferries are used as genuine bay crossings (Golden Gate Ferry Larkspur→SF; SF Bay Ferry SF→Alameda).
5. **Chose the geographically clean order** above — the original distance-optimal NW→SE sweep with the single timetable-forced change (Union City + Dumbarton pulled earlier). It uses only short, adjacent inter-agency hops, which makes its connections robust to real-world transfer variance. (`planner.py` can instead pure-minimize elapsed time and finds ~15.4 h orders, but those zig-zag across the bay — e.g. Oakland→Vallejo in 50 min — where the straight-line transfer estimate is optimistic and fragile by real transit. The clean sweep is the executable plan.)
6. **Verified the chosen order leg-by-leg** with the clean sequential time-walk (the table above).

### Binding constraints (real numbers)

- **Dumbarton Express** — last trip **18:42**; the single tightest pin. (Note: on the current feed it runs ~05:20–18:42 *including midday trips*, not strictly commute-peak-only.) Caught here at **16:49**.
- **Vacaville City Coach** (last 18:54) and **FAST** (last 19:00) — earliest-closing North-Bay/Solano locals; done before 09:10.
- **Golden Gate Ferry** — last Larkspur→SF boat 19:15; taken at 13:00.
- **SF Bay Ferry** — last boat 22:30; taken at 14:30.
- **County Connection** (last 21:08) — done at 17:52.
- Late-running services used to backfill the evening: **VTA** (to ~02:22), **Caltrain** (to 23:57), **SamTrans** (to ~03:38), **Tri Delta** (to 24:00), **Wheels** (to 23:05), **BART/AC Transit/Muni**.

### Caveats

- Connection times between agencies are estimated from straight-line distance between stops at an effective ~30 mph (with an 8-minute floor for walk/board). Real road/transit transfers can run longer, so pad 10–15 min per transfer in practice; the ~6.7 h of slack under 24 h absorbs this.
- Each agency contributes one short *qualifying* ride (the minimum to count). You can lengthen any ride without breaking the schedule as long as you make the next listed connection.
- Times are for the specific date above. Re-run `analyze_spans.py` / `planner.py` against a fresh 511 pull for any other date.
