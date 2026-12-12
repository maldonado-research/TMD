"""Plot paired comparisons from the Swedish study."""
import json
from pathlib import Path
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

here = Path(__file__).resolve().parent
data = json.loads((here/"results.json").read_text())["sites"]
ink, gray, seed, adult = "#122F42", "#425E6C", "#B34826", "#006E79"
fig = plt.figure(figsize=(10.6, 5.5), facecolor="white")
ax = fig.add_axes([.102, .212, .849, .567])
ax.spines[:].set_visible(False)
ax.set_xlim(.34, .80)
ax.set_ylim(-.48, 3.54)
ax.set_yticks(range(4), list(data)[::-1], color=ink, weight="bold", fontsize=12)
ax.set_xticks([.35, .40, .45, .50, .55, .60, .65, .70, .75])
ax.xaxis.set_major_formatter(PercentFormatter(1, 0))
ax.tick_params(length=0, pad=8)
ax.tick_params(axis="x", colors=gray, labelsize=11)
ax.axvline(.5, color=gray, lw=1.2, ls="--")
for i, (site,row) in enumerate(data.items()):
    y = 3-i
    ax.axhline(y, color="#DAE5E8", lw=1, zorder=0)
    xs = [r["common"] for k,r in row["traits"].items() if k!="lab"]
    ys = [y+(j-3.5)*.064 for j in range(8)]
    ax.scatter(xs, ys, color=adult, edgecolors="white", linewidth=.8, s=74, zorder=3)
    x = row["traits"]["lab"]["common"]
    ax.scatter(x, y, color=seed, edgecolors="white", linewidth=1, marker="D", s=105, zorder=4)
    ax.text(.799,y,f"{sum(x>v for v in xs)} / 8", color=ink, fontweight="bold",
            va="center", ha="right", fontsize=12, backgroundcolor="white")
fig.text(.045,.91,"Which traits track representation in spring?",weight="bold",color=ink,fontsize=21)
fig.text(.046,.839,"◆   Laboratory seed size",color=seed,fontsize=12,weight="bold")
fig.text(.344,.839,"●   Adult fecundity in eight gardens or years",color=adult,fontsize=12,weight="bold")
fig.text(.952,.83,"Seed leads",ha="right",color=ink,fontsize=10,weight="bold")
fig.text(.046,.088,"Chance the spring draw ranks above a uniform starting draw, with half credit for ties.",color=ink,fontsize=12)
fig.text(.046,.036,"184 Swedish Arabidopsis accessions   •   One row per field site   •   Reanalysis of Brachi et al. (2026)",color=gray,fontsize=10)
fig.savefig(here/"ranks.png",dpi=160)
