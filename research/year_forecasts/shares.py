"""Time-ordered relative forecasts and cross-setting comparisons."""
from collections import defaultdict
import argparse
import numpy as np
from data import inputs, emit, panels


def norm(v):
    assert np.all(v >= 0)
    return v/v.sum() if v.sum() else np.full(len(v), 1/len(v))


def fit(past):
    # Each year contributes a normalized target and a direction from uniform.
    if not past:
        return 0.5
    def slope(w):
        return sum(y @ (z/(1+w*z)) for y,z in past)
    lo, hi = 0., 0.999999
    if slope(lo) <= 0:
        return lo
    if slope(hi) >= 0:
        return hi
    for _ in range(55):
        mid = (lo+hi)/2
        if slope(mid) > 0:
            lo = mid
        else:
            hi = mid
    return lo


def gain(out, key, target, alt=None, base=None):
    if alt is None:
        out[key] = out[key+"_sq"] = ""
        return
    assert min(alt) > 0 and min(base) > 0
    assert np.isclose(alt.sum(),1) and np.isclose(base.sum(),1)
    out[key] = target @ np.log(alt/base)
    out[key+"_sq"] = ((base-target)**2-(alt-target)**2).sum()


def compare(p, w):
    rates, mass = p.rates()
    if not rates.sum():
        raise ValueError(f"Undefined target in {p.series}, {p.year}")
    u = np.full(len(rates),1/len(rates))
    y, v = norm(rates), norm(p.h)
    fixed = (u+v)/2
    learned = (1-w)*u + w*v
    adj = norm(fixed*mass/p.b) if p.b.all() else None
    out = dict(series=p.series, year=p.year, n=len(u), weight=w)
    gain(out, "history", y, fixed, u)
    gain(out, "last", y, (u+norm(p.last))/2, u)
    gain(out, "learned", y, learned, u)
    gain(out, "mass_vs_history", y, adj, fixed)
    details = []
    for i,d in enumerate(p.ids):
        assert len(p.years[i]) >= 2 and max(p.years[i]) < p.year
        details.append(dict(series=p.series, year=p.year, source=d,
                          earlier_years="|".join(map(str,p.years[i])), records=len(p.current[i]),
                          H=p.h[i], L=p.last[i], B=p.b[i] or "", M=mass[i] or "",
                          rate=rates[i], target=y[i], fixed=fixed[i], learned=learned[i],
                          adjusted="" if adj is None else adj[i]))
    return out, details, (y, len(y)*v-1)


def other_settings(data):
    for key in sorted(data):
        if key.startswith("Harperocallis_"):
            other = defaultdict(list)
            for s, vals in data.items():
                if s.startswith("Harperocallis_") and s != key:
                    for k,a in vals.items():
                        other[k].extend(a)
            yield "setting", key.split("_")[1], other, data[key]
    for label, levels in [("soil","12"),("parity","01")]:
        for a,b in [levels,levels[::-1]]:
            yield label, b, data[label+a], data[label+b]


def transfer(data):
    rows = []
    for split, held, ref, test in other_settings(data):
        for p in panels(split,ref,[]):
            target = np.array([np.mean([r for r,m in test[d,p.year]]) for d in p.ids])
            assert target.sum() > 0
            same, mass = p.rates()
            u = np.full(len(target), 1/len(target))
            s, h, y = (u+norm(same))/2, (u+norm(p.h))/2, norm(target)
            adj = norm(h*mass/p.b) if p.b.all() else None
            row = dict(split=split, held=held, year=p.year, n=len(y),
                       zero_history=int(not p.h.sum()), zero_current=int(not same.sum()))
            gain(row, "same_vs_history", y, s, h)
            gain(row, "same_vs_uniform", y, s, u)
            gain(row, "history_vs_uniform", y, h, u)
            gain(row, "mass_vs_history", y, adj, h)
            rows.append(row)
    return rows


def run(write):
    data = inputs()
    history, cover, predictions, omitted = [], [], [], []
    for key in sorted(data):
        if key.startswith(("soil","parity")):
            continue
        path, past = list(panels(key, data[key], cover)), []
        for p in path:
            w = fit(past)
            out, detail, train = compare(p,w)
            past.append(train)
            history.append(out)
            predictions.extend(detail)
        # Only fixed contrasts. A reduced roster is conditional on the original eligibility.
        if path:
            p = path[-1]
            for i,d in enumerate(p.ids):
                sub = p.pick(np.arange(len(p.ids)) != i)
                out = compare(sub,0.5)[0]
                omitted.append(dict(series=key, year=p.year, removed=d,
                                   history=out["history"], mass_vs_history=out["mass_vs_history"]))
    emit("coverage",cover,write)
    emit("shares",history,write)
    emit("predictions",predictions,write)
    emit("omissions",omitted,write)
    emit("transfer",transfer(data),write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    run(parser.parse_args().write)
