"""Exploratory bounds for mixtures of forecasts and selective measurement."""
from collections import defaultdict
from itertools import product
import argparse
import numpy as np
from panels import oak, monkeyflower, read, verify
from forecast import predict, save, unit


def line(y, rates):
    # Direction from uniform to raw rate shares, with a common weight over folds.
    r=rates*y.shape[1]-1.
    def slope(w):
        if w==1 and np.any((rates==0)&(y>0)):
            return -np.inf
        return (y*r/(1+w*r)).sum(axis=1).mean()
    def score(w):
        return (y*np.log1p(w*r)).sum(axis=1).mean()
    if slope(0)<=0:
        return 0.,0.
    if slope(1)>=0:
        return 1.,score(1)
    a,b=0.,1.
    for _ in range(55):
        w=(a+b)/2
        if slope(w)>0:
            a=w
        else:
            b=w
    w=(a+b)/2
    assert abs(slope(w))<1e-10
    return w,score(w)


def mixtures(tables,groups):
    for (panel,scenario,target),folds in groups.items():
        y=np.array([unit(d.rates) for d in folds])
        s,v=[np.array([unit(getattr(d,k)) for d in folds]) for k in ['same','other']]
        wt,attained=line(y,s)
        old,best=line(y,v)
        k=y.shape[1]
        def direction(p,q):
            return (y*(q/p-1)).sum(axis=1).mean()
        individual=(y*np.log((1+k*s)/2)).sum(axis=1)
        fixed=individual.mean()
        for i,d in enumerate(folds):
            a,g=line(y[i:i+1],v[i:i+1])
            qi=(1-a)/k+a*v[i]
            bound=max(0., y[i]@(1/(k*qi)-1), y[i]@(v[i]/qi-1))
            assert bound<1e-10
            tables['setting_limits'].append(dict(panel=panel,scenario=scenario,target=target,
                held=d.setting,same_fixed=individual[i],other_weight=a,other_best=g,
                other_tangent_gap=bound,margin=individual[i]-g))
        p=(1-wt)/k+wt*s
        derivatives=[direction(p,a) for a in [1/k,s,v]]
        upper=max(0.,*derivatives)
        q=(1-old)/k+old*v
        # All common mixtures lie below the tangent at this point.
        gap=max(0.,direction(q,1/k),direction(q,v))
        assert gap<1e-10
        tables['mixtures'].append(dict(panel=panel,scenario=scenario,target=target,
            same_fixed=fixed,other_weight=old,other_best=best,other_tangent_gap=gap,
            margin=fixed-best,same_weight=wt,same_best=attained,toward_other=derivatives[2],
            joint_upper_gap=upper))


def imputation_box(folds,scope,delta):
    # Relative deviation of each omitted group's mean from that cell's measured mean.
    f=folds[0]
    data=read('monkeyflower/families.csv')
    fractions=[]
    for year in [f.target,f.batch]:
        row=[]
        for source in f.sources:
            group=[r for r in data if r['population']==source and r['year']==year]
            missing=[r for r in group if not r['mean_mass_ug']]
            if scope=='failures':
                missing=[r for r in missing if int(r['germinated'])==0]
            row.append(len(missing)/len(group))
        fractions.append(np.array(row))
    a,b=fractions
    z=np.log(f.mass/f.previous)
    return (z+np.log1p(-a*delta)-np.log1p(b*delta),
            z+np.log1p(a*delta)-np.log1p(-b*delta))


def envelope(y,h,lo,hi):
    # Domain is a box of feasible log ratios, the same for every held-out group.
    def evaluate(z):
        v=h*np.exp(z)
        val=y@z-np.mean(np.log(v.sum(axis=1)))
        grad=y-(v/v.sum(axis=1,keepdims=True)).mean(axis=0)
        return val,grad
    corners=np.array(list(product(*zip(lo,hi))))
    low=(corners@y-np.log(np.exp(corners)@h.T).mean(axis=1)).min()
    z=(lo+hi)/2
    for _ in range(5000):
        val,grad=evaluate(z)
        gap=grad@(np.where(grad>=0,hi,lo)-z)
        if gap<1e-11:
            return low,val,gap,z
        z=np.clip(z+2*grad,lo,hi)
    raise ArithmeticError('Unable to bound maximum')


def selective(tables,folds):
    y=np.mean([unit(d.rates) for d in folds],axis=0)
    h=np.array([predict(d)['different'] for d in folds])
    for scope in ['all','failures']:
        def bounds(r):
            return envelope(y,h,*imputation_box(folds,scope,r))
        a,b=0.,1.
        assert bounds(a)[1]<0 and bounds(b)[1]>0
        for _ in range(25):
            mid=(a+b)/2
            low,val,gap,z=bounds(mid)
            if val>=0:
                b=mid
            elif val+gap<0:
                a=mid
            else:
                raise ArithmeticError('Increase accuracy before refining')
        for label,r in [('measured',0.),('five_percent',.05),('ten_percent',.10),
                        ('quarter',.25),('last_negative',a),('first_nonnegative',b)]:
            low,val,gap,z=bounds(r)
            tables['selection'].append(dict(scope=scope,step=label,deviation=r,
                minimum=low,attained_max=val,max_error=gap,
                **dict(zip(folds[0].sources,np.exp(z)))))


def run():
    verify()
    tables=defaultdict(list)
    groups=defaultdict(list)
    for fn in [oak,monkeyflower]:
        for d in fn():
            groups[d.panel,d.scenario,d.target].append(d)
    mixtures(tables,groups)
    selective(tables,groups['monkeyflower','main','2017'])
    return tables


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    save(run(),parser.parse_args().write)
