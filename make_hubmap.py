"""Render the hub-graph figure for the PDF/map: ~33 Bay Area transfer hubs at
their real lat/lon, the chosen route's qualifying rides (solid, numbered) and
connector repositioning rides (dashed grey). Also emits parity.json (zone degree
/ parity table, golden's framing)."""
import json, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "validate"))
import pickle
H = pickle.load(open(os.path.join(HERE, "validate", "hubs.pkl"), "rb"))
HUBS = H["HUBS"]
it = json.load(open(os.path.join(HERE, "itinerary_hub.json")))

# zone of each hub (geography fixed per golden's finer-graph request)
ZONE = {
    "North Bay": ["SantaRosa", "Petaluma", "Novato"],
    "Marin": ["SanRafael", "Larkspur", "Sausalito"],
    "San Francisco": ["SF", "SFCaltrain", "DalyCity"],
    "Solano": ["Napa", "Fairfield", "Vacaville", "Vallejo"],
    "West Contra Costa": ["Hercules", "ElCerrito", "Richmond"],
    "Oakland/East Bay": ["Oakland", "Berkeley", "SanLeandro", "Hayward"],
    "Diablo Valley": ["WalnutCreek", "Concord", "PleasantHill", "Dublin", "Antioch", "Pittsburg"],
    "Peninsula/South Bay": ["Fremont", "UnionCity", "Millbrae", "SanMateo",
                            "RedwoodCity", "PaloAlto", "MountainView", "SanJose"],
}
HUB2ZONE = {h: z for z, hs in ZONE.items() for h in hs}
ZCOL = {
    "North Bay": "#d62728", "Marin": "#ff7f0e", "San Francisco": "#1f77b4",
    "Solano": "#9467bd", "West Contra Costa": "#8c564b", "Oakland/East Bay": "#2ca02c",
    "Diablo Valley": "#e377c2", "Peninsula/South Bay": "#17becf",
}


def xy(hub):
    la, lo, _ = HUBS[hub]
    return lo, la


def render():
    fig, ax = plt.subplots(figsize=(11, 12))
    # connector + qualify legs
    qn = 0
    for s in it["timeline"]:
        a, b = s["from_hub"], s["to_hub"]
        if a == b:
            continue  # out-and-back: drawn as a marker, not a line
        (x0, y0), (x1, y1) = xy(a), xy(b)
        if s["role"] == "qualify":
            ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                        arrowprops=dict(arrowstyle="-|>", color="#0e1620", lw=2.0, alpha=0.85))
        else:
            ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                        arrowprops=dict(arrowstyle="-|>", color="#9aa7b3", lw=1.1,
                                        linestyle=(0, (4, 3)), alpha=0.8))
    # number qualifying legs in order
    qi = 0
    for s in it["timeline"]:
        if s["role"] != "qualify":
            continue
        qi += 1
        hub = s["to_hub"] if s["to_hub"] != s["from_hub"] else s["from_hub"]
        x, y = xy(hub)
        ax.text(x, y + 0.012, str(qi), fontsize=8, fontweight="bold", color="white",
                ha="center", va="center",
                bbox=dict(boxstyle="circle,pad=0.18", fc="#1769b0", ec="white", lw=0.6))
    # hubs
    for hub, (la, lo, r) in HUBS.items():
        z = HUB2ZONE.get(hub, "")
        ax.scatter([lo], [la], s=90, c=ZCOL.get(z, "#888"), edgecolors="white",
                   linewidths=0.8, zorder=5)
        ax.text(lo + 0.006, la - 0.004, hub, fontsize=6.6, color="#33414e", zorder=6)
    handles = [Line2D([0], [0], marker="o", color="w", markerfacecolor=c,
                      markersize=9, label=z) for z, c in ZCOL.items()]
    handles += [Line2D([0], [0], color="#0e1620", lw=2, label="qualifying ride (agency = edge)"),
                Line2D([0], [0], color="#9aa7b3", lw=1.2, ls="--", label="connector (repositioning)")]
    ax.legend(handles=handles, loc="lower left", fontsize=8, framealpha=0.95)
    ax.set_title("Hub graph — every qualifying ride is a real single-agency hop between two hubs\n"
                 "(numbers = visiting order of the 24 agencies)", fontsize=12, fontweight="bold")
    ax.set_xlabel("longitude"); ax.set_ylabel("latitude")
    ax.set_aspect(1.28)
    ax.grid(True, color="#eef3f8")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "hubmap.png"), dpi=150)
    print("wrote hubmap.png")


def parity():
    # degree of each zone = number of route legs that cross its boundary
    deg = {z: 0 for z in ZONE}
    seq = []
    for s in it["timeline"]:
        za, zb = HUB2ZONE.get(s["from_hub"]), HUB2ZONE.get(s["to_hub"])
        if za and zb and za != zb:
            deg[za] += 1; deg[zb] += 1
            seq.append((za, zb))
    AG = {
        "North Bay": "Santa Rosa CityBus, Petaluma Transit, Sonoma County Transit, SMART",
        "Marin": "Golden Gate Transit, Marin Transit, Golden Gate Ferry",
        "San Francisco": "Muni, SF Bay Ferry",
        "Solano": "Napa Valley VINE, SolTrans, FAST, Vacaville City Coach",
        "West Contra Costa": "WestCAT",
        "Oakland/East Bay": "AC Transit, BART",
        "Diablo Valley": "County Connection, Tri Delta Transit, Wheels (LAVTA)",
        "Peninsula/South Bay": "SamTrans, Caltrain, VTA, Dumbarton Express, Union City Transit",
    }
    rows = []
    for z in ZONE:
        d = deg[z]
        role = "endpoint" if d % 2 == 1 else "pass-through"
        rows.append({"zone": z, "agencies": AG[z], "degree": d,
                     "parity": "odd" if d % 2 else "even", "role": role})
    json.dump({"zones": rows, "boundary_sequence": seq},
              open(os.path.join(HERE, "parity.json"), "w"), indent=2)
    print("wrote parity.json")
    for r in rows:
        print(f"  {r['zone']:22} deg {r['degree']}  {r['parity']:4} -> {r['role']}")


if __name__ == "__main__":
    render()
    parity()
