"""Do measured siblings help predict field shares among related mothers?"""
import argparse
from collections import defaultdict
import numpy as np

from panels import read, check_inputs
from analysis import METRICS, save
from model import fit, scale, centered, softmax, gain, unit


def inputs(retain):
    table = read('rockcress/'+('retained/' if retain else '')+'boechera_sites.csv')
    lookup = {(r['mother_id'],r['offspring_garden']):r for r in table}
    sites = sorted({r['offspring_garden'] for r in table})
    ids = sorted({r['mother_id'] for r in table})
    assert len(lookup)==len(table)==270 and len(sites)==3 and len(ids)==90
    def column(key):
        a = np.array([[lookup[i,s][key] for i in ids] for s in sites])
        assert (a==a[0]).all()
        return a[0]
    def amounts(key):
        return np.array([[float(lookup[i,s][key]) for i in ids] for s in sites])
    mother = column('genotype')
    env = np.array([a+'_'+b for a,b in zip(column('maternal_garden'),column('maternal_treatment'))])
    assert len(set(mother))==15 and len(set(env))==6 and len(set(zip(mother,env)))==90
    mass = column('sibling_mass_mean_raw').astype(float)
    assert column('n_siblings').astype(int).sum()==2044
    raw = centered(centered(mass,mother),env)
    for group in [mother,env]:
        assert all(abs(raw[group==g].mean())<1e-12 for g in set(group))
    features = dict(mass=scale(mass), residual=scale(raw),
        environment=scale(np.column_stack([env==e for e in sorted(set(env))]).astype(float)))
    counts = {k:amounts(k) for k in ['n_field','n_germinated_2016','n_alive_2017']}
    assert counts['n_field'].min()>0
    return sites,ids,mother,features,counts


def forecasts(x, starts, effort, counts, test):
    train = [i for i in range(3) if i!=test]
    y = unit(effort[train]*counts[train]/starts[train])
    offset = np.log(effort)
    def design(i,columns):
        refs = [j for j in train if j!=i]
        assert test not in refs and i not in refs and refs
        hist = scale(np.log((counts[refs].sum(axis=0)+.5)/(starts[refs].sum(axis=0)+1.)))
        return np.column_stack([hist if col=='history' else x[col] for col in columns])
    result = dict(start=unit(effort[test]))
    for name,cols in dict(mass=['mass'],environment=['environment'],
            env_mass=['environment','mass'],env_resid=['environment','residual'],
            history=['history'],history_mass=['history','mass']).items():
        b = fit(np.array([design(i,cols) for i in train]),y,.1,offset[train])
        result[name] = softmax(offset[test]+design(test,cols)@b)
    return result


def run():
    check_inputs()
    tables = defaultdict(list)
    for retained in (False,True):
        sites,ids,groups,x,counts = inputs(retained)
        n = counts['n_field']
        for year,col in [(2016,'n_germinated_2016'),(2017,'n_alive_2017')]:
            for exposure in ('observed','equal'):
                a = n if exposure=='observed' else np.ones_like(n)
                info = dict(year=year,retain_repeats=int(retained),exposure=exposure)
                obs = unit(a*counts[col]/n)
                values = defaultdict(list)
                for j,site in enumerate(sites):
                    f = forecasts(x,n,a,counts[col],j)
                    if not retained and exposure=='observed':
                        for i,source in enumerate(ids):
                            tables['sibling_predictions'].append(dict(year=year,site=site,mother=source,
                                label=groups[i],observed=obs[j,i],**{k:p[i] for k,p in f.items()}))
                    for model,base in [('mass','start'),('environment','start'),('env_mass','environment'),
                              ('env_resid','environment'),('history','start'),('history_mass','history')]:
                        scores = gain(obs[j],f[model],f[base],groups)
                        values[model,base].append(scores)
                        tables['sibling_sites'].append(dict(info,site=site,model=model,base=base,
                            **dict(zip(METRICS,scores))))
                for (model,base),v in values.items():
                    tables['sibling_summary'].append(dict(info,model=model,base=base,
                        **dict(zip(METRICS,np.mean(v,axis=0))),within_positive=sum(r[0]>0 for r in v)))
    return tables


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    save(run(),parser.parse_args().write)
