"""Finite-record scores. One district has one vote irrespective of its row count."""
import argparse
import numpy as np
from data import inputs, panels, METHODS, emit


def fit(terms):
    if not terms:
        return 0.5
    c, b = np.mean(terms, axis=0)
    return np.clip(c/b,0,1) if b > 0 else 0.


def reduce_error(weight, c, b):
    return 2*weight*c-weight**2*b


def one_district(p, i, w):
    y, mass = p.current[i].T
    y = 100*y
    n, h, ell = len(y), 100*p.h[i], 100*p.last[i]
    v = np.var(y, ddof=1)
    mu = y.mean()
    c = (mu-h)**2 - v/n
    b = c+v
    base = ((h-y)**2).mean()
    q = np.minimum(100,h*mass/p.b[i])
    # Ordered pairs with the diagonal removed. Horizontal axis indexes targets.
    off = ~np.eye(n,dtype=bool)
    def mse(f):
        return ((f[:,None]-y)**2)[off].mean()
    pilot = base-mse(y)
    half = base-mse((h+y)/2)
    learned = base-mse(h+w*(y-h))
    own = base-((q-y)**2).mean()
    other = base-mse(q)
    twice_cov = 2*np.cov(y,q)[0,1]
    assert np.allclose([base,pilot,half,learned,own-other],
                       [b,c-v,reduce_error(.5,c,b),reduce_error(w,c,b),twice_cov],
                       atol=1e-9, rtol=1e-12)
    return dict(district=p.ids[i], n=n, pairs=n*(n-1), H=h, mean=mu, var=v, C=c, mse_H=base,
                last=base-((ell-y)**2).mean(), pilot=pilot, half=half, learned=learned,
                mass_own=own, mass_other=other, twice_cov=twice_cov)


def local_check(rows, k, w):
    # Compare with a pilot from a different district, and with the average
    # over all other pilots. Draw k pilots without replacement per district.
    n = len(rows)
    g = (n-1)/n
    def col(key):
        return np.array([r[key] for r in rows])
    z, h, s = col("mean"), col("H"), col("var")
    r = s/col("n")
    a = s/k-r                # within-district variance of a pilot average
    t = s-r                  # within-district variance of a target
    V = np.var(z,ddof=1)-r.mean()
    S = s.mean()
    other_z = (z.sum()-z)/(n-1)
    other_a = (a.sum()-a)/(n-1)**2
    pool_loss = ((z-other_z)**2+t+other_a).mean()
    different = ~np.eye(n,dtype=bool)
    local_loss = S*(1+1/k)
    swap_loss = ((z[:,None]-z)**2+t[:,None]+a)[different].mean()
    resid = z-h
    wrong_delta = ((resid[:,None]-.5*resid)**2+t[:,None]+.25*a)[different].mean()
    right_delta = (.25*resid**2+t+.25*a+r).mean()
    assert abs(swap_loss-local_loss-2*V) < 1e-9
    assert abs(wrong_delta-right_delta-(np.var(resid,ddof=1)-r.mean())) < 1e-9

    # Exploratory matched budget. One average per district, including the focal one.
    def loss(lam):
        u = 1/n+g*lam
        return ((1-u)**2*((z-other_z)**2+other_a)+t+u**2*a+2*u*r).mean()
    c, b = g*V, g*(V+S/k)
    opt = fit([(c,b)])
    for lam in [0, .5, 1, opt, w, -1/(n-1)]:
        assert abs(loss(0)-loss(lam)-reduce_error(lam,c,b)) < 1e-9
    assert abs(loss(-1/(n-1))-pool_loss) < 1e-9 and abs(loss(1)-local_loss) < 1e-9
    return dict(V=V,S=S,matched_vs_swap=swap_loss-local_loss,delta_vs_swap=wrong_delta-right_delta,
                others_mse=pool_loss, pooled_mse=loss(0), local_mse=local_loss,
                fitted_local_weight=w, fitted_vs_pooled=loss(0)-loss(w),
                best_local_weight=opt, best_vs_pooled=loss(0)-loss(opt)), (c,b)


def budget(rows, key, year, omissions, frontier):
    # a and d are losses from one local and one other-district record.
    n = len(rows)
    z = np.array([r["mean"] for r in rows])
    s = np.array([r["var"] for r in rows])
    t = s*(1-1/np.array([r["n"] for r in rows]))
    dist = (z[:,None]-z)**2 + t[:,None]+t
    np.fill_diagonal(dist,0.)
    a, d = 2*s.mean(), dist.sum()/(n*(n-1))
    for i,row in enumerate(rows):
        local = 2*(s.sum()-s[i])/(n-1)
        remote = (dist.sum()-2*dist[i].sum())/((n-1)*(n-2))
        omissions.append(dict(method=key,year=year,removed=row["district"],
                              one_local_gain=remote-local,two_outside_gain=local-.75*remote))
    for k in range(1,n):
        outside = d*(k+1)/(2*k)
        with_local = outside-(d-a)/k
        # Best in hindsight among weights on one local and k-1 equally weighted others.
        u = 1. if k==1 else np.clip(1/k+(1-1/k)*(d-a)/d,0,1)
        sq = 1. if k==1 else u*u+(1-u)**2/(k-1)
        best = .5*d*(1+sq)-u*(d-a)
        assert best <= with_local+1e-9
        frontier.append(dict(method=key,year=year,k=k,other_mse=outside,
                             one_local_mse=with_local,gain=(d-a)/k,
                             best_local_weight=u,best_mse=best))
    return a,d


def run(write):
    analysis, by_district, extra, control, omissions, frontier = [], [], [], [], [], []
    for key, rec in sorted(inputs().items()):
        if key.split("_")[0] not in METHODS:
            continue
        training, local_training = [], []
        for p in panels(key,rec,[]):
            p = p.pick(np.array([len(a)>=2 for a in p.current]))
            n = len(p.ids)
            if n < 10:
                continue
            w = fit(training)
            rows = [one_district(p,i,w) for i in range(n)]
            by_district.extend(dict(method=key,year=p.year,**r) for r in rows)
            averages = {k:np.mean([r[k] for r in rows]) for k in list(rows[0])[3:]}
            c,b = averages["C"], averages["mse_H"]
            training.append((c,b))
            opt = fit([(c,b)])
            analysis.append(dict(method=key,year=p.year,districts=n,records=sum(r["n"] for r in rows),
                                 pairs=sum(r["pairs"] for r in rows),weight=w,**averages,
                                 best_weight=opt,best_gain=reduce_error(opt,c,b)))
            if key not in METHODS:
                continue
            sq, term = local_check(rows,1,fit(local_training))
            local_training.append(term)
            a,d = budget(rows,key,p.year,omissions,frontier)
            assert np.allclose([a,d-a,d*n/(2*(n-1)),d*(n+1)/(2*n)-(d-a)/n],
                               [sq["local_mse"],sq["matched_vs_swap"],sq["others_mse"],sq["pooled_mse"]])
            control.append(dict(method=key,year=p.year,districts=n,**sq,random_other_mse=d,
                                two_outside_mse=.75*d,two_outside_gain=a-.75*d,
                                local_and_other_mse=.75*d-(d-a)/2,
                                others_vs_learned=b-averages["learned"]-sq["others_mse"]))
            # Hold eligibility fixed when increasing the record budget.
            sub = [r for r in rows if r["n"]>=3]
            if sub:
                ts = sum(r["n"]*(r["n"]-1)*(r["n"]-2) for r in sub)
                q, _ = local_check(sub,2,.5)
                s = q["S"]
                sub_c = np.mean([r["C"] for r in sub])
                extra.append(dict(method=key,year=p.year,districts=len(sub),triples=ts,
                                  one_vs_H=sub_c-s,two_vs_H=sub_c-s/2,
                                  half_one_vs_H=reduce_error(.5,sub_c,sub_c+s),
                                  half_two_vs_H=reduce_error(.5,sub_c,sub_c+s/2),
                                  two_local_vs_two_outside=1.5*q["V"]))
    emit("districts",by_district,write)
    emit("pairs",analysis,write)
    emit("triples",extra,write)
    emit("controls",control,write)
    emit("budget",frontier,write)
    emit("omit_district",omissions,write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    run(parser.parse_args().write)
