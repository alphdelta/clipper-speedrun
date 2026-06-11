"""Generate the Bay Area Clipper Speedrun PDF from the validated data.
Reads itinerary.json, spans.json, agencies.py and map.png; writes Clipper-Speedrun.pdf."""
import json, os
from agencies import AGENCIES
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, Image, HRFlowable, PageBreak)

HERE = os.path.dirname(os.path.abspath(__file__))
it = json.load(open(os.path.join(HERE, "itinerary.json")))
spans = json.load(open(os.path.join(HERE, "spans.json")))
byid = {a["id"]: a for a in AGENCIES}
NAME2ID = {a["name"]: a["id"] for a in AGENCIES}

INK = colors.HexColor("#0e1620")
ACCENT = colors.HexColor("#1769b0")
ACCENT2 = colors.HexColor("#2ea0ff")
MUT = colors.HexColor("#5b6b7a")
LIGHT = colors.HexColor("#eef3f8")
ZEBRA = colors.HexColor("#f3f7fb")

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Title"], fontName="Helvetica-Bold",
                    fontSize=26, textColor=INK, spaceAfter=2, leading=30)
SUB = ParagraphStyle("SUB", parent=ss["Normal"], fontSize=12.5, textColor=ACCENT,
                     alignment=TA_CENTER, spaceAfter=10, fontName="Helvetica-Bold")
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName="Helvetica-Bold",
                    fontSize=14.5, textColor=INK, spaceBefore=14, spaceAfter=6)
BODY = ParagraphStyle("BODY", parent=ss["Normal"], fontSize=10.3, textColor=INK,
                      leading=15, spaceAfter=6)
SMALL = ParagraphStyle("SMALL", parent=ss["Normal"], fontSize=8.6, textColor=MUT,
                       leading=12)
CELL = ParagraphStyle("CELL", parent=ss["Normal"], fontSize=8.7, textColor=INK, leading=11)
CELLB = ParagraphStyle("CELLB", parent=CELL, fontName="Helvetica-Bold")
CELLW = ParagraphStyle("CELLW", parent=CELL, textColor=colors.white, fontName="Helvetica-Bold", fontSize=8.9)
NOTE = ParagraphStyle("NOTE", parent=ss["Normal"], fontSize=9.6, textColor=INK, leading=14,
                      leftIndent=10, spaceAfter=3, bulletIndent=0)

story = []

def rule(c=ACCENT2, w=1.2):
    story.append(Spacer(1, 4)); story.append(HRFlowable(width="100%", thickness=w, color=c)); story.append(Spacer(1, 6))

# ---------- Title ----------
story.append(Spacer(1, 6))
story.append(Paragraph("Bay Area Clipper Speedrun", H1))
story.append(Paragraph("All 24 Clipper transit agencies, ridden in a single day", SUB))
story.append(Paragraph(
    f"<b>Timetable-validated</b> against live GTFS for <b>{it['dow']} {it['date']}</b> &nbsp;&middot;&nbsp; "
    f"start <b>{it['start']}</b> (Santa Rosa) &rarr; finish <b>{it['end']}</b> (San Jose) &nbsp;&middot;&nbsp; "
    f"<b>{it['makespan_h']} h</b> elapsed (~6.7 h of slack under 24 h).",
    ParagraphStyle("c", parent=BODY, alignment=TA_CENTER)))
rule()

story.append(Paragraph(
    "The goal: at least one ride on every one of the 24 Bay Area transit agencies that accept Clipper, "
    "within a single 24-hour window. The route below is the geographically optimal NW&rarr;SE sweep "
    "(an open-path TSP over each agency&rsquo;s boarding hub), adjusted by exactly one change that the real "
    "timetables force: <b>Union City Transit + Dumbarton Express are pulled earlier</b> (right after AC Transit), "
    "because <b>Dumbarton&rsquo;s last trip is 18:42</b>. Every leg below is a real scheduled trip caught before "
    "that agency&rsquo;s last departure, and both ferries are genuine bay crossings.", BODY))

# ---------- Map ----------
img = Image(os.path.join(HERE, "map.png"))
maxw = 6.9 * inch
img.drawWidth = maxw
img.drawHeight = maxw * 950.0 / 1400.0
story.append(Spacer(1, 4))
story.append(img)
story.append(Paragraph("Coverage areas (shaded) and the validated visiting order (numbered 1&ndash;24, dashed line). "
                       "~224 straight-line miles end to end.", SMALL))

story.append(PageBreak())

# ---------- Itinerary table ----------
story.append(Paragraph("The validated 24-hour itinerary", H2))
story.append(Paragraph("Each agency contributes one qualifying ride; you can lengthen any ride as long as you make the next connection.", SMALL))
story.append(Spacer(1, 6))

head = [Paragraph(t, CELLW) for t in ["#", "Agency", "Route", "Board stop", "Dep", "Alight stop", "Arr", "Wait", "Last"]]
rows = [head]
for l in it["legs"]:
    wait = "&mdash;" if l["wait_to_next_min"] is None else f"{l['wait_to_next_min']}m"
    rows.append([
        Paragraph(str(l["n"]), CELLB),
        Paragraph(l["agency"], CELLB),
        Paragraph(str(l["route"]), CELL),
        Paragraph(l["board"], CELL),
        Paragraph(f"<b>{l['depart']}</b>", CELL),
        Paragraph(l["alight"], CELL),
        Paragraph(f"<b>{l['arrive']}</b>", CELL),
        Paragraph(wait, CELL),
        Paragraph(l["last_trip"], CELL),
    ])
col = [0.32, 1.15, 0.55, 1.43, 0.50, 1.43, 0.50, 0.49, 0.50]
tbl = Table(rows, colWidths=[c * inch for c in col], repeatRows=1)
st = [("BACKGROUND", (0, 0), (-1, 0), ACCENT),
      ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
      ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
      ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
      ("LINEBELOW", (0, 0), (-1, 0), 0.8, ACCENT),
      ("GRID", (0, 1), (-1, -1), 0.4, colors.HexColor("#dbe4ec"))]
for i in range(1, len(rows)):
    if i % 2 == 0:
        st.append(("BACKGROUND", (0, i), (-1, i), ZEBRA))
# highlight Dumbarton row (n==18)
for i, l in enumerate(it["legs"], 1):
    if l["id"] == "dumbarton":
        st.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#fff2cc")))
        st.append(("BOX", (0, i), (-1, i), 0.9, colors.HexColor("#e0a800")))
tbl.setStyle(TableStyle(st))
story.append(tbl)
story.append(Spacer(1, 6))
story.append(Paragraph("The highlighted row is the binding constraint: <b>Dumbarton Express</b> (last trip 18:42), caught at 16:49.", SMALL))

story.append(PageBreak())

# ---------- Service spans ----------
story.append(Paragraph("Per-agency service spans on this day (real GTFS)", H2))
story.append(Paragraph("First and last scheduled departure from the boarding hub used above.", SMALL))
story.append(Spacer(1, 6))
shead = [Paragraph(t, CELLW) for t in ["#", "Agency", "Boarding hub", "First", "Last"]]
srows = [shead]
for l in it["legs"]:
    ag = l["id"]; sp = spans[ag]
    srows.append([Paragraph(str(l["n"]), CELLB), Paragraph(l["agency"], CELLB),
                  Paragraph(sp["board"], CELL), Paragraph(sp["first"], CELL), Paragraph(sp["last"], CELL)])
stbl = Table(srows, colWidths=[0.3*inch, 1.5*inch, 3.0*inch, 0.7*inch, 0.7*inch], repeatRows=1)
sst = [("BACKGROUND", (0, 0), (-1, 0), ACCENT), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
       ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
       ("LEFTPADDING", (0, 0), (-1, -1), 5),
       ("GRID", (0, 1), (-1, -1), 0.4, colors.HexColor("#dbe4ec"))]
for i in range(1, len(srows)):
    if i % 2 == 0:
        sst.append(("BACKGROUND", (0, i), (-1, i), ZEBRA))
stbl.setStyle(TableStyle(sst))
story.append(stbl)
story.append(Paragraph("Times past 24:00 denote after-midnight service (GTFS convention).", SMALL))

# ---------- Constraints ----------
story.append(Paragraph("Binding constraints (real numbers)", H2))
for b in [
    "<b>Dumbarton Express</b> &mdash; last trip <b>18:42</b>; the single tightest pin. On the current feed it runs ~05:20&ndash;18:42 <i>including midday trips</i>, not strictly commute-peak-only as older schedules suggested. Caught here at 16:49.",
    "<b>Vacaville City Coach</b> (last 18:54) and <b>FAST</b> (last 19:00) &mdash; earliest-closing North-Bay/Solano locals; done before 09:10.",
    "<b>Golden Gate Ferry</b> &mdash; last Larkspur&rarr;SF boat 19:15; taken at 13:00.",
    "<b>SF Bay Ferry</b> &mdash; last boat 22:30; taken at 14:30.",
    "<b>County Connection</b> (last 21:08) &mdash; done at 17:52.",
    "Late-running services backfill the evening: VTA, Caltrain (23:57), SamTrans, Tri Delta, Wheels (23:05), BART, AC Transit, Muni.",
]:
    story.append(Paragraph("&bull;&nbsp; " + b, NOTE))

story.append(PageBreak())

# ---------- Agencies ----------
story.append(Paragraph("The 24 agencies", H2))
story.append(Paragraph("The official MTC Clipper BayPass list, in the validated riding order.", SMALL))
story.append(Spacer(1, 6))
ahead = [Paragraph(t, CELLW) for t in ["#", "Agency", "Region", "What it is"]]
arows = [ahead]
for l in it["legs"]:
    a = byid[l["id"]]
    arows.append([Paragraph(str(l["n"]), CELLB), Paragraph(a["name"], CELLB),
                  Paragraph(a["region"], CELL), Paragraph(a.get("full", "") + " " + a.get("note", ""), CELL)])
atbl = Table(arows, colWidths=[0.3*inch, 1.35*inch, 1.05*inch, 4.2*inch], repeatRows=1)
ast = [("BACKGROUND", (0, 0), (-1, 0), ACCENT), ("VALIGN", (0, 0), (-1, -1), "TOP"),
       ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
       ("LEFTPADDING", (0, 0), (-1, -1), 5),
       ("GRID", (0, 1), (-1, -1), 0.4, colors.HexColor("#dbe4ec"))]
for i in range(1, len(arows)):
    if i % 2 == 0:
        ast.append(("BACKGROUND", (0, i), (-1, i), ZEBRA))
atbl.setStyle(TableStyle(ast))
story.append(atbl)

# ---------- Methodology ----------
story.append(Paragraph("How the route was validated", H2))
for i, b in enumerate([
    "<b>Pulled live GTFS</b> for all 24 agencies from the 511 SF Bay Open-Data API &mdash; the authoritative source, and the only one carrying the small operators (Petaluma, Vacaville, Dumbarton, etc.).",
    "<b>Picked a concrete weekday</b> where every feed is in service. AC Transit and Dumbarton&rsquo;s feeds end 2026-06-12/13, so the validated date is Wed 2026-06-10.",
    "<b>Resolved each agency&rsquo;s real boarding hub</b> (busiest stop near its hub) and extracted every real trip departing it on the target date, with downstream stop times.",
    "<b>Checked feasibility</b> with a time-walk: each agency ridden within its span and before its last trip, with feasible transfer time between the previous ride&rsquo;s alighting point and the next boarding stop.",
    "<b>Chose the geographically clean order</b> (distance-optimal sweep + the one forced change). It uses only short, adjacent hops, making connections robust to real-world transfer variance. A pure makespan-minimizer finds ~15.4 h orders, but those zig-zag across the bay where transfer estimates are fragile.",
    "<b>Verified leg-by-leg</b> with the sequential time-walk shown in the itinerary table.",
], 1):
    story.append(Paragraph(f"<b>{i}.</b>&nbsp; " + b, NOTE))

story.append(Paragraph("Caveats", H2))
for b in [
    "Connection times between agencies are estimated from straight-line distance at an effective ~30 mph with an 8-minute floor for walk/board. Real road/transit transfers can run longer &mdash; pad 10&ndash;15 min per transfer in practice; the ~6.7 h of slack absorbs this.",
    "Each agency contributes one short qualifying ride (the minimum to count). Lengthen any ride freely as long as you make the next listed connection.",
    "Times are for Wed 2026-06-10. Re-run the validation pipeline against a fresh 511 pull for any other date.",
]:
    story.append(Paragraph("&bull;&nbsp; " + b, NOTE))

def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(MUT)
    canvas.drawString(0.75 * inch, 0.5 * inch,
                      "Bay Area Clipper Speedrun  \u00b7  github.com/alphdelta/clipper-speedrun  \u00b7  validated against live 511 GTFS")
    canvas.drawRightString(7.75 * inch, 0.5 * inch, "Page %d" % doc.page)
    canvas.restoreState()

doc = SimpleDocTemplate(os.path.join(HERE, "Clipper-Speedrun.pdf"), pagesize=letter,
                        leftMargin=0.75*inch, rightMargin=0.75*inch,
                        topMargin=0.7*inch, bottomMargin=0.7*inch,
                        title="Bay Area Clipper Speedrun", author="alphdelta")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("wrote Clipper-Speedrun.pdf")
