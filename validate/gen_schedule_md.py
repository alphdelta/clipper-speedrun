import json,pickle,sys; sys.path.insert(0,'.')
DB=pickle.load(open('legs2.pkl','rb'))
it=json.load(open('../itinerary.json'))
def hhmm(m):
    m=int(round(m));return f"{m//60:02d}:{m%60:02d}"
span={ag:(hhmm(DB[ag]['deps'][0][0]),hhmm(DB[ag]['deps'][-1][0])) for ag in DB}
NAME={ag:DB[ag]['name'] for ag in DB}
order=['santarosa','smart','petaluma','sonomacounty','vine','vacaville','fast','soltrans','westcat','ggtransit','marin','ggferry','muni','sfbayferry','bart','actransit','unioncity','dumbarton','countyconnection','tridelta','wheels','samtrans','caltrain','vta']
L=[]
A=L.append
A("# Timetable-Validated Itinerary — Bay Area Clipper 24-Agency Speedrun\n")
A("**This schedule is built from real GTFS timetables** (the 511 SF Bay regional feeds, pulled live for all 24 agencies) and verified leg-by-leg: every agency is ridden on a real scheduled trip, before that agency's last departure, with feasible connection time to the next.\n")
A(f"- **Service day:** {it['dow']} **{it['date']}** (a weekday all 24 feeds are in service and Dumbarton Express runs).")
A(f"- **Start:** {it['start']} (Santa Rosa)  →  **Finish:** {it['end']} (San Jose)")
A(f"- **Elapsed:** {it['makespan_h']} h — comfortably inside the 24-hour window (~6.7 h of slack).")
A("- **Result:** the distance-optimal order is *almost* schedule-feasible as-is. The **one** change the timetables force is pulling **Union City Transit + Dumbarton Express earlier** (right after AC Transit), because **Dumbarton's last trip is 18:42** and the original order didn't reach it until ~19:03.\n")
A("## The validated 24-hour itinerary\n")
A("| # | Agency | Route | Board stop | Depart | Alight stop | Arrive | Wait→next | Agency last trip |")
A("|--:|--------|-------|-----------|:------:|------------|:------:|:--------:|:----------------:|")
for l in it['legs']:
    w='— (finish)' if l['wait_to_next_min'] is None else f"{l['wait_to_next_min']} min"
    hs=f" ({l['headsign']})" if l['headsign'] else ''
    A(f"| {l['n']} | {l['agency']} | {l['route']}{hs} | {l['board']} | **{l['depart']}** | {l['alight']} | **{l['arrive']}** | {w} | {l['last_trip']} |")
A("\n## Per-agency service spans on this day (real GTFS)\n")
A("First and last scheduled departure from the boarding hub used above, on "+it['date']+":\n")
A("| Agency | Boarding hub | First trip | Last trip |")
A("|--------|--------------|:----------:|:---------:|")
for ag in order:
    A(f"| {NAME[ag]} | {DB[ag]['board_name']} | {span[ag][0]} | {span[ag][1]} |")
A("\n## How the route was validated\n")
A("1. **Pulled live GTFS** for all 24 agencies from the 511 SF Bay Open-Data API (`gtfsoperators` + per-operator `datafeeds`). This is the authoritative source and the only one that carries the small operators (Petaluma, Vacaville, Dumbarton, etc.).")
A("2. **Picked a concrete weekday** where every feed is in service. AC Transit and Dumbarton's published feeds end 2026-06-12/13, so the validated date is **Wed 2026-06-10**.")
A("3. **Resolved each agency's real boarding hub** (the busiest stop near its hub) and extracted, for the target date's active services, every real trip departing that stop with its downstream stop times.")
A("4. **Checked feasibility of orderings** with a time-walk: each agency must be ridden within its service span and before its last trip, with feasible connection time between the previous ride's alighting point and the next boarding stop. Both ferries are used as genuine bay crossings (Golden Gate Ferry Larkspur→SF; SF Bay Ferry SF→Alameda).")
A("5. **Chose the geographically clean order** above — the original distance-optimal NW→SE sweep with the single timetable-forced change (Union City + Dumbarton pulled earlier). It uses only short, adjacent inter-agency hops, which makes its connections robust to real-world transfer variance. (`planner.py` can instead pure-minimize elapsed time and finds ~15.4 h orders, but those zig-zag across the bay — e.g. Oakland→Vallejo in 50 min — where the straight-line transfer estimate is optimistic and fragile by real transit. The clean sweep is the executable plan.)")
A("6. **Verified the chosen order leg-by-leg** with the clean sequential time-walk (the table above).\n")
A("### Binding constraints (real numbers)\n")
A("- **Dumbarton Express** — last trip **18:42**; the single tightest pin. (Note: on the current feed it runs ~05:20–18:42 *including midday trips*, not strictly commute-peak-only.) Caught here at **16:49**.")
A("- **Vacaville City Coach** (last 18:54) and **FAST** (last 19:00) — earliest-closing North-Bay/Solano locals; done before 09:10.")
A("- **Golden Gate Ferry** — last Larkspur→SF boat 19:15; taken at 13:00.")
A("- **SF Bay Ferry** — last boat 22:30; taken at 14:30.")
A("- **County Connection** (last 21:08) — done at 17:52.")
A("- Late-running services used to backfill the evening: **VTA** (to ~02:22), **Caltrain** (to 23:57), **SamTrans** (to ~03:38), **Tri Delta** (to 24:00), **Wheels** (to 23:05), **BART/AC Transit/Muni**.\n")
A("### Caveats\n")
A("- Connection times between agencies are estimated from straight-line distance between stops at an effective ~30 mph (with an 8-minute floor for walk/board). Real road/transit transfers can run longer, so pad 10–15 min per transfer in practice; the ~6.7 h of slack under 24 h absorbs this.")
A("- Each agency contributes one short *qualifying* ride (the minimum to count). You can lengthen any ride without breaking the schedule as long as you make the next listed connection.")
A("- Times are for the specific date above. Re-run `analyze_spans.py` / `planner.py` against a fresh 511 pull for any other date.\n")
open('../SCHEDULE.md','w').write('\n'.join(L))
print('\n'.join(L)[:1500])
print('...\n[SCHEDULE.md written]')
