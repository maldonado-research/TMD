"""Offline checks of the report claims and the loss identities."""
import hashlib
from itertools import combinations, permutations
import numpy as np
from data import HERE, METHODS, table
from pairs import fit
from shares import fit as fit_share
from precision import distances, direct


def sources():
    for line in (HERE/"inputs.sha256").read_text().splitlines():
        sha,path = line.split()
        assert hashlib.sha256((HERE/path).read_bytes()).hexdigest()==sha
    fresh = table("poland/fresh.csv")
    assert len(fresh)==5405 and sum(bool(r["repaired"]) for r in fresh)==8
    assert len({r["district"] for r in fresh})==353
    assert len({(r["district"],r["year"]) for r in fresh})==2099
    assert len(table("wheat/germination.csv"))==250
    assert sum(int(r["n"]) for r in table("gardner/rates.csv"))==3758
    assert len(table("croatia/quality.csv"))==19
    assert sum(int(r["status"]) for r in table("iberodes/seeds.csv"))==733
    print("Input hashes and observation counts verified")


def exact_small_example():
    # Exhaustive enumeration with four unequal districts, one matched record
    # excluded from its target, and k distinct outside districts.
    data = [[0.,5.],[1.,9.,12.],[10.,11.],[3.,4.,5.,40.]]
    a = np.mean([np.mean([(p-q)**2 for p,q in permutations(g,2)]) for g in data])
    from itertools import product
    for k in [1,2,3]:
        outside, inside = [], []
        for i,g in enumerate(data):
            for ids in combinations(sorted(set(range(4))-{i}),k):
                draws = list(product(*[data[j] for j in ids]))
                outside.append(np.mean([(y-np.mean(draw))**2 for y in g for draw in draws]))
            for ids in combinations(sorted(set(range(4))-{i}),k-1):
                draws = list(product(*[data[j] for j in ids]))
                inside.append(np.mean([(y-np.mean((z,*draw)))**2
                                       for y,z in permutations(g,2) for draw in draws]))
        if k==1:
            d = np.mean(outside)
        assert np.isclose(np.mean(outside),d*(k+1)/(2*k))
        assert np.isclose(np.mean(outside)-np.mean(inside),(d-a)/k)
    # Six distinct trays exhaust every disjoint two-tray assignment.
    x = np.array([[0,0,1,1,0,1],[2,1,0,2,0,2],[1,0,1,2,2,2]])
    e,d = distances(x)
    assert np.isclose(direct(50*x,2)[0],float(e/2))
    observed = []
    for cols in permutations(range(6)):
        vals = (x[:,cols[0::2]]+x[:,cols[1::2]])*25
        for i,j,k in permutations(range(3)):
            observed.append((vals[i,0]-(vals[j,1]+vals[k,2])/2)**2)
    assert np.isclose(np.mean(observed),float(3*(d-e/2)/4))
    assert fit([])==fit_share([])==.5
    assert fit([(0,0)])==0 and fit([(-1,5)])==0
    print("Exact small examples verified")


def report():
    def main(name, key="method"):
        return [r for r in table(name+".csv") if r[key] in METHODS]
    def col(rows,k):
        return np.array([float(a[k]) for a in rows])
    def wins(rows,k):
        return int(sum(col(rows,k)>0))
    mix = main("shares","series")
    assert len(mix)==18 and wins(mix,"history")==wins(mix,"history_sq")==1
    assert sum(col(mix,"n"))==1037 and max(col(mix,"mass_vs_history"))<0
    assert max(col(mix,"mass_vs_history_sq"))<0
    ref = main("pairs")
    assert len(ref)==12 and sum(col(ref,"pairs"))==12696 and sum(col(ref,"records"))==2030
    assert [wins(ref,k) for k in ["pilot","half","learned","mass_other","mass_own"]]==[4,9,9,1,1]
    controls = table("controls.csv")
    assert [wins(controls,k) for k in ["matched_vs_swap","delta_vs_swap","two_outside_gain",
                                        "others_vs_learned","fitted_vs_pooled"]]==[11,12,12,12,5]
    assert sum(col(table("triples.csv"),"triples"))==214404
    assert len(table("omit_district.csv"))==513 and wins(table("omit_district.csv"),"two_outside_gain")==506
    per = table("loss_by_district.csv")
    assert len(per)==513 and sum(col(per,"two_other_mse") < col(per,"local_mse"))==237
    assert wins(table("loss.csv"),"two_mae_gain")==10
    assert wins(table("weighting.csv"),"weighted_two_outside_gain")==12
    assert np.allclose(col(controls,"two_outside_gain"),col(table("loss.csv"),"two_mse_gain"))
    assert sum(int(i["switch"]) for i in table("precision.csv") if i["soil"]!="all")==5
    for r in (1,2,3):
        h = [i for i in table("holdout.csv") if int(i["r"])==r and i["year"]!="2010"]
        assert len(h)==24
        means = [col(h,key).mean() for key in ["local","outside","rule","mixed","two_local"]]
        assert (means[2]<min(means[:2])) == (r>1)
        assert means[-1]<means[-2]<min(means[:3])
        assert all(i["year"] in {"2016","2017"} and i["soil"]=="1"
                   for i in h if float(i["outside"])>float(i["rule"]))
    print("Report totals, contrasts and limits verified")


if __name__=="__main__":
    sources()
    exact_small_example()
    report()
