"""Identify what can be learned when earliest recorded seedlings are tied."""
import argparse
from collections import defaultdict
import numpy as np
from forecast import predict, unit, save
from panels import read,verify,rockcress


def run():
    verify()
    mothers={r['mother_id']:(r['maternal_garden']+'_'+r['maternal_treatment'],r['genotype'])
             for r in read('rockcress/batches.csv') if r['maternal_garden']!='GH'}
    groups=defaultdict(lambda:defaultdict(list))
    for r in read('rockcress/dates.csv'):
        batch,source=mothers[r['mother']]
        groups[r['site'],batch][r['block']].append((source,int(r['germinated']),r['day']))
    tables=defaultdict(list)
    totals=defaultdict(list)
    reductions=defaultdict(list)
    folds=[d for d in rockcress() if d.target=='2016' and d.scenario=='main']
    assert len(folds)==len(groups)==18
    for d in folds:
        v=predict(d)
        blocks=groups[d.setting,d.batch]
        lookup={name:i for i,name in enumerate(d.sources)}
        n=0
        exposures=np.zeros(len(d.sources))
        outcomes=np.zeros_like(exposures)
        accum=defaultdict(list)
        for block,records in sorted(blocks.items()):
            at_risk=np.array([lookup[s] for s,g,t in records])
            counts=np.bincount(at_risk,minlength=len(d.sources))
            exposures+=counts
            events=[(lookup[s],t) for s,g,t in records if g]
            key=dict(site=d.setting,batch=d.batch,block=block,starts=len(records))
            if not events:
                tables['empty'].append(key)
                continue
            n+=1
            outcomes+=np.bincount([i for i,t in events],minlength=len(d.sources))
            day=min((int(t) for i,t in events if t),default=None)
            dated=[i for i,t in events if t and int(t)==day]
            undated=[i for i,t in events if not t]
            possible=dated+undated
            assert possible
            y=np.array([i for i,t in events])
            # Only observed labels can be first. Compute log ratios on their support.
            def conditional(model):
                return unit(v[model]*counts)
            q=conditional('different')
            z=np.array([np.log(conditional(m)[at_risk]/q[at_risk]) for m in ('same','ratio')])
            odds=np.zeros((len(d.sources),2))
            odds[at_risk]=z.T
            scores=odds[possible]
            witness=int(scores.sum(axis=1).argmin())
            row=dict(**key,germinations=len(events),day=day if day is not None else '',
                     tied_known=len(dated),undated=len(undated),candidates=len(possible),
                     labels=len(set(possible)),joint_choice=d.sources[possible[witness]])
            for k,name in enumerate(['same','ratio']):
                s=scores[:,k]
                stats=np.array([s.min(),s.mean(),s.max(),odds[y,k].mean(),s[witness]])
                accum[name].append(stats)
                row.update({name+'_'+col:value for col,value in zip(
                    ['lower','uniform','upper','eventual','joint'],stats)})
            tables['blocks'].append(row)
        np.testing.assert_allclose(exposures,d.exposure)
        np.testing.assert_allclose(outcomes,d.rates*d.exposure)
        assert n>0
        for model,rows in accum.items():
            means=np.array(rows).mean(axis=0)
            tables['cells'].append(dict(site=d.setting,batch=d.batch,model=model,
                blocks=n,**dict(zip(['lower','uniform','upper','eventual','joint'],means))))
            totals[model].append(means)
            reductions[model].extend([(r[1]-r[0])/(len(folds)*n) for r in rows])
    for model,values in totals.items():
        results=np.mean(values,axis=0)
        delta=np.cumsum(sorted(reductions[model],reverse=True))
        assert abs(results[1]-delta[-1]-results[0])<1e-12
        tables['first_summary'].append(dict(model=model,base='different',
            **dict(zip(['lower','uniform','upper','eventual','joint'],results)),
            altered_blocks_to_zero=int(np.searchsorted(delta,results[1])+1)))
    return tables


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    save(run(),parser.parse_args().write)
