"""Render the report chart from the checked score tables."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

from datasets import rows, ROOT

ink = "#142F46"
sub = "#445D70"
teal = "#00786D"
rust = "#B04B25"
blue = "#3659A0"
fig = plt.figure(figsize=(10,9.5), facecolor="white")
plt.rcParams.update({"font.size":11,"text.color":ink,"axes.labelcolor":sub,
                     "xtick.color":sub,"ytick.color":ink})
fig.text(.055,.952,"When does an early measurement help?",weight="bold",size=22)
fig.text(.055,.912,"Mean change in log score compared with starting shares, in nats. Higher is better.",color=sub,size=12)
ax=fig.add_axes([.31,.539,.63,.29])


def setup(ax, labels, minimum, maximum, ticks):
    ax.set_axisbelow(True)
    ax.set_xlim(minimum,maximum)
    ax.set_xticks(ticks)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos: f"{x:+.2f}".replace("-","−") if x!=0 else "0"))
    ax.set_yticks(range(len(labels)), labels)
    ax.set_ylim(len(labels)-.5,-.5)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.grid(axis="x",color="#DBE4EB")
    ax.axvline(0,color="#8196A4",lw=1)
    ax.tick_params(length=0,pad=8)


panels = ["sweden","region","pea","forward","descendant"]
summary = {(r["panel"],r["model"]):float(r["log_gain"]) for r in rows("summary.csv")
           if r["penalty"]=="0.1" and r["reference"]=="start"}
setup(ax,["Sweden  ·  site held out","Sweden  ·  site and region","US  ·  later siblings",
          "US  ·  earlier training years","US  ·  offspring"],-.05,.165,[-.05,0,.05,.10,.15])
for j,(model,name,col) in enumerate([("adult","Adult output",blue),("early","Seed size or flowering",teal),("both","Both",rust)]):
    v = [summary[p,model] for p in panels]
    ax.barh(np.arange(5)+(j-1)*.22,v,height=.17,color=col,label=name)
ax.legend(loc="lower left",bbox_to_anchor=(-.42,1.04),ncol=3,frameon=False,handlelength=1.3)
fig.text(.055,.463,"Seed size in Sweden helped within regions of origin",weight="bold",size=16)
fig.text(.055,.43,"Adding seed size to adult output changed two parts of the score in opposite directions.",color=sub)
ax=fig.add_axes([.15,.152,.79,.22])
data = [r for r in rows("partition.csv") if r["base"]=="adult"]
setup(ax,[r["site"] for r in data],-.15,.35,[-.10,0,.10,.20,.30])
for key,name,col in [("between","Regional shares",rust),("within","Lines within regions",teal)]:
    v = [float(r[key]) for r in data]
    ax.barh(np.arange(4),v,color=col,height=.55,label=name)
ax.scatter([float(r["log_gain"]) for r in data],np.arange(4),color=ink,marker="D",s=76,
           edgecolor="white",linewidth=1.15,zorder=4,label="Net change")
ax.legend(loc="lower left",bbox_to_anchor=(-.13,1.01),ncol=3,frameon=False,handlelength=1.3)
fig.text(.055,.077,"Each test site gets equal weight. In the offspring comparison, other sites’ offspring supply the training data.",size=10,color=sub)
fig.text(.055,.049,"Sources   Brachi et al. (2026)   /   Shaw et al. (2026)                                     TMD   ·   0.17.0",size=10,color=sub)
fig.savefig(ROOT/"forecasts.png",dpi=180)
