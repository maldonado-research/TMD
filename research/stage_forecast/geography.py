"""Can a forecast retain the starting shares of regions and still improve?"""
import argparse
from collections import defaultdict

import numpy as np
from analysis import folds, save
from datasets import Sweden, check_inputs
from model import fit, forecast, scores


def fix_regions(p, start, labels):
    # Changes only regional totals. Uses no spring observations from the test site.
    adjusted = p.copy()
    for group in sorted(set(labels)):
        keep = labels == group
        adjusted[keep] *= start[keep].sum()/p[keep].sum()
        assert abs(adjusted[keep].sum()-start[keep].sum()) < 1e-12
    return adjusted


def run():
    check_inputs()
    tables = defaultdict(list)
    sw = Sweden()
    for _,test,train in folds("sweden",sw):
        labels = np.array([sw.region[i] for i in test.ids])
        start = forecast(test)
        models = dict(start=start)
        counts = sum(r.counts for r in train)
        assert all(r.ids == test.ids for r in train)
        models["other_samples"] = (counts+.5)/(counts.sum()+.5*len(counts))
        for name, cols in [("early",("early",)), ("both",("adult","early")),
                           ("geo",("adult","lat","lon")), ("geo_seed",("adult","lat","lon","early"))]:
            models[name] = forecast(test, cols, fit(train, cols, .1))
        for name, p in models.items():
            for fixed in (False,True):
                q = fix_regions(p,start,labels) if fixed else p
                y = test.frequencies()
                a,b = scores(y,start) - scores(y,q)
                tables["geography"].append(dict(site=test.site,model=name,
                    fix_regions=int(fixed),log_vs_start=a,brier_vs_start=b))
    return tables


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    save(run(),parser.parse_args().write)
