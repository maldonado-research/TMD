"""Compare the traits of two draws from the same roster under different weights."""
import csv
import hashlib
import json
from decimal import Decimal as D
from pathlib import Path

HASH = {
    1: "bfdaae2aec0574e5268525a2a3f7dc81bfa5cefb640f5bc1d7a3bd807a36bf42",
    9: "95644daab6008ed24ec12f74adc301cc8959033eebdb3409878f6e97ce8c5669",
    13: "053ff2cee53119de1f957b8443667d9dfaadaa27b43670783625a1170c8e722e",
    15: "c1bcd4e1eef4c7b64f380971e5f0db1518114c2df2d73d856ad8f452cf3ea42a",
}
N = {"NA": 171, "NB": 199, "SR": 208, "ST": 137}


def read(n):
    path = Path(__file__).with_name(f"fig{n}.csv")
    assert hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == HASH[n]
    with path.open(encoding="utf-8") as f:
        rows = csv.reader(f, delimiter=";" if n == 13 else ",")
        _, *cols = next(rows)
        table = {}
        for key, *values in rows:
            assert int(key) not in table and len(cols) == len(values)
            table[int(key)] = dict(zip(cols, values))
    return cols, table


def score(x, w, ids):
    # Count twice the wins. Independent uniform and abundance-weighted draws.
    wins = sum(w[i]*sum((x[i]>x[j])+(x[i]>=x[j]) for j in ids) for i in ids if w[i])
    return round(wins/(2*len(ids)*sum(w[i] for i in ids)), 9)


def within_region(x, w, ids, roster):
    # Condition the uniform comparison on the source region of the site draw.
    groups = {}
    for i in ids:
        groups.setdefault(roster[i]["region"], []).append(i)
    mass = sum(w[i] for i in ids)
    return round(sum(sum(w[i] for i in group)*score(x, w, group)
                     for group in groups.values() if any(w[i] for i in group))/mass, 8)


def bounds(x, w):
    # Pair each (i,j) with (j,i). For pairs with missing values allow
    # either order. These bounds may be wider than joint attainable limits.
    base = width = 0
    for i, a in w.items():
        for j, b in w.items():
            if i < j:
                if x[i] is None or x[j] is None:
                    width += abs(a-b)
                else:
                    base += (a-b)*((x[i]>x[j])-(x[i]<x[j]))
    return [round(.5+k/(2*len(w)*sum(w.values())), 9) for k in (base-width, base+width)]


def analyse():
    _, roster = read(1)
    traits, garden = read(9)
    sites, abundance = read(13)
    _, seeds = read(15)
    assert len(roster) == 200 and roster.keys() == garden.keys() == seeds.keys()
    assert len(abundance) == 198 and roster.keys()-abundance.keys() == {7517, 9332}
    assert set(sites) == N.keys()
    traits += ["lab"]
    x = {t: {i: None if val == "NA" else D(val)
             for i in abundance for val in [(seeds if t == "lab" else garden)[i][t]]}
         for t in traits}
    common = [i for i in abundance if all(x[t][i] is not None for t in traits)]
    field = {i: D(seeds[i]["field"]) for i in common if seeds[i]["field"] != "NA"}
    report = {"also_have_field_size": len(field), "complete": len(common), "excluded": sorted(set(abundance)-set(common)), "sites": {}}
    for s in sites:
        raw = {i: D(r[s])*N[s] for i, r in abundance.items()}
        w = {i: round(v) for i, v in raw.items()}
        assert sum(w.values()) == N[s] and all(abs(v-w[i]) < D(".000001") for i,v in raw.items())
        peak = max(w[i] for i in common)
        reduced = [i for i in common if w[i] < peak]
        values = {}
        for t in traits:
            v = x[t]
            available = [i for i in abundance if v[i] is not None]
            values[t] = dict(common=score(v,w,common), drop_leaders=score(v,w,reduced),
                             within_region=within_region(v,w,common,roster),
                             available=score(v,w,available), n_available=len(available),
                             full_bounds=bounds(v,w))
        fec = [score(x[t],w,field) for t in traits[:-1]]
        sizes = {k: score(v,w,field) for k, v in (("lab", x["lab"]), ("field", field))}
        paired = {k: dict(score=v, higher=sum(v>r for r in fec)) for k,v in sizes.items()}
        report["sites"][s] = dict(n=N[s], complete_n=sum(w[i] for i in common),
                                  paired_sizes=paired,
                                  leaders_removed=len(common)-len(reduced), peak=peak, traits=values)
    metrics = ["common", "drop_leaders", "available", "within_region"]
    totals = {key: 0 for key in metrics}
    totals.update(guaranteed_seed_higher=0, guaranteed_fecundity_higher=0)
    for s in sites:
        values = report["sites"][s]["traits"]
        seed = values["lab"]
        for t in traits[:-1]:
            a = values[t]
            for key in metrics:
                totals[key] += int(seed[key] > a[key])
            totals["guaranteed_seed_higher"] += int(seed["full_bounds"][0] > a["full_bounds"][1])
            totals["guaranteed_fecundity_higher"] += int(seed["full_bounds"][1] < a["full_bounds"][0])
    # Two completions at observed extremes settle whether the last comparison
    # can go either way. Recompute all 32 cells for each completion.
    for choose in (min, max):
        completed = {t: {i: v if v is not None else choose(a for a in col.values() if a is not None)
                         for i, v in col.items()} for t,col in x.items()}
        wins = 0
        for s in sites:
            w = {i: round(D(r[s])*N[s]) for i, r in abundance.items()}
            ranks = {t: score(completed[t], w, w) for t in traits}
            for t, rank in ranks.items():
                low, high = report["sites"][s]["traits"][t]["full_bounds"]
                assert low <= rank <= high
            wins += sum(ranks["lab"] > ranks[t] for t in traits[:-1])
            if s == "SR":
                report["SR_fill_"+choose.__name__] = {t:ranks[t] for t in ("lab", "NA._2011")}
        totals["fill_"+choose.__name__] = wins
    assert sorted([totals["fill_min"], totals["fill_max"]]) == [
        totals["guaranteed_seed_higher"], 32-totals["guaranteed_fecundity_higher"]]
    report["seed_higher_counts_and_bounds"] = totals
    return report


if __name__ == "__main__":
    print(json.dumps(analyse(), indent=2))
