"""Reanalyse Cook et al. (2012), Table 2. Only the log scores need floats."""
import csv
import json
import math
from fractions import Fraction as F
from pathlib import Path
from typing import NamedTuple


class Year(NamedTuple):
    year: int
    t: int
    m: int
    at: int
    am: int

    def recode(self, k):
        assert 0 <= k <= self.am
        return self._replace(am=self.am - k)


def read():
    with Path(__file__).with_name("table2.csv").open() as src:
        rows = [Year(*map(int, row.values())) for row in csv.DictReader(src)]
    assert [r.year for r in rows] == list(range(2002, 2008))
    assert all(0 <= r.at < r.t and 0 <= r.am < r.m for r in rows)
    return rows


def pool(rows):
    return Year(0, *(sum(col) for col in list(zip(*rows))[1:]))


def retention(row):
    return F(row.t - row.at, row.t), F(row.m - row.am, row.m)


def fold(test, train):
    # Only release counts from the test year are used in these forecasts.
    rt, rm = retention(train)
    q = F(test.m, test.t + test.m)
    p = test.m * rm / (test.m * rm + test.t * rt)
    n = test.m + test.t - test.am - test.at
    y = F(test.m - test.am, n)
    return q, p, y, n


def gain(test, train):
    q, p, y, _ = fold(test, train)
    return (q - y)**2 - (p - y)**2


def score(rows, forward=False):
    out = []
    for i, r in enumerate(rows):
        if forward and i == 0:
            continue
        train = pool(rows[:i] if forward else rows[:i] + rows[i+1:])
        q, p, y, n = fold(r, train)
        rt, rm = retention(train)
        out.append(dict(year=r.year, present=n, train_rt=rt, train_rm=rm,
                        released_share=q, forecast=p, present_share=y,
                        reference_brier=y*(1-y) + (y-q)**2,
                        adjusted_brier=y*(1-y) + (y-p)**2,
                        gain=gain(r, train),
                        log_gain=y*math.log(p/q)+(1-y)*math.log((1-p)/(1-q))))
    keys = ["reference_brier", "adjusted_brier", "gain", "log_gain"]
    def mean(weights):
        return {key: sum(w*r[key] for w, r in zip(weights, out))/sum(weights)
                for key in keys}
    return dict(years=out, improved=sum(x["gain"] > 0 for x in out),
                equal_year=mean([1]*len(out)),
                per_present_moth=mean([x["present"] for x in out]))


def conditional(rows):
    """Exact label exchange within year, conditioning on both row and column totals."""
    mass, denominator, center = {0: 1}, 1, F(0)
    for _, t, m, at, am in rows:
        d = at + am
        center += F(m*d, t+m)
        new = {}
        for k in range(max(0, d-t), min(d, m)+1):
            ways = math.comb(m, k)*math.comb(t, d-k)
            for old, w in mass.items():
                new[old+k] = new.get(old+k, 0) + w*ways
        denominator *= math.comb(m+t, d)
        mass = new
    assert sum(mass.values()) == denominator
    assert sum(k*w for k, w in mass.items()) == center*denominator
    obs = pool(rows).am
    def prob(criterion):
        return F(sum(w for k, w in mass.items() if criterion(k)), denominator)
    return dict(absent_melanics=obs, expected=center,
                lower=prob(lambda k: k <= obs), upper=prob(lambda k: k >= obs),
                two_sided=prob(lambda k: abs(k-center) >= abs(obs-center)))


def minimum_at_total(rows, K):
    """Minimum sum of held-out gains after K melanic absence recodings.

    Conditional on K, the ith fold depends only on k_i and K-k_i. Store the
    minimum partial sum and a witness vector at every attainable partial count.
    """
    best = {0: (F(0), ())}
    for i, r in enumerate(rows):
        train = pool(rows[:i] + rows[i+1:])
        costs = {k: gain(r.recode(k), train.recode(K-k))
                 for k in range(max(0, K-train.am), min(K, r.am)+1)}
        new = {}
        for used, (cost, witness) in best.items():
            for k, val in costs.items():
                if used+k <= K:
                    candidate = cost+val, witness+(k,)
                    if used+k not in new or candidate < new[used+k]:
                        new[used+k] = candidate
        best = new
    value, vector = best[K]
    changed = [r.recode(k) for r, k in zip(rows, vector)]
    mean = value/len(rows)
    assert mean == score(changed)["equal_year"]["gain"]
    return dict(recoded=K, by_year=vector, minimum_gain=mean)


def analyse(rows):
    all_years = pool(rows)
    rt, rm = retention(all_years)
    assert rm < rt
    count = math.ceil(rt*all_years.m - (all_years.m - all_years.am))
    sensitivity = []
    for k in range(all_years.am+1):
        sensitivity.append(minimum_at_total(rows, k))
        if sensitivity[-1]["minimum_gain"] <= 0:
            break
    return dict(typical_retention=rt, melanic_retention=rm,
                relative_retention=rm/rt, parity_ratio=F(all_years.t, all_years.m),
                recode_to_remove_pooled_deficit=count,
                association=conditional(rows), held_out=score(rows),
                forward=score(rows, True), exploratory_recode=sensitivity,
                omit_year={r.year: score(rows[:i]+rows[i+1:])["equal_year"]["gain"]
                           for i, r in enumerate(rows)})


def rounded(x):
    if isinstance(x, (list, tuple)):
        return [rounded(y) for y in x]
    if isinstance(x, dict):
        return {k: rounded(v) for k, v in x.items()}
    return round(float(x), 13) if isinstance(x, (F, float)) else x


if __name__ == "__main__":
    print(json.dumps(rounded(analyse(read())), indent=2))
