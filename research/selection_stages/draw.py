"""Redraw the two forecast comparisons from the saved scores."""
import csv
import json
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt

here = Path(__file__).resolve().parent
with (here/"arabidopsis/forecasts.tsv").open() as f:
    rows = [r for r in csv.DictReader(f, delimiter="\t") if r["cohort"] == "primary"]
plant = json.loads((here/"arabidopsis/results.json").read_text())["cohorts"]["primary"]
moth = json.loads((here/"moths/results.json").read_text())["held_out"]
ink, gray, good, bad = "#122F42", "#425E6C", "#00786E", "#B34826"
mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5, "text.color": ink,
                     "xtick.color": gray, "ytick.color": gray, "axes.labelcolor": ink})
fig = plt.figure(figsize=(11.5, 8.4), facecolor="white")


def text(x, y, s, size=11, col=ink, bold=False, **kwargs):
    fig.text(x, y, s, fontsize=size, color=col, weight="bold" if bold else "normal", **kwargs)


def panel(rect, values, names, lim, ticks):
    ax = fig.add_axes(rect)
    ax.spines[:].set_visible(False)
    ax.set_ylim(*lim)
    ax.set_xlim(-0.6, len(names)-0.4)
    ax.set_xticks(range(len(names)), names)
    ax.set_yticks(ticks)
    ax.tick_params(length=0, pad=6)
    ax.yaxis.grid(True, color="#DFE8EB", lw=0.9)
    ax.axhline(0, color=ink, lw=1)
    colors = [good if g >= 0 else bad for g in values]
    ax.bar(range(len(names)), values, width=0.62 if len(names)>10 else 0.46,
           color=colors, zorder=3)
    return ax


text(.055, .946, "When does extra information help a forecast?", 21, bold=True)
text(.055, .905, "Bars above zero show smaller errors than the baseline. Each bar represents one held-out line or year.", 11.4, gray)
text(.055, .842, "A    Fruit production in 20 Arabidopsis lines", 15, bold=True)
text(.055, .807, "Each line’s contribution to the percentage reduction in mean squared error from using mutation density.", 10.8, gray)
for site, bottom in [("Michigan", .601), ("Virginia", .400)]:
    data = [r for r in rows if r["site"] == site]
    names = [r["line"] for r in data]
    gains = [100*float(r["gain"])/(len(data)*plant[site]["reference_mse"]) for r in data]
    text(.055, bottom+.145, site, 12.5, bold=True)
    text(.944, bottom+.145, f"{-sum(gains):.1f}% higher error overall", 11.2, bad, True, ha="right")
    ax = panel([.091, bottom, .86, .13], gains, names, (-10.6, 4.6), [-10, -5, 0, 4])
    ax.set_yticklabels(["−10", "−5", "0", "+4"])
    if site == "Michigan":
        ax.tick_params(labelbottom=False)
text(.52, .343, "Published line number", 10.4, gray, ha="center")
text(.055, .275, "B    Melanic share among peppered moths still present", 15, bold=True)
text(.055, .239, "Binary Brier gain × 1,000,000 from adjusting the release share by retention in the other five years.", 10.8, gray)
gains = [r["gain"]*1e6 for r in moth["years"]]
ax = panel([.091, .087, .86, .14], gains, [str(r["year"]) for r in moth["years"]],
           (-115, 165), [-100, 0, 100])
for j, g in enumerate(gains):
    ax.text(j, g+(7 if g>0 else -7), f"{g:+.1f}", ha="center",
            va="bottom" if g>0 else "top", color=good if g>0 else bad, weight="bold")
text(.055, .014, "TMD   /   0.16.0      •      Reanalysis of Roles et al. (2016), Weng et al. (2019) and Cook et al. (2012)", 9.5, gray)
fig.savefig(here/"selection_stages.png", dpi=160)
