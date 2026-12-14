"""Exploratory checks of mass exponents, calendar overlap and district weights."""
import argparse
from itertools import combinations
import numpy as np
from data import inputs, panels, emit, METHODS
from shares import norm


def power(y, p, multiplier):
    # Maximize the log gain for exponents t from zero to one.
    x = np.log(multiplier)
    def slope(t):
        return (y - norm(p*np.exp(t*x))) @ x
    l, r = 0., 1.
    if slope(l) <= 0:
        t = l
    elif slope(r) >= 0:
        t = r
    else:
        for _ in range(54):
            t = (l+r)/2
            if slope(t) > 0:
                l = t
            else:
                r = t
        t = (l+r)/2
    return slope(0.), t, t*(y@x)-np.log(p@np.exp(t*x)) if t else 0.


def assess(p, h, b, label, shared):
    r,m = p.rates()
    u = np.full(len(r),1/len(r))
    y = norm(r)
    fixed = (u+norm(h))/2
    mass = m/b
    hist = y @ np.log(fixed/u)
    correction = y @ np.log(norm(fixed*mass)/fixed)
    derivative, t, value = power(y,fixed,mass)
    return dict(series=p.series,year=p.year,scope=label,n=len(r),shared=shared,
                history=hist,mass_vs_history=correction,
                history_initial=(y-u)@(norm(h)/u),mass_initial=derivative,
                best_power=t,best_power_gain=value)


def common(p, records):
    # Coverage selection uses only harvest labels and the roster.
    choices = sorted(set(year for years in p.years for year in years))
    candidates = []
    for a,b in combinations(choices,2):
        avail = [a in years and b in years for years in p.years]
        candidates.append((sum(avail),b,a,avail))
    n,b,a,mask = max(candidates)
    if n < 2:
        return []
    sub = p.pick(np.array(mask))
    history, base = np.array([[np.mean(records[d,y],axis=0) for y in (a,b)]
                               for d in sub.ids]).mean(axis=1).T
    return [assess(sub,sub.h,sub.b,"roster",f"{a}|{b}"),
            assess(sub,history,base,"shared_years",f"{a}|{b}")]


def unequal(p):
    # For each district i, enumerate other-district first and second moments.
    # Weight target districts by their record count. Outside districts remain uniform.
    a = [100*r[:,0] for r in p.current if len(r)>=2]
    if len(a) < 10:
        return []
    mu = np.array([v.mean() for v in a])
    m2 = np.array([(v*v).mean() for v in a])
    local = np.array([2*v.var(ddof=1) for v in a])
    exp_two = []
    for i in range(len(a)):
        j,k = np.triu_indices(len(a),1)
        keep = (j!=i)&(k!=i)
        j,k = j[keep],k[keep]
        exp_two.append(np.mean(m2[i]-mu[i]*(mu[j]+mu[k])+
                              (m2[j]+m2[k]+2*mu[j]*mu[k])/4))
    gap = np.array(exp_two)-local
    w = np.array(list(map(len,a)))
    return [dict(method=p.series, year=p.year, districts=len(a),
                 two_outside_gain=-gap.mean(), weighted_two_outside_gain=-np.average(gap,weights=w),
                 districts_favoring_two=int(sum(gap<0)))]


def run(write):
    curves, weight = [], []
    for key,rec in sorted(inputs().items()):
        if key not in (*METHODS,"Croatia","Iberodes"):
            continue
        for p in panels(key,rec,[]):
            curves.append(assess(p,p.h,p.b,"full",""))
            if key in METHODS:
                curves.extend(common(p,rec))
                weight.extend(unequal(p))
    emit("sensitivity",curves,write)
    emit("weighting",weight,write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    run(parser.parse_args().write)
