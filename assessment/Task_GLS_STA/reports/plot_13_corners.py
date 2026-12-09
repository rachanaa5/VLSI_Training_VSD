import csv
from pathlib import Path
import matplotlib.pyplot as plt

root = Path("assessment/GLS_STA")
csvfile = root / "reports/multicorner_results.csv"
out = root / "plots"
out.mkdir(exist_ok=True)

rows = list(csv.DictReader(csvfile.open()))
corners = list(dict.fromkeys(r["corner"] for r in rows))

def values(scenario, field):
    lookup = {
        r["corner"]: float(r[field])
        for r in rows
        if r["scenario"] == scenario and r[field] not in ("", "None", "-INF")
    }
    return [lookup.get(c, float("nan")) for c in corners]

def comparison(field, title, ylabel, filename):
    x = range(len(corners))
    ref = values("reference", field)
    mod = values("modified", field)

    plt.figure(figsize=(13, 6))
    plt.plot(x, ref, marker="o", label="Reference SDC")
    plt.plot(x, mod, marker="s", label="Modified SDC")
    plt.axhline(0, linestyle="--")
    plt.xticks(x, corners, rotation=60, ha="right")
    plt.title(title)
    plt.xlabel("PVT corner")
    plt.ylabel(ylabel)
    plt.grid(True, axis="y")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out / filename, dpi=200)
    plt.close()

comparison("setup_path_slack_ns",
          "Setup path slack vs PVT corner",
          "Worst reported setup path slack (ns)",
          "graph1_setup_slack.png")

comparison("hold_path_slack_ns",
          "Hold path slack vs PVT corner",
          "Worst reported hold path slack (ns)",
          "graph2_hold_slack.png")

# WNS/TNS are -INF from OpenSTA for every corner. Produce transparent
# status plots rather than inventing numeric values.
for field, title, filename in [
    ("reported_wns", "WNS status by PVT corner", "graph3_wns_status.png"),
    ("reported_tns", "TNS status by PVT corner", "graph4_tns_status.png"),
]:
    plt.figure(figsize=(13, 4))
    x = range(len(corners))
    plt.bar(x, [1] * len(corners))
    plt.xticks(x, corners, rotation=60, ha="right")
    plt.yticks([])
    plt.ylabel("Unavailable")
    plt.title(title + " — OpenSTA returned -INF (not numeric)")
    plt.text(0.5, 0.5, "Aggregate metric unavailable; do not interpret as zero",
             transform=plt.gca().transAxes, ha="center")
    plt.tight_layout()
    plt.savefig(out / filename, dpi=200)
    plt.close()

print("Created:")
for p in sorted(out.glob("graph*.png")):
    print(p)
