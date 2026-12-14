"""Average over distinct Iberodes trays. No resampling or independence approximation."""
from collections import defaultdict
from fractions import Fraction
from itertools import permutations
import argparse
import numpy as np
from data import emit, table


def distances(x):
    # x holds integer successes per pair of seeds. Convert to percentage points.
    m,t = x.shape
    off = ~np.eye(t,dtype=bool)
    within = sum(int(((a[:,None]-a)**2)[off].sum()) for a in x)
    between = sum(int(((a[:,None]-b)**2)[off].sum()) for i,a in enumerate(x)
                  for j,b in enumerate(x) if i != j)
    e = Fraction(2500*within, m*t*(t-1))
    d = Fraction(2500*between, m*(m-1)*t*(t-1))
    return e,d


def direct(x, r):
    # Separate check using the covariance matrix across matched trays.
    # Each group mean has variance (1/r - 1/t) S_ii. Distinct groups
    # have covariance -S_ij/t under uniform disjoint tray assignments.
    m,t = x.shape
    z = x.mean(axis=1)
    s = np.cov(x)
    def risk(idx, coeff):
        co = np.array(coeff)
        mat = s[np.ix_(idx,idx)]
        return (co@z[list(idx)])**2 + (co**2)@mat.diagonal()/r - co@mat@co/t
    losses = []
    for i,j,k in permutations(range(m),3):
        losses.append([risk((i,i),(1,-1)),risk((i,j),(1,-1)),
                       risk((i,j,k),(1,-.5,-.5)),risk((i,i,k),(1,-.5,-.5))])
    return np.mean(losses,axis=0)


def run(write):
    panels = defaultdict(lambda:defaultdict(list))
    for row in table("iberodes/seeds.csv"):
        for soil in ("all",row["soil"]):
            key = int(row["year"]), soil
            panels[key][row["source"],int(row["tray"])].append(int(row["status"]))
    summary, scores = [], []
    for (year,soil), group in sorted(panels.items()):
        ids = sorted(set(i for i,j in group))
        trays = sorted(set(j for i,j in group))
        assert len(ids)==5 and len(trays)==(40 if soil=="all" else 20)
        assert all(len(group[i,j])==2 for i in ids for j in trays)
        x = np.array([[sum(group[i,j]) for j in trays] for i in ids])
        e,d = distances(x)
        delta = d-e
        cutoff = e/(3*delta) if delta>0 else None
        max_r = len(trays)//3
        gap = []
        for r in range(1,max_r+1):
            local, other = e/r, delta+e/r
            two = 3*other/4
            mixed = two - delta/2
            expected = list(map(float,[local,other,two,mixed]))
            assert np.allclose(direct(x*50.,r),expected,atol=1e-9,rtol=1e-12)
            gap.append(local-two)
            scores.append(dict(year=year,soil=soil,r=r,local=float(local),other=float(other),
                               two_others=float(two),mixed=float(mixed),outside_gain=float(local-two)))
        switch = gap[0]>0 and gap[-1]<0
        assert switch == (cutoff is not None and 1<cutoff<max_r)
        summary.append(dict(year=year,soil=soil,events=int(x.sum()),max_r=max_r,
                           E=float(e),D=float(d),D_minus_E=float(delta),
                           crossover=float(cutoff) if cutoff is not None else "",
                           first_local_win=next((k for k,v in enumerate(gap,1) if v<0),""),
                           switch=int(switch)))
    emit("precision",summary,write)
    emit("tray_scores",scores,write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    run(parser.parse_args().write)
