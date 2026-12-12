"""Recompute country-held-out forecasts and their regional decompositions."""
import argparse
from collections import defaultdict
import csv
from itertools import combinations
import numpy as np

from model import constrain, country_mean, gain, predictions, unit
from panels import ROOT, birch, check_inputs, forest

METRICS = ['within','between','total','brier','fixed_brier']


def summarize(tables,d,info,values,valid):
    labels = d.countries[valid]
    c = country_mean(values,labels)
    means = c.mean(axis=0)
    full = dict(info, countries=len(c), gardens=sum(valid), **dict(zip(METRICS,means)))
    for j,name in enumerate(METRICS[:3]):
        omitted = (c.sum(axis=0)[j]-c[:,j])/(len(c)-1)
        full.update({name+'_min':omitted.min(), name+'_max':omitted.max()})
    tables['summary'].append(full)
    for i,country in enumerate(sorted(set(labels))):
        tables['countries'].append(dict(info, country=country, **dict(zip(METRICS,c[i]))))


def analyze(tables,d,variant='main',penalty=.1):
    valid = d.output.sum(axis=1)>0
    obs = unit(d.output[valid])
    labels = d.countries[valid]
    sites = np.array(d.gardens)[valid]
    forecasts = {c:predictions(d,c,penalty) for c in sorted(set(labels))}
    details = dict(species=d.name,variant=variant,penalty=penalty)
    for f in forecasts.values():
        f['fixed'] = constrain(f['weight'],f['start'],d.groups)
        f['center_fixed'] = constrain(f['centered'],f['start'],d.groups)
    if variant in ('main','live') and penalty==.1:
        for i,(garden,country) in enumerate(zip(d.gardens,d.countries)):
            tables['coverage'].append(dict(details,garden=garden,country=country,
                total=d.output[i].sum(),positive=sum(d.output[i]>0),eligible=int(valid[i])))
        for garden,country,y in zip(sites,labels,obs):
            for j,source in enumerate(d.ids):
                row = {key: forecasts[country][key][j] if key in forecasts[country] else ''
                       for key in ['start','weight','fixed','center_fixed','geo','geo_weight',
                                   'raw','history','history_weight']}
                tables['predictions'].append(dict(details,garden=garden,country=country,
                    source=source,group=d.groups[j],observed=y[j],**row))
    pairs=[('weight','start'),('geo','start'),('geo_weight','geo'),('raw','start'),
           ('fixed','raw'),('fixed','start'),('center_fixed','start')]
    if d.name!='birch':
        pairs.extend([('history','start'),('history_weight','history'),('fixed','history')])
    for model,base in pairs:
        info = dict(details,model=model,base=base)
        metrics = []
        for garden,country,y in zip(sites,labels,obs):
            f = forecasts[country]
            g = gain(y,f[model],f[base],d.groups)
            metrics.append(g)
            tables['gardens'].append(dict(info,garden=garden,country=country,**dict(zip(METRICS,g))))
        summarize(tables,d,info,np.array(metrics),valid)
    if d.name!='birch' and variant=='main' and penalty==.1:
        # Complementary partitions are identical. Anchor the first lot on one side.
        for rest in combinations(d.ids[1:],2):
            first = (d.ids[0],*rest)
            side = np.array([i in first for i in d.ids])
            scores = [gain(y,forecasts[c]['weight'],forecasts[c]['start'],side)
                      for c,y in zip(labels,obs)]
            means = country_mean(np.array(scores),labels).mean(axis=0)
            tables['partitions'].append(dict(species=d.name,side=' '.join(first),
                geographic=int(np.array_equal(side,d.groups==d.groups[0])),**dict(zip(METRICS,means))))


def run():
    check_inputs()
    tables = defaultdict(list)
    for d in (birch(),forest('fir'),forest('beech')):
        for penalty in (.1,.01,1.):
            analyze(tables,d,penalty=penalty)
        if d.name=='birch':
            for pop in sorted(set(d.groups)):
                analyze(tables,d.subset(d.groups!=pop),'omit_'+pop)
        else:
            analyze(tables,forest(d.name,repo=True),'repo_mass')
            for label,field in [('live','alive_2022'),('june','germinated_june'),('oct','germinated_oct')]:
                analyze(tables,forest(d.name,field),label)
            if d.name=='beech':
                keep = np.array([i not in ('FS_CH1','FS_RO1','FS_IT1') for i in d.ids])
                analyze(tables,d.subset(keep),'chamber_subset')
    return tables


def save(tables,write):
    for key,records in tables.items():
        path = ROOT/(key+'.csv')
        if write:
            with path.open('w',newline='') as f:
                w = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
                w.writeheader()
                for row in records:
                    w.writerow({k:f'{v:.12g}' if isinstance(v,(float,np.floating)) else v
                                for k,v in row.items()})
        with path.open() as f:
            old = list(csv.DictReader(f))
        assert len(records)==len(old)
        for a,b in zip(records,old):
            assert a.keys()==b.keys()
            for k,v in a.items():
                if isinstance(v,(float,np.floating)):
                    assert abs(float(b[k])-v)<1e-9,(path,k,v,b[k])
                else:
                    assert b[k]==str(v),(path,k,v,b[k])
        print(f'Checked {len(records)} rows in {path.name}')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    save(run(),parser.parse_args().write)
