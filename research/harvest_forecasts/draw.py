"""Render the released checks with Matplotlib."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from panels import read,ROOT

ink,muted,teal,orange,blue='#162f43','#405968','#006c67','#b34714','#214e82'
plt.rcParams.update({'font.size':11.5,'text.color':ink,'xtick.color':muted,
                     'ytick.color':ink,'font.family':'DejaVu Sans'})
fig=plt.figure(figsize=(14.6,7.1),facecolor='white')
a=fig.add_axes((.154,.277,.33,.39))
b=fig.add_axes((.669,.277,.285,.39))
fig.text(.045,.92,'TMD   /   SEEDLING FORECASTS                    0.19.0',size=11,weight='bold',color=teal)
fig.text(.045,.841,'How much does it matter which seeds we follow?',size=24,weight='bold')
fig.text(.045,.78,'Change in log score (nats). Positive values favor the new forecast. The panels use different scales.',size=14,color=muted)
fig.text(.045,.697,'A    Predicting shares in the later harvest',size=15,weight='bold')
fig.text(.555,.697,'B    Which rockcress family appeared first?',size=15,weight='bold')
for ax in a,b:
    for s in ax.spines.values():
        s.set_visible(False)
    ax.grid(axis='x',color='#dce5ec',linewidth=.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0,pad=7)
    ax.axvline(0,color=ink,linewidth=1)
rows=[r for r in read('setting_limits.csv') if r['target'] in ('2022','2017') and r['scenario']=='main']
assert len(rows)==5
for j,r in enumerate(rows):
    x,y=float(r['other_best']),float(r['same_fixed'])
    a.plot([x,y],[4-j]*2,color='#9eafba',lw=2)
    a.scatter(x,4-j,color=orange,s=85,marker='D',zorder=4)
    a.scatter(y,4-j,color=teal,s=105,zorder=4)
a.set(ylim=(-.55,4.55),xlim=(-.0006,.0093),xticks=[0,.002,.004,.006,.008])
a.set_yticks(range(4,-1,-1),['Oak  15°C','Oak  20°C','Oak  25°C','Monkeyflower  even','Monkeyflower  odd'])
def key(marker,c,label):
    return Line2D([0],[0],ls='',marker=marker,ms=9,color=c,label=label)
a.legend(handles=[key('o',teal,'Same harvest, fixed weight'),key('D',orange,'Earlier harvest, best weight')],
         loc='upper center',bbox_to_anchor=(.38,-.14),ncol=2,frameon=False,handlelength=1,columnspacing=1.2,fontsize=11)
for j,r in enumerate(read('first_summary.csv')):
    low,high,mid,all_seeds=[float(r[k]) for k in ('lower','upper','uniform','eventual')]
    y=1-j
    b.plot([low,high],[y,y],color=blue,lw=3,marker='|',ms=14)
    b.scatter(mid,y,s=90,color=blue,zorder=4)
    b.scatter(all_seeds,y-.20,color=teal,s=84,marker='s',zorder=4)
    for val in (low,high):
        b.text(val,y+.13,format(val,'+.3f').replace('-','−'),ha='center',color=blue,weight='bold')
b.set(ylim=(-.55,1.55),xlim=(-.13,.394),xticks=[-.1,0,.1,.2,.3])
b.set_yticks([1,0],['Same mother','Mass correction'])
b.legend(handles=[key('o',blue,'Equal chance among candidates'),key('s',teal,'All germinations')],
         loc='upper center',bbox_to_anchor=(.38,-.14),ncol=2,frameon=False,handlelength=1,columnspacing=1,fontsize=11)
fig.add_artist(Line2D([.045,.959],[.143,.143],transform=fig.transFigure,color='#cbd7df'))
fig.text(.045,.092,'A   Gains over equal shares. The earlier forecast gets its best mix of past rates and equal shares for each test.',size=11.6)
fig.text(.045,.046,'B   Gains over another mother’s record. Lines span possible first-family scores given the recorded dates.',size=11.6)
fig.savefig(ROOT/'harvests.png',dpi=155)
