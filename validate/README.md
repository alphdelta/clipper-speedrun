# Timetable validation pipeline

Validates the 24-agency route against **real GTFS schedules** (511 SF Bay Open Data)
and produces the leg-by-leg itinerary in [`../SCHEDULE.md`](../SCHEDULE.md) and
[`../itinerary.json`](../itinerary.json).

## Run it

```bash
# 1. Get a free 511 token: https://511.org/open-data/token
export FIVEONEONE_API_TOKEN=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx

# 2. Download current GTFS for all 24 agencies -> ./gtfs511/
python3 fetch_gtfs.py

# 3. (optional) Print real service spans / last trips per agency for the target date
python3 analyze_spans.py

# 4. Build per-agency boarding legs (real trips + downstream stop times)
python3 build_legs2.py          # writes legs2.pkl

# 5. (optional) Explore feasible orderings that minimize elapsed time (SA + local search)
python3 planner.py              # prints best makespan order, writes best_order.pkl

# 6. Export the published itinerary and regenerate SCHEDULE.md
python3 export.py               # writes ../itinerary.json (uses the chosen order)
python3 gen_schedule_md.py      # writes ../SCHEDULE.md
```

**Note on the chosen order:** `export.py` publishes the *geographically clean* order —
the distance-optimal NW→SE sweep with the one timetable-forced change (Union City +
Dumbarton pulled earlier, before Dumbarton's 18:42 last trip). `planner.py` is a separate
makespan-minimizer: it finds shorter (~15.4 h) feasible orders, but they zig-zag across the
bay where the straight-line transfer estimate is optimistic and fragile by real transit. The
clean sweep (~17.3 h) keeps every hop short and adjacent, so it's the robust, executable plan.

## What gets checked

For a concrete weekday (default **2026-06-10**, set in `common.py`):

- Each agency's **active services** for that date (`calendar.txt` + `calendar_dates.txt`).
- The agency's **busiest boarding hub** near its map hub, and every **real trip** departing it.
- A route order where every agency is ridden **within its service span and before its last trip**,
  with feasible connection time between the previous ride's alighting point and the next boarding stop.
- Both ferries are used as genuine bay crossings (Golden Gate Ferry Larkspur→SF; SF Bay Ferry SF→Alameda).

## Notes

- `agencies.py` (one directory up) supplies each agency's map hub coordinates.
- GTFS feeds are not committed (they're large and change often) — `fetch_gtfs.py` pulls them fresh.
- Connection times are straight-line estimates at ~30 mph with an 8-minute floor; pad 10–15 min
  per transfer in practice. The validated plan finishes in ~17.3 h, leaving ~6.7 h of slack under 24 h.
