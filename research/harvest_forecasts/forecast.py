"""Compare fixed forecasts of equal-effort and observed seedling compositions."""
import argparse
from collections import defaultdict
import csv
import numpy as np
from panels import ROOT, all_folds

PAIRS=[('same','different'),('ratio','different'),('same','equal'),('different','equal'),
       ('ratio','equal'),('mass','equal'),('same_mass','same'),
       ('different_mass','different'),('old_mass','different'),('same','ratio')]


def unit(v):
    assert v.sum()>0 and v.min()>=0
    return v/v.sum()


def predict(d,w=.5):
    u=np.ones(len(d.sources))/len(d.sources)
    def history(v):
        return (1-w)*u+w*unit(v) if v.sum() else u
    s=history(d.same)
    h=history(d.other)
    return dict(equal=u, same=s, different=h, mass=unit(d.mass),
                ratio=unit(h*d.mass/d.previous), same_mass=unit(s*d.mass),
                different_mass=unit(h*d.mass), old_mass=unit(h*d.previous))


def contrast(y,p,q):
    r=np.log(p/q)
    return np.array([y@r,(y-q)@(y-q)-(y-p)@(y-p),(y-q)@r,(y-p)@r])


def coefficients(path,t):
    return np.array([unit(q*np.exp(t*r)) for y,q,r in path])


def optimum(path):
    # Concavity gives a unique interior maximum or a boundary optimum on [0,1].
    y,q,r=map(np.array,zip(*path))
    def at(t):
        v=coefficients(path,t)
        return ((y-v)*r).sum(axis=1).mean(), (y*np.log(v/q)).sum(axis=1).mean()
    if at(0)[0]<=0:
        return 0.,0.
    if at(1)[0]>=0:
        return 1.,at(1)[1]
    a,b=0.,1.
    for _ in range(48):
        mid=(a+b)/2
        if at(mid)[0]>0:
            a=mid
        else:
            b=mid
    return b,at(b)[1]


def metrics(values):
    return dict(zip(['log_gain','brier_gain','slope_zero','slope_one'],values))


def run():
    tables=defaultdict(list)
    scores=defaultdict(list)
    paths=defaultdict(list)
    for d in all_folds():
        label=dict(panel=d.panel,scenario=d.scenario,target=d.target)
        key=dict(setting=d.setting,batch=d.batch)
        if not d.rates.sum():
            tables['undefined'].append(dict(**label,**key))
            continue
        for weight in ([.5,.25,.9] if d.scenario=='main' else [.5]):
            predictions=predict(d,weight)
            if weight==.5 and d.scenario in ['main','refmass','halves_refmass','parent']:
                for i,source in enumerate(d.sources):
                    tables['predictions'].append(dict(**label,**key,source=source,
                        exposure=d.exposure[i],rate=d.rates[i],observed=unit(d.rates)[i],
                        same_rate=d.same[i],other_rate=d.other[i],current_mass=d.mass[i],
                        reference_mass=d.previous[i],**{k:v[i] for k,v in predictions.items()}))
            for mode in (['equal','observed'] if d.panel!='birch' and weight==.5 else ['equal']):
                n=d.exposure if mode=='observed' else np.ones_like(d.exposure)
                y=unit(n*d.rates)
                forecasts={k:unit(v*n) for k,v in predictions.items()}
                for model,ref in PAIRS:
                    rec=dict(**label,share=weight,effort=mode,model=model,base=ref)
                    p,q=forecasts[model],forecasts[ref]
                    v=contrast(y,p,q)
                    group=tuple(rec.items())
                    scores[group].append(v)
                    tables['folds'].append(dict(**rec,**key,**metrics(v)))
                    if (model,ref) in [('ratio','different'),('same_mass','same'),
                                        ('different_mass','different')]:
                        paths[group].append((y,q,np.log(p/q)))
                # Under an identical mass tilt, the difference between gains drops y.
                a=contrast(y,forecasts['same_mass'],forecasts['same'])[0]
                b=contrast(y,forecasts['different_mass'],forecasts['different'])[0]
                expected=np.log((forecasts['different']@d.mass)/(forecasts['same']@d.mass))
                assert abs((a-b)-expected)<1e-12
    for grp,obs in scores.items():
        arr=np.array(obs)
        means=arr.mean(axis=0)
        tables['summary'].append(dict(grp,folds=len(arr),positive=int((arr[:,0]>0).sum()),
                                      **metrics(means)))
        if grp in paths:
            t,g=optimum(paths[grp])
            assert g>=max(means[0],0)-1e-12
            tables['curves'].append(dict(grp,full=means[0],slope_zero=means[2],
                                         slope_one=means[3],best_t=t,best_gain=g))
    return tables


def save(tables,write=False):
    for name,rows in tables.items():
        file=ROOT/(name+'.csv')
        if write:
            with file.open('w',newline='') as stream:
                writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
                writer.writeheader()
                for row in rows:
                    writer.writerow({k:format(v,'.12g') if isinstance(v,(float,np.floating))
                                     else v for k,v in row.items()})
        with file.open() as stream:
            old=list(csv.DictReader(stream))
        assert len(rows)==len(old)>0
        for row,saved in zip(rows,old):
            assert row.keys()==saved.keys()
            for k,v in row.items():
                if isinstance(v,(float,np.floating)):
                    assert np.isfinite(v) and abs(float(saved[k])-v)<1e-9,(file,k,v,saved[k])
                else:
                    assert str(v)==saved[k],(file,k,v,saved[k])
        print(f'Verified {len(rows)} rows in {file.name}')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    save(run(),parser.parse_args().write)
