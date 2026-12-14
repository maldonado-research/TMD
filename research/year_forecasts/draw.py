"""Build the report figure from exact average losses."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from data import HERE, table

ink = "#142e3e"
grey = "#486071"
teal = "#066d69"
rust = "#a64a16"
light = "#e7edf0"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"text.color":ink,
                     "xtick.color":grey,"ytick.color":grey,"axes.labelcolor":grey})
fig = plt.figure(figsize=(13,8),facecolor="white")


def title(x,y,s,n=11,c=ink,bold=False):
    fig.text(x,y,s,fontsize=n,color=c,fontweight="bold" if bold else "normal",va="top")


title(.045,.956,"MUTATION BY NATURAL DOMINANCE    /    0.20.0     •     FORECASTS ACROSS HARVESTS",10,teal,True)
title(.045,.907,"How much does a local observation help?",23,ink,True)
title(.045,.848,"Compare one local measurement with the average of two measurements from different outside sources in the same harvest.",11,grey)
title(.045,.765,"A    European beech in Poland",15,ink,True)
title(.045,.722,"One measurement is a single record. Each row gives",10,grey)
title(.045,.698,"equal weight to districts assessed by the same method.",10,grey)
title(.552,.765,"B    Iberodes in Spain",15,ink,True)
title(.552,.722,"One measurement averages the indicated number of trays.",10,grey)
title(.552,.698,"Each cell shows which forecast had lower mean squared error.",10,grey)

ax = fig.add_axes([.17,.228,.32,.39])
losses = table("controls.csv")
ax.set_xlim(-32,35)
ax.set_ylim(-.7,11.8)
ax.axvline(0,color=ink,lw=1)
ax.set_xticks([-30,-20,-10,0,10,20,30])
ax.set_xlabel("Change in error relative to one local record (%)",labelpad=9)
labels = {"BARW":"Staining", "KIEL":"Germination", "KROJ":"Cutting"}
ticks = []
for i,v in enumerate(losses):
    y = 11-i
    ticks.append(labels[v["method"]]+"  "+v["year"])
    a,b = [100*(float(v[key])/float(v["local_mse"])-1)
           for key in ("two_outside_mse","random_other_mse")]
    ax.plot([a,b],[y,y],lw=1.4,color="#a9bbc4")
    ax.scatter(a,y,s=55,color=rust,zorder=3)
    ax.scatter(b,y,s=46,facecolor="white",edgecolor=ink,lw=1.5,zorder=3)
ax.set_yticks(range(11,-1,-1),ticks)
ax.tick_params(axis="both",length=0,pad=7,labelsize=9.5)
ax.spines[:].set_visible(False)
ax.grid(axis="x",color=light,lw=.75)
ax.set_axisbelow(True)
title(.165,.651,"●  Two outside records",10,rust,True)
title(.341,.651,"○  One outside",10,ink,True)

cells = table("tray_scores.csv")
box = fig.add_axes([.543,.197,.417,.425])
box.set_xlim(-1.25,6.04)
box.set_ylim(-1,14)
box.axis("off")
for j in range(6):
    box.text(j+.5,13.38,str(j+1),ha="center",va="center",weight="bold")
for idx,(soil,year) in enumerate((s,y) for s in ["1","2"] for y in
                                 ["2013","2016","2017","2018","2020","2021"]):
    y = 12-idx-(idx>=6)*.7
    box.text(-.12,y,year,ha="right",va="center",color=grey)
    for j in range(6):
        cell, = [row for row in cells if (row["year"],row["soil"],int(row["r"]))==(year,soil,j+1)]
        local = float(cell["outside_gain"])<0
        box.add_patch(FancyBboxPatch((j+.04,y-.42),.92,.84,
                      boxstyle="round,pad=0.01,rounding_size=0.06",
                      linewidth=0,facecolor=teal if local else "#fae5d6"))
        box.text(j+.5,y,"Local" if local else "Pair",ha="center",va="center",size=9,
                 color="white" if local else "#843d18",weight="bold" if local else "normal")
for y,s in [(9.5,"Sand"),(2.8,"Mixed")]:
    box.text(-1.05,y,s,rotation=90,ha="center",va="center",weight="bold",color=grey)
title(.675,.651,"Trays per measurement",10,ink,True)
title(.583,.185,"Local = one population",10,teal,True)
title(.77,.185,"Pair = two other populations",10,rust,True)
fig.add_artist(plt.Line2D([.045,.955],[.137,.137],color=light))
title(.045,.116,"The pair uses twice as many observations. When each forecast uses two records, replacing one outside record with a local one",10.5)
title(.045,.091,"improves mean squared error in 11 of the 12 Polish comparisons. The 2010 Iberodes collection had no emergences and tied at every size.",10.5)
title(.045,.045,"Derived from Fuchs et al. (2026) and Sánchez Vilas et al. (2026). Rows reuse sources. Comparisons are descriptive.",9,grey)
fig.savefig(HERE/"years.png",dpi=155)
plt.close(fig)
