"""Iberian source populations. Fixed-forecast bounds for incomplete outcomes."""
import argparse
from collections import defaultdict
import numpy as np
from panels import check_inputs, read, Panel
from model import gain, unit, scale, fit, softmax, country_mean
from analysis import METRICS, save


def load(outcome):
    cases={r['code']:r for r in read('iberia/cases.csv')}
    experiments=read('iberia/experiments.csv')
    ids=sorted(cases)
    xy=np.array([[float(cases[i][k]) for k in ('latitude','longitude')] for i in ids])
    mass=np.array([float(cases[i]['seed_weight_micrograms']) for i in ids])
    groups=np.where(xy[:,0]<np.median(xy[:,0]),'south','north')
    assert len(ids)==48 and sum(groups=='north')==24 and mass.min()>0
    cells={(int(r['experiment']),r['code']):r for r in experiments}
    assert len(cells)==len(experiments)==432
    sites=sorted(set(k[0] for k in cells))
    records,missing,facility=[],[],[]
    for e in sites:
        sample=[cells[e,i] for i in ids]
        assert all(int(r['n_blocks'])==8 for r in sample)
        assert len({r['garden'] for r in sample})==1
        records.append([float(r[outcome+'_sum'] or 0) for r in sample])
        missing.append([8-int(r[outcome+'_n']) for r in sample])
        facility.append(sample[0]['garden'])
    p=Panel(outcome,ids,groups,mass,xy,sites,np.array(facility),np.array(records),1.)
    assert set(facility)=={'GRA','SNE'} and (p.output.sum(axis=1)>0).all()
    return p,np.array(missing)


def forecast(d,c):
    train=d.countries!=c
    y=unit(d.output[train])
    f=dict(start=np.ones(len(d.ids))/len(d.ids))
    f['other']=(y.mean(axis=0)+f['start'])/2
    for name,x in [('weight',d.weight[:,None]),('geo',d.geo),
                   ('geo_weight',np.column_stack([d.geo,d.weight]))]:
        x=scale(x)
        b=fit(x[None,:,:],y.mean(axis=0,keepdims=True),.1)
        f[name]=softmax(x@b)
    return f


def contributions(p,q,groups):
    total=np.log(p/q)
    region=np.zeros_like(total)
    for g in set(groups):
        j=groups==g
        region[j]=np.log(p[j].sum()/q[j].sum())
    return np.column_stack([total-region,region,total])


def changes(components,y,missing):
    """Return original, lowest and highest possible slopes as cap increases."""
    base=y@components
    eligible=components[missing>0]
    envelope=np.vstack([base,eligible])
    return np.stack([base,envelope.min(axis=0)-base,envelope.max(axis=0)-base])


def run():
    check_inputs()
    tables=defaultdict(list)
    for outcome in ['rosettes','adults']:
        d,missing=load(outcome)
        predictions={c:forecast(d,c) for c in sorted(set(d.countries))}
        for model,ref in [('weight','start'),('geo_weight','geo'),('other','start'),('weight','other')]:
            info=dict(outcome=outcome,model=model,base=ref)
            slopes=[]
            losses=[]
            for j,(e,c) in enumerate(zip(d.gardens,d.countries)):
                p,q=predictions[c][model],predictions[c][ref]
                y=unit(d.output[j])
                s=gain(y,p,q,d.groups)
                b=changes(contributions(p,q,d.groups),y,missing[j])
                assert np.max(abs(b[0]-s[:3]))<1e-11
                slopes.append(b)
                losses.append(s)
                tables['iberian_trials'].append(dict(info,experiment=e,facility=c,
                    blanks=missing[j].sum(),recorded=d.output[j].sum(),**dict(zip(METRICS,s))))
            mean=country_mean(np.array(losses),d.countries).mean(axis=0)
            tables['iberian_summary'].append(dict(info,**dict(zip(METRICS,mean))))
            base,lo,hi=country_mean(np.array(slopes),d.countries).mean(axis=0)
            for j,name in enumerate(METRICS[:3]):
                adverse=lo[j] if base[j]>0 else hi[j]
                tie=-base[j]/adverse if adverse else np.inf
                for r in [0.,.01,.05,.1,.25]:
                    tables['bounds'].append(dict(info,component=name,cap=r,
                        lower=base[j]+r*lo[j],upper=base[j]+r*hi[j],
                        tie_cap=tie if 0<=tie<1 else 'none'))
    return tables


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    save(run(),parser.parse_args().write)
