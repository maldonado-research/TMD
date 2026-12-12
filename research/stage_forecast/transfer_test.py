"""Apply the specified fixed European indices to one California experiment."""
import argparse
from collections import defaultdict

import numpy as np

from analysis import save
from datasets import ROOT, rows, check_inputs
from model import scores


def load_table(filename):
    table = defaultdict(dict)
    for r in rows("transfer/"+filename+".csv"):
        block = table[r["environment"]]
        i = int(r["accession"])
        assert i not in block
        block[i] = (int(r["starts"]), int(r["survivors"]), float(r["output"]))
    ids = sorted(next(iter(table.values())))
    assert len(ids) == 245 and all(sorted(block)==ids for block in table.values())
    return ids, {key: np.array([block[i] for i in ids]).T for key,block in table.items()}


def unit(x):
    return x/x.sum()


def forecast(train, starts):
    estimates = []
    for n, s, y in train:
        m = y.sum()/s.sum()
        adult = (y+m)/(s+1)
        reach = (s+1)/(n+2)
        product = adult*reach
        assert np.allclose(product,(y+m)/(n+2),rtol=1e-12)
        estimates.append([unit(starts*index) for index in (adult,reach,product)])
    adult, reach, product = np.mean(estimates,axis=0)
    start = unit(starts)
    p = dict(start=start, adult=adult, reach=reach, product=product)
    p.update({"half_"+k:(v+start)/2 for k,v in p.items() if k!="start"})
    return p


def profile(cases):
    # Entire curve uses fixed end forecasts. Interior maximum is descriptive.
    def derivative(t):
        return np.mean([y @ ((q-p)/(p+t*(q-p))) for y,p,q in cases])
    if derivative(0) <= 0:
        t = 0.
    elif derivative(1) >= 0:
        t = 1.
    else:
        a,b = 0.,1.
        for _ in range(56):
            t = (a+b)/2
            if derivative(t)>0:
                a=t
            else:
                b=t
    return dict(slope_start=derivative(0),slope_end=derivative(1),optimum=t,
                best_gain=np.mean([y @ np.log1p(t*(q-p)/p) for y,p,q in cases]))


def run():
    check_inputs()
    ids, ca = load_table("california")
    tables = defaultdict(list)
    for source in ("europe","europe_flowering","europe_unique_only","europe_source_rows"):
        labels, eu = load_table(source)
        assert ids == labels and len(ca)==14 and len(eu)==4
        groups = {"all": list(eu.values())}
        if source == "europe":
            for loc in ("madrid","tuebingen"):
                groups[loc] = [v for k,v in eu.items() if k.startswith(loc+"_")]
            groups.update({k:[v] for k,v in eu.items()})
        for origin, train in groups.items():
            differences = defaultdict(list)
            cases = defaultdict(list)
            for target,(starts,_,output) in ca.items():
                f = forecast(train,starts)
                y = unit(output)
                loss = {k:scores(y,p) for k,p in f.items()}
                pairs = [(k,"start") for k in f if k!="start"]
                pairs += [("product","adult"),("half_product","half_adult")]
                for k,b in pairs:
                    g = loss[b]-loss[k]
                    differences[k,b].append(g)
                    if origin=="all":
                        tables["by_treatment"].append(dict(source=source,treatment=target,
                            model=k,base=b,log_gain=g[0],brier_gain=g[1]))
                    if k in ("product","adult","reach"):
                        cases[k,b].append((y,f[b],f[k]))
            for (k,b),diff in differences.items():
                d = np.array(diff)
                tables["transfer_scores"].append(dict(source=source,origin=origin,model=k,base=b,
                    log_gain=d[:,0].mean(),brier_gain=d[:,1].mean(),
                    positive_log=int((d[:,0]>0).sum()),min_log=d[:,0].min(),max_log=d[:,0].max()))
            for (k,b),v in cases.items():
                tables["profile"].append(dict(source=source,origin=origin,model=k,
                                              base=b,**profile(v)))
    return tables


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    save(run(),parser.parse_args().write,ROOT/"transfer")
