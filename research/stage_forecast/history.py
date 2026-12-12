"""Compare a seed predictor to historical frequencies in nested site folds."""
import argparse
from collections import defaultdict
import numpy as np
from analysis import folds, save
from datasets import check_inputs, Sweden
from model import fit, forecast, scores, standardize

MODELS = {
    "history": ("history",),
    "history_adult": ("history","adult"),
    "history_seed": ("history","early"),
    "history_both": ("history","adult","early"),
}


def with_history(roster, refs):
    assert refs and all(r.ids==roster.ids and r.site!=roster.site for r in refs)
    smoothed = sum(r.counts for r in refs)+0.5
    roster.features["history"] = standardize(np.log(smoothed))
    return smoothed/smoothed.sum()


def predict(test, train, penalty):
    assert len({test.site, *(r.site for r in train)}) == 4
    result = dict(raw=with_history(test,train))
    for r in train:
        with_history(r,[s for s in train if s.site!=r.site])
    for name, cols in MODELS.items():
        result[name] = forecast(test, cols, fit(train, cols, penalty))
    return result


def run():
    check_inputs()
    sw = Sweden()
    tables = defaultdict(list)
    for penalty in (0.1,0.01,1.):
        for _,test,train in folds("sweden", sw):
            preds = predict(test,train,penalty)
            y = test.frequencies()
            baseline = scores(y,forecast(test))
            losses = {name:scores(y,p) for name,p in preds.items()}
            for name, loss in losses.items():
                a,b = baseline-loss
                c,d = losses["raw"]-loss
                tables["history"].append(dict(penalty=penalty,site=test.site,model=name,
                    log_vs_start=a,brier_vs_start=b,log_vs_raw=c,brier_vs_raw=d))
            for name,ref in [("history_both","history_adult"),("history_seed","history")]:
                a,b = losses[ref]-losses[name]
                tables["history_seed"].append(dict(penalty=penalty,site=test.site,model=name,
                    reference=ref,log_gain=a,brier_gain=b))
    return tables


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    save(run(),parser.parse_args().write)
