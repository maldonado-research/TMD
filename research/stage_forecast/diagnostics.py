"""Exploratory score decomposition and within-pedigree comparisons."""
import argparse
from collections import defaultdict

import numpy as np

from analysis import CORE, save
from datasets import check_inputs, pea, rows, Sweden
from model import Roster, fit, softmax
from transfer_test import load_table, forecast, unit


def california(tables):
    ids, ca = load_table("california")
    keys, eu = load_table("europe")
    assert ids == keys
    for target,(starts,_,output) in ca.items():
        y = unit(output)
        individual = [forecast([v], starts) for v in eu.values()]
        pooled = forecast(list(eu.values()), starts)
        gaps, gains = {}, {}
        for model in ("adult","product"):
            p = np.array([f[model] for f in individual])
            gap = np.log(p.mean(axis=0))-np.log(p).mean(axis=0)
            assert gap.min() > -1e-12
            gaps[model] = y @ gap
            gains[model] = np.log(p) @ y
        first = (gains["product"]-gains["adult"]).mean()
        gain = y @ np.log(pooled["product"]/pooled["adult"])
        bonus = gaps["product"]-gaps["adult"]
        assert abs(gain-first-bonus)<1e-12
        tables["pooling"].append(dict(treatment=target,mean_single=first,
            adult_gap=gaps["adult"],product_gap=gaps["product"],extra_gap=bonus,pooled=gain))


def sweden(tables):
    # Chain rule for the same fitted probabilities, without retraining.
    lookup = Sweden().region
    by_site = defaultdict(list)
    for row in rows("predictions.csv"):
        if row["panel"] == "sweden":
            by_site[row["site"]].append(row)
    for site, data in by_site.items():
        a = np.array([lookup[int(r["line"])] for r in data])
        y = unit(np.array([float(r["output"]) for r in data]))
        for model, ref in [("both","adult"),("both","start"),("early","start")]:
            p,q = [np.array([float(r[key]) for r in data]) for key in [model,ref]]
            total = y @ np.log(p/q)
            between = within = 0.
            for origin in sorted(set(a)):
                b = a == origin
                between += y[b].sum()*np.log(p[b].sum()/q[b].sum())
                within += y[b] @ np.log(unit(p[b])/unit(q[b]))
            assert abs(total-within-between)<1e-12
            tables["partition"].append(dict(site=site,model=model,base=ref,
                between=between,within=within,log_gain=total))


def paired(tables, agree=False):
    for omit in (False, True):
        sib = {s: pea(s,drop_repeats=omit) for s in ("CS","GC","KW")}
        for site, g1 in sib.items():
            g2 = pea(site,descendants=True)
            if agree and site == 'KW':
                # Score only the 42 groups retained by the KW maternal audit.
                kept = rows("pea/kw_g2_agree.csv")
                ids = [int(r["sire"]) for r in kept]
                assert len(ids) == 42 and set(ids) < set(g2.ids)
                g2 = Roster(site, ids, [int(r["starts"]) for r in kept],
                            [int(r["pods"]) for r in kept], {})
            if omit and site=='KW':
                rm={int(r["sire"]):r for r in rows("pea/kw_positions_g2.csv")}
                g2.starts -= [int(rm[i]["repeated_starts"]) for i in g2.ids]
                g2.counts -= [int(rm[i]["repeated_pods"]) for i in g2.ids]
                assert g2.starts.min()>0 and g2.counts.min()>=0
            train = [r for s,r in sib.items() if s!=site]
            ix = [g1.ids.index(i) for i in g2.ids]
            for name in ("early","adult","both"):
                cols = CORE[name]
                linear = g1.matrix(cols)[ix] @ fit(train,cols,0.1)
                for offset in ("actual","equal"):
                    for generation,t,ii in [("siblings",g1,ix),("descendants",g2,slice(None))]:
                        n,count=t.starts[ii],t.counts[ii]
                        a=n if offset=="actual" else np.ones(len(n))
                        y=unit(a*count/n)
                        pred=softmax(np.log(a)+linear)
                        slope=(y-unit(a)) @ linear
                        gain=y @ np.log(pred/unit(a))
                        assert gain<=slope+1e-12
                        tables["matched_agree" if agree else "matched"].append(dict(omit_kw_repeats=int(omit),site=site,families=len(n),
                            offset=offset,target=generation,model=name,log_vs_start=gain,slope_at_zero=slope))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    check_inputs()
    tables = defaultdict(list)
    california(tables)
    sweden(tables)
    paired(tables)
    paired(tables, agree=True)
    save(tables, parser.parse_args().write)
