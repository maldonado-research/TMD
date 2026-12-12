"""Exploratory integer bounds and trial exclusions after reading the methods."""
import argparse
from collections import defaultdict
from dataclasses import replace
from fractions import Fraction
import numpy as np
from analysis import METRICS, save
from iberian import load, forecast, contributions
from model import country_mean, unit
from panels import check_inputs,read


def first_crossing(d,missing,coef):
    """For a fixed number of missing individuals take the best sorted prefix."""
    n=d.output.sum(axis=1).astype(int)
    assert np.all(d.output.sum(axis=1)==n) and np.all(n>0)
    current=(d.output*coef).sum(axis=1)
    def average(values):
        return country_mean(np.array(values),d.countries).mean()
    initial=average(current/n)
    sign=-np.sign(initial)
    assert sign!=0
    prefixes=[]
    breaks={Fraction(0)}
    for i,row in enumerate(coef):
        ordered=np.sort(np.repeat(sign*row,missing[i]*60))[::-1]
        m=np.arange(len(ordered)+1)
        values=(sign*current[i]+np.r_[0,ordered.cumsum()])/(n[i]+m)
        best=int(values.argmax())
        prefixes.append(sign*values[:best+1])
        breaks.update(Fraction(j,int(n[i])+j) for j in range(1,best+1))
    def bound(r):
        counts=[min(len(p)-1,int(k)*r.numerator//(r.denominator-r.numerator))
                for k,p in zip(n,prefixes)]
        return average([p[j] for p,j in zip(prefixes,counts)]),' '.join(map(str,counts))
    grid=sorted(breaks)
    lo,hi=0,len(grid)-1
    if sign*bound(grid[hi])[0]<0:
        last,counts=bound(grid[hi])
        return dict(fraction='none',decimal='',before=last,at=last,added=counts)
    while hi-lo>1:
        mid=(hi+lo)//2
        if sign*bound(grid[mid])[0]>=0:
            hi=mid
        else:
            lo=mid
    prev=bound(grid[lo])[0]
    now,counts=bound(grid[hi])
    assert sign*prev<0<=sign*now
    return dict(fraction=str(grid[hi]),decimal=float(grid[hi]),before=prev,at=now,added=counts)


def score(panel):
    f={c:forecast(panel,c) for c in sorted(set(panel.countries))}
    coef=np.array([contributions(f[c]['weight'],f[c]['start'],panel.groups)
                   for c in panel.countries])
    means=country_mean((unit(panel.output)[:,:,None]*coef).sum(axis=1),
                       panel.countries).mean(axis=0)
    return coef,means


def run():
    check_inputs()
    tables=defaultdict(list)
    blocks=read('iberia/blocks.csv')
    structural=[r for r in blocks if int(r['start_year'])>=2012 and int(r['block'])>6]
    assert len(structural)==576 and all(not (r['rosettes'] or r['adults']) for r in structural)
    for outcome in ['rosettes','adults']:
        d,missing=load(outcome)
        structural_n=np.array([0 if i in (1,2,7) else 2 for i in d.gardens])[:,None]
        eligible=missing-structural_n
        assert eligible.min()>=0 and eligible.sum()==(173 if outcome=='rosettes' else 965)
        for drop in [(),(1,),(7,),(9,),(1,7,9)]:
            take=[i for i,g in enumerate(d.gardens) if g not in drop]
            panel=replace(d,output=d.output[take],countries=d.countries[take],
                          gardens=[d.gardens[i] for i in take])
            if outcome=='rosettes':
                rates=replace(panel,output=panel.output/((8-missing[take])*60))
                rate_means=score(rates)[1]
                tables['trial_exclusions'].append(dict(outcome='rosettes_per_observed_pot_seed',
                    omitted=' '.join(map(str,drop)) or 'none',**dict(zip(METRICS[:3],rate_means))))
            coef,means=score(panel)
            tables['trial_exclusions'].append(dict(outcome=outcome,
                omitted=' '.join(map(str,drop)) or 'none',**dict(zip(METRICS[:3],means))))
            if drop:
                continue
            for j,component in enumerate(METRICS[:3]):
                record=first_crossing(d,eligible,coef[:,:,j])
                tables['integer_crossings'].append(dict(outcome=outcome,component=component,**record))
    return tables


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    save(run(),parser.parse_args().write)
