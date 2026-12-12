"""Compare forecast gains and the influence of individual destination countries."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from panels import ROOT,read

ink,muted,teal,orange='#142E40','#405D70','#006F70','#B14C1A'
plt.rcParams.update({'font.size':12,'text.color':ink,'xtick.color':muted,
                     'ytick.color':ink,'font.family':'DejaVu Sans'})
fig=plt.figure(figsize=(13.8,7.4),facecolor='white')
a=fig.add_axes((.136,.265,.323,.422))
b=fig.add_axes((.658,.265,.287,.422))
fig.text(.047,.927,'TMD   /   FIELD FORECASTS                                         0.18.0',size=11,weight='bold',color=teal)
fig.text(.047,.843,'How well does seed weight predict seedling shares?',size=24,weight='bold')
fig.text(.047,.786,'Gains over equal shares in held-out countries. Positive values mean more accurate forecasts.',size=14,color=muted)
fig.text(.047,.707,'A    Average gain by species',size=15,weight='bold')
fig.text(.554,.707,'B    Beech regional shares by country',size=15,weight='bold')
def main(name):
    return [r for r in read(name+'.csv') if (r['variant'],r['penalty'],r['model'],r['base'])
            ==('main','0.1','weight','start')]
rows=main('summary')
for ax in a,b:
    for s in ax.spines.values():
        s.set_visible(False)
    ax.grid(axis='x',color='#DFE7ED',linewidth=.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0,pad=7)
    ax.axvline(0,color=ink,linewidth=1)
for j,r in enumerate(rows):
    for field,dy,color in [('within',.17,teal),('between',-.17,orange)]:
        x,y=float(r[field]),2-j+dy
        a.barh(y,x,.22,color=color)
        a.scatter(x,y,color=color,s=24)
        a.text(max(x,0)+.005,y,format(x,'+.5f').replace('-','−'),va='center',size=11,color=color,weight='bold')
a.set_yticks([2,1,0],['Silver birch','Silver fir','Beech'])
a.set(ylim=(-.52,2.52),xlim=(-.015,.2),xticks=[0,.05,.1,.15,.2])
a.legend(handles=[Line2D([0],[0],color=c,lw=7,label=t) for c,t in
                  [(teal,'Within regions'),(orange,'Regional shares')]],
         loc='upper center',bbox_to_anchor=(.48,-.137),ncol=2,frameon=False,handlelength=1.1,columnspacing=1.5)
bee=sorted((r for r in main('countries') if r['species']=='beech'),key=lambda r:float(r['between']))
for i,r in enumerate(bee):
    x=float(r['between'])
    b.plot([0,x],[i,i],color=orange,linewidth=2.5)
    b.scatter(x,i,color=orange,s=50,zorder=3)
    if x>0:
        b.text(x-.001,i-.37,'One emergence',ha='right',va='top',size=11,color=orange,weight='bold')
b.set_yticks(range(8),[r['country'] for r in bee])
b.set(ylim=(-.52,7.52),xlim=(-.0056,.0155),xticks=[-.005,0,.005,.01,.015])
b.text(.5,-.21,'Each country contributes one eighth of the mean.',transform=b.transAxes,ha='center',size=11,color=muted)
fig.add_artist(Line2D([.047,.956],[.13,.13],transform=fig.transFigure,color='#CFDDE4'))
fig.text(.047,.081,'Both axes show change in log score (nats). Panel B uses a finer scale. Birch uses rates under equal sowing.',color=muted,size=11.5)
fig.text(.047,.04,'Sources   Solé-Medina et al. (2020) and Csilléry et al. (2026)     /     TMD reanalysis',size=10.5,color=muted)
fig.savefig(ROOT/'regions.png',dpi=170)
