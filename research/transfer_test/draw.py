"""Optional figure for the distribution comparisons in tolerance.csv."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from predict import group, read, ROOT

ink, slate, green, rust = '#112D42', '#405B70', '#006D65', '#B1431E'
plt.rcParams.update({'font.family':'DejaVu Sans', 'text.color':ink, 'font.size':11,
                     'axes.labelcolor':slate,'xtick.color':slate,'ytick.color':slate})
data = group(read('tolerance'),'trait','group')
fig = plt.figure(figsize=(13,7.7), facecolor='white')
fig.text(.063,.935,'MUTATION BY NATURAL DOMINANCE     /     0.22.0      •      EXPLORATORY ANALYSIS',
         fontsize=10,weight='bold',color=green)
fig.text(.061,.866,'How close to first place is close enough?',fontsize=25,weight='bold')
fig.text(.063,.812,'Change in the chance of finishing within the allowed gap, in percentage points. '
         'Both forecasts use three records per variety.',fontsize=12,color=slate)
fig.text(.063,.754,'Above zero favors three sites',color=green,weight='bold')
fig.text(.311,.754,'Below zero favors one site',color=rust,weight='bold')
fig.text(.555,.754,'At a gap of zero, only exact winners count.',color=slate)

panels = [
    (('yield','planned'), 'Swiss wheat', 'Same season  ·  30 site-years','Allowed gap (dt/ha)', 40),
    (('Iowa oats','0'), 'Iowa oats', 'Same season  ·  11 site-years','Allowed gap (archive units)', 64),
    (('Iowa oats','1'), 'Iowa oats', 'Previous season  ·  11 site-years','Allowed gap (archive units)', 64)
]
for j,(key,label,detail,xlabel,limit) in enumerate(panels):
    left = .065 + j*.317
    ax = fig.add_axes([left,.29,.27,.335])
    rows = data[key]
    x = [float(r['tolerance']) for r in rows]+[limit]
    y = [100*float(r['difference']) for r in rows]+[0]
    for color,fn in [(green,max),(rust,min)]:
        ax.fill_between(x,0,[fn(0,v) for v in y],step='post',color=color,alpha=.24,lw=0)
    ax.step(x,y,where='post',lw=1.75,color=ink)
    ax.scatter([0],[y[0]],s=50,c=green if y[0]>0 else rust,zorder=3,clip_on=False)
    ax.set_xlim(0,limit)
    ax.set_ylim(-12.5,10.5)
    ax.set_xticks(range(0,limit+1,10 if j==0 else 15))
    ax.set_yticks([-10,-5,0,5,10])
    ax.yaxis.set_major_formatter(FuncFormatter(lambda n,p:f'{n:+g}' if n else '0'))
    ax.tick_params(length=0,pad=6,labelsize=10)
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis='y',color='#DAE2E6', lw=.8)
    ax.axhline(0,color=slate,lw=.9)
    ax.set_xlabel(xlabel,labelpad=9)
    fig.text(left,.682,label,fontsize=16,weight='bold')
    fig.text(left,.645,detail,fontsize=11,color=slate)
    area = float(rows[-1]['area_to_here'])
    unit = 'dt/ha' if j==0 else 'units'
    fig.text(left,.172,f'Exact hits   {y[0]:+.2f} points',fontsize=12,weight='bold',
             color=green if y[0]>0 else rust)
    fig.text(left,.132,f'Mean gap   {-area:+.2f} {unit}',fontsize=12,weight='bold',
             color=green if area>0 else rust)
fig.text(.063,.067,'The signed area between the curve and zero, divided by 100, equals the reduction in the mean gap. '
         'The Iowa archive omits the unit.',fontsize=10.5,color=slate)
fig.text(.063,.033,'Omitting 2017 reverses the Swiss mean result. Iowa uses the same target records in both panels. '
         'These comparisons describe the observed samples.',fontsize=10,color=slate)
fig.savefig(ROOT/'transfer.png',dpi=160,metadata={'Software':'Matplotlib'})
