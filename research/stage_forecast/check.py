"""Re-score the exported forecasts and test accounting and held-out data use."""
from collections import defaultdict
from math import fsum, isclose, log

import numpy as np
from datasets import rows, Sweden
from analysis import folds
from history import predict
from model import forecast, fit
from transfer_test import load_table


def same(x, y):
    assert isclose(float(x),float(y),rel_tol=0,abs_tol=1e-9), (x,y)


def key(r):
    return r["panel"],r["site"],r["region"]


def rescore():
    groups = defaultdict(list)
    for r in rows("predictions.csv"):
        groups[key(r)].append(r)
    losses = {(key(r),r["model"]): r for r in rows("losses.csv") if r["penalty"]=="0.1"}
    assert len(groups)==28
    for k, records in groups.items():
        assert len({r["line"] for r in records}) == len(records)
        n = sum(int(r["output"]) for r in records)
        y = [int(r["output"])/n for r in records]
        for name in ("start","adult","early","both"):
            p = [float(r[name]) for r in records]
            same(fsum(p),1)
            ref = losses[k,name]
            same(ref["output"],n)
            same(ref["log_loss"],-fsum(a*log(b) for a,b in zip(y,p)))
            # Expected one-hot Brier score using scalar arithmetic.
            same(ref["brier_loss"],fsum(a*(1-b)**2+(1-a)*b**2 for a,b in zip(y,p)))


def heldout():
    sw = Sweden()
    for _,test,train in folds("sweden",sw):
        scores = predict(test,train,.1)
        test.counts[:] = 0
        for name,p in predict(test,train,.1).items():
            assert np.array_equal(p,scores[name])
    for panel in ("pea","forward","descendant","region"):
        for _,test,train in folds(panel,sw):
            cols = ("early","adult")
            b = fit(train,cols,.1)
            p = forecast(test,cols,b)
            test.counts[:] = 0
            assert np.array_equal(p, forecast(test,cols,b))


def identities():
    within = {(r["site"],r["model"]):r["within"] for r in rows("partition.csv") if r["base"]=="start"}
    for r in rows("geography.csv"):
        if r["model"] in ("both","early") and r["fix_regions"]=="1":
            same(r["log_vs_start"],within[r["site"],r["model"]])
    _, ca = load_table("california")
    pooled = {r["treatment"]:float(r["pooled"]) for r in rows("pooling.csv")}
    assert pooled.keys() == ca.keys()
    for r in rows("transfer/by_treatment.csv"):
        if (r["source"],r["model"],r["base"])==("europe","product","adult"):
            same(r["log_gain"],pooled[r["treatment"]])
    omit = {k:(fsum(pooled.values())-g)/(len(pooled)-1) for k,g in pooled.items()}
    weighting = fsum(pooled[k]*v[2].sum() for k,v in ca.items())/sum(v[2].sum() for v in ca.values())
    print(f"Smallest mean after omission: {min(omit.values()):.8f} without {min(omit,key=omit.get)}")
    print(f"Output-weighted California gain: {weighting:.8f}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    rescore()
    heldout()
    identities()
    print("Verified exported scores, held-out predictions and score decompositions.")
