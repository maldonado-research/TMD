"""Post-score analyses of aggregation, endpoint changes and smaller adjustments."""
import argparse
from collections import defaultdict

import numpy as np

from panels import check_inputs, read, forest
from model import predictions, unit, country_mean, gain, softmax
from analysis import save


def assess(d, pred, response, keep):
    metrics = []
    for c,count in zip(d.countries[keep],response[keep]):
        p,q = pred[c]
        metrics.append(gain(unit(count),p,q,d.groups)[:3])
    return np.array(metrics)


def endpoints(tables,name):
    early,late = forest(name),forest(name,'alive_2022')
    y,z = early.output,late.output
    assert early.ids==late.ids and early.gardens==late.gardens
    assert (z<=y).all()
    all_rows = y.sum(axis=1)>0
    common = z.sum(axis=1)>0
    def outside(panel):
        f = {c:predictions(panel,c,.1) for c in sorted(set(panel.countries))}
        return {c:(v['weight'],v['start']) for c,v in f.items()}
    p,q = outside(early),outside(late)
    for label,pred,response,keep in [('emergence',p,y,all_rows),('common_sites',p,y,common),
                      ('live_frozen',p,z,common),('live_refit',q,z,common)]:
        m = assess(early,pred,response,keep)
        averages = country_mean(m,early.countries[keep])
        for weight,values in [('countries',averages.mean(axis=0)), ('gardens',m.mean(axis=0)),
                              ('counts',np.average(m,axis=0,weights=response[keep].sum(axis=1)))]:
            tables['endpoints'].append(dict(species=name,stage=label,weight=weight,
                countries=len(averages),gardens=len(m),within=values[0],between=values[1],
                total=values[2]))
        if label=='emergence':
            for country,x in zip(sorted(set(early.countries[keep])),averages):
                for metric,j in [('within',0),('between',1)]:
                    a = x[j]
                    b = (averages[:,j].sum()-a)/(len(averages)-1)
                    t = -b/(a-b) if a*b<0 else ''
                    tables['thresholds'].append(dict(species=name,country=country,metric=metric,
                        country_gain=a,others_mean=b,zero_weight=t))


def curve(records, base, full, label):
    # Geometric interpolation of probabilities, normalized within each group.
    cases = []
    for keys,rows in records.items():
        y,p,q = [np.array([float(r[k]) for r in rows]) for k in ('observed',full,base)]
        g = np.array([r[label] for r in rows])
        for group in sorted(set(g)):
            b = g==group
            if y[b].sum()>0:
                cases.append((keys[0],y[b],np.log(unit(q[b])),np.log(p[b]/q[b])))
    countries = sorted({k[0] for k in records})
    def at(t):
        scores = defaultdict(float)
        slopes = defaultdict(float)
        for c,y,logq,direction in cases:
            f = softmax(logq+t*direction)
            scores[c] += y @ (np.log(f)-logq)
            slopes[c] += (y-y.sum()*f) @ direction
        def mean(values):
            return np.mean([values[c]/sum(k[0]==c for k in records) for c in countries])
        return mean(scores),mean(slopes)

    s0,s1 = at(0)[1],at(1)[1]
    if s0<=0:
        t=0.
    elif s1>=0:
        t=1.
    else:
        a,b=0.,1.
        for _ in range(50):
            mid=(a+b)/2
            if at(mid)[1]>0:
                a=mid
            else:
                b=mid
        t=(a+b)/2
    assert abs(at(0)[0])<1e-10 and at(1)[0]<=s0+1e-10
    return dict(slope_start=s0,slope_end=s1,full_within=at(1)[0],
                best_fraction=t,best_within=0. if t==0 else at(t)[0])


def adjustment(tables):
    panels = defaultdict(lambda:defaultdict(list))
    for r in read('predictions.csv'):
        panels[r['species'],r['variant']][r['country'],r['garden']].append(r)
    for r in read('sibling_predictions.csv'):
        panels['rockcress',r['year']][r['site'],r['site']].append(r)
    for (name,stage),group in panels.items():
        if name=='birch':
            continue
        rock = name=='rockcress'
        for base,full in [('history','history_mass' if rock else 'history_weight'),
                         ('start','mass' if rock else 'weight')]:
            result=curve(group,base,full,'label' if rock else 'group')
            tables['curves'].append(dict(species=name,stage=stage,base=base,model=full,**result))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    check_inputs()
    tables=defaultdict(list)
    for name in ('fir','beech'):
        endpoints(tables,name)
    adjustment(tables)
    save(tables,parser.parse_args().write)
