"""Forecast shares of recorded output in held-out environments."""
import argparse
import csv
from collections import defaultdict

import numpy as np
from datasets import ROOT, SAMPLES, Sweden, check_inputs, pea
from model import fit, forecast, scores

CORE = {"start": (), "adult": ("adult",), "early": ("early",), "both": ("adult", "early")}
EXTRAS = {
    "sweden": {"geo": ("adult","lat","lon"), "geo_seed": ("adult","lat","lon","early")},
    "pea": {"rate": ("rate",), "adult_mass": ("adult","mass"), "both_mass": ("adult","early","mass"),
            "mass": ("mass",), "adult_germ": ("adult","germ")}
}
PAIRS = [("both","adult"), ("adult","start"), ("early","start"), ("both","start"),
         ("both","early"), ("geo_seed","geo"), ("geo_seed","start"), ("rate","start"),
         ("both","rate"), ("adult_mass","adult"), ("both_mass","both"),
         ("mass","start"), ("adult_germ","adult")]


def folds(panel, sw):
    if panel in ("sweden","region"):
        for site in SAMPLES:
            for region in (sw.regions if panel=="region" else ["all"]):
                test = [i for i in sw.ids if region == "all" or sw.region[i] == region]
                train = [i for i in sw.ids if region == "all" or sw.region[i] != region]
                if region != "all":
                    assert set(train).isdisjoint(test)
                yield region, sw.roster(site,test), [sw.roster(s,train) for s in SAMPLES if s!=site]
    else:
        year = 2016 if panel=="forward" else 2017
        def get(s, y):
            return pea(s, y, descendants=panel=="descendant", drop_repeats=panel=="omit_positions")
        for site in ("CS","GC","KW"):
            yield "all", get(site,2017), [get(s,year) for s in ("CS","GC","KW") if s!=site]


def compare(panel, penalty, sw, tables):
    models = {**CORE, **EXTRAS.get(panel,{})}
    losses = defaultdict(list)
    for region, test, train in folds(panel, sw):
        assert all(t.site != test.site for t in train)
        info = dict(panel=panel, penalty=penalty, site=test.site, region=region)
        y = test.frequencies()
        forecasts = {}
        for model, cols in models.items():
            beta = fit(train, cols, penalty) if cols else []
            p = forecast(test, cols, beta)
            loss = scores(y,p)
            forecasts[model] = p
            losses[test.site,model].append((loss,test.counts.sum()))
            tables["losses"].append(dict(**info,model=model,lines=len(y),output=int(test.counts.sum()),
                log_loss=loss[0],brier_loss=loss[1],terms=" ".join(cols) or "offset",
                coefficients=" ".join(f"{b:.8f}" for b in beta) or "none"))
        if penalty == 0.1:
            for j, i in enumerate(test.ids):
                tables["predictions"].append(dict(**info,line=i,start_count=int(test.starts[j]),
                    output=int(test.counts[j]),**{k:forecasts[k][j] for k in CORE}))

    def weighted(site, m):
        loss, weights = zip(*losses[site,m])
        return np.average(loss, weights=weights, axis=0)

    sites = sorted({site for site, _ in losses})
    for model, base in PAIRS:
        if model not in models or base not in models:
            continue
        info = dict(panel=panel,penalty=penalty,model=model,reference=base)
        differences = []
        for site in sites:
            g = weighted(site,base)-weighted(site,model)
            differences.append(g)
            tables["gains"].append(dict(**info,site=site,log_gain=g[0],brier_gain=g[1]))
        g = np.array(differences)
        omit = (g.sum(axis=0)-g)/(len(sites)-1)
        tables["summary"].append(dict(**info,log_gain=g[:,0].mean(),brier_gain=g[:,1].mean(),
            positive_sites=int((g[:,0]>0).sum()),sites=len(sites),
            omit_min_log=omit[:,0].min(),omit_max_log=omit[:,0].max()))


def save(tables, write, directory=ROOT):
    for key, rows in tables.items():
        path = directory/(key+".csv")
        if write:
            with path.open("w", newline="") as out:
                writer = csv.DictWriter(out,fieldnames=rows[0],lineterminator="\n")
                writer.writeheader()
                for row in rows:
                    writer.writerow({k:f"{v:.12g}" if isinstance(v,float) else v for k,v in row.items()})
        with path.open() as f:
            ref = list(csv.DictReader(f))
        assert len(rows)==len(ref)
        for result, archived in zip(rows,ref):
            assert result.keys()==archived.keys()
            for col, expected in archived.items():
                actual = result[col]
                if col == "coefficients" and expected!="none":
                    assert np.allclose(list(map(float,actual.split())),list(map(float,expected.split())),
                                       rtol=0, atol=2e-8)
                elif isinstance(actual,float):
                    assert abs(actual-float(expected))<1e-9, (path,col,actual,expected)
                else:
                    assert str(actual)==expected, (path,col,actual,expected)
        print(f"Verified {len(rows)} rows in {path.name}")


def run():
    check_inputs()
    sw = Sweden()
    tables = defaultdict(list)
    for panel in ("sweden","region","pea","forward","descendant","omit_positions"):
        for penalty in ((0.1,0.01,1.0) if panel in ("sweden","pea") else (0.1,)):
            compare(panel,penalty,sw,tables)
    return tables


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    save(run(), parser.parse_args().write)
