"""Recreate forecast.png with Matplotlib 3.10.8, DejaVu Sans."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter
from predict import read, ROOT

ink, gray, sea, rust, faint = '#112f3b','#455e6b','#00796e','#b44b23','#d9e2e4'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':ink,
                     'axes.labelcolor':gray,'xtick.color':gray,'ytick.color':gray,
                     'axes.titleweight':'bold','axes.titlelocation':'left',
                     'axes.spines.top':False, 'axes.spines.right':False,
                     'axes.spines.left':False,'axes.spines.bottom':False})
fig = plt.figure(figsize=(13.6,8.5),facecolor='white')
fig.text(.049,.946,'MUTATION BY NATURAL DOMINANCE     /     0.21.0                                      EUROPEAN BEECH     •     18 FIELD TRIALS',fontsize=11,color=sea,weight='bold')
fig.text(.049,.88,'Matching seed origin helped less across field blocks',fontsize=24,weight='bold')
fig.text(.05,.833,'Predicting height with one measurement from the same origin or an average from two other origins',fontsize=14)
ax = fig.add_axes([.115,.17,.42,.545])
bx = fig.add_axes([.65,.415,.292,.30])
for a in [ax,bx]:
    a.set_axisbelow(True)
    a.tick_params(axis='both',length=0,pad=7)
ax.set_title('Advantage of matching at three records',pad=19,fontsize=14)
d = {(z['site'],z['direction']):100*(float(z['pair'])-float(z['match']))/float(z['single'])
     for z in read('scores.csv') if z['r']=='3'}
names = sorted([s for s,t in d if t=='2to2'],key=lambda s:d[s,'2to3'])
ax.grid(axis='x',color=faint)
ax.axvline(0,color=gray,linewidth=1.5)
for i,s in enumerate(names):
    a,b = d[s,'2to2'], d[s,'2to3']
    ax.plot([b,a],[i,i],color='#acc1c7',lw=2.2,zorder=2)
    ax.scatter(a,i,c=sea,s=63,edgecolor='white',lw=.7,zorder=3)
    ax.scatter(b,i,c=rust,s=56,marker='D',edgecolor='white',lw=.7,zorder=4)
ax.set(yticks=range(len(names)),yticklabels=names,xticks=range(-40,41,10),xlim=(-41,42),ylim=(-.6,17.6))
ax.tick_params(axis='y',labelsize=10.3)
ax.xaxis.set_major_formatter(FuncFormatter(lambda x,p: f'{x:+.0f}' if x else '0'))
ax.text(0,-.13,'← Outside pair wins',transform=ax.transAxes,color=gray,fontsize=11)
ax.text(1,-.13,'Match wins →',ha='right',transform=ax.transAxes,color=gray,fontsize=11)
fig.legend(handles=[Line2D([],[],color=sea,marker='o',markersize=9,lw=0,label='Same block (2 to 2)'),
                   Line2D([],[],color=rust,marker='D',markersize=8,lw=0,label='Different blocks (2 to 3)')],
           ncol=2,frameon=False,loc='center',bbox_to_anchor=(.76,.783),fontsize=11.5)
bx.set_title('Trials won by the match',pad=19,fontsize=14)
bx.set(xticks=range(1,7),yticks=[0,6,12,18],xlim=(.8,6.6),ylim=(-.5,19))
bx.grid(axis='y',color=faint)
bx.set_xlabel('Records per measurement',labelpad=11)
for tag,color,marker in [('2to2',sea,'o'),('2to3',rust,'D')]:
    y = [int(z['match_panels']) for z in read('summary.csv') if z['direction']==tag]
    bx.plot(range(1,7),y,color=color,marker=marker,markersize=8,lw=2.6)
    for x in [3,6]:
        bx.annotate(str(y[x-1]),(x,y[x-1]),xytext=((9, -4) if x==6 else (-8,-19 if tag=='2to2' else 10)),
                    textcoords='offset points',color=color,weight='bold',fontsize=12)
fig.text(.636,.263,'10 of 18 trials changed winner',weight='bold',fontsize=15)
fig.text(.636,.165,'At three records, matching won 17 trials within\na block and seven across blocks. Its relative\nadvantage fell in all 18 trials.',fontsize=12,linespacing=1.5)
fig.text(.05,.042,'Left scale     (outside pair error − match error) ÷ single outside error × 100. Errors are mean squared errors. Source     BeechCOSTe52 v3.0.',color=gray,fontsize=10.4)
fig.savefig(ROOT/'forecast.png',dpi=165)
