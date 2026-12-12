"""Exact sensitivity of Michigan cross-validation to incomplete harvests."""
import csv
import json
from fractions import Fraction as F
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "arabidopsis"
CLASSES = ["C>A", "C>G", "C>T", "T>A", "T>C", "T>G"]


def table(name):
    with (DATA / name).open() as f:
        return {int(r["line"]): r for r in csv.DictReader(f, delimiter="\t")}


def parameters():
    calls, field = table("line_counts.tsv"), table("field_counts.tsv")
    ids = sorted(i for i in field if i in calls and calls[i]["table_s1_starred"] == "1")
    x = [F(sum(int(calls[i][t]) for t in CLASSES), int(calls[i]["accessible_sites"])) for i in ids]
    counts = [int(field[i]["mi_fruits"]) for i in ids]
    observed = [int(field[i]["mi_observed"]) for i in ids]
    missing = {j: 140-n for j, n in enumerate(observed) if n < 140}
    assert len(ids) == 20 and sum(missing.values()) == 8 and len(missing) == 6
    return ids, x, counts, observed, missing


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def residual_weights(x, use_slope):
    # Each row multiplies the line outcomes to produce one held-out residual.
    n = len(x)
    rows = []
    for i, xi in enumerate(x):
        rest = x[:i] + x[i+1:]
        mean = sum(rest)/(n-1)
        ss = sum((v-mean)**2 for v in rest)
        factor = (xi-mean)/ss if use_slope else 0
        rows.append([F(1) if i == j else -F(1, n-1) - factor*(v-mean)
                     for j, v in enumerate(x)])
        assert sum(rows[-1]) == 0
        if use_slope:
            assert dot(x, rows[-1]) == 0
    return rows


def quadratic(x, counts, index):
    columns = []
    for slope in (False, True):
        mat = residual_weights(x, slope)
        residuals = [dot(row, counts)/140 for row in mat]
        columns.append([residuals] + [[row[j]/140 for row in mat] for j in index])

    def entry(i, j):
        return (dot(columns[0][i], columns[0][j])-dot(columns[1][i], columns[1][j]))/len(x)

    js = range(1, len(index)+1)
    return entry(0, 0), [2*entry(0, j) for j in js], [[entry(i, j) for j in js] for i in js]


def refit(x, y):
    # Direct OLS fits for checking each reported allocation.
    loss_diff = 0
    for i, (xi, yi) in enumerate(zip(x, y)):
        u, v = x[:i]+x[i+1:], y[:i]+y[i+1:]
        b = (len(u)*dot(u, v)-sum(u)*sum(v))/(len(u)*dot(u, u)-sum(u)**2)
        reference = sum(v)/len(u)
        fitted = reference + b*(xi-sum(u)/len(u))
        loss_diff += (reference-yi)**2 - (fitted-yi)**2
    return loss_diff/len(y)


def analyse():
    ids, x, counts, observed, missing = parameters()
    labels, m = [ids[j] for j in missing], list(missing.values())
    c, p, Q = quadratic(x, counts, missing)
    assert c < 0

    def gain(z):
        return c + dot(p, z) + sum(z[i]*dot(row, z) for i, row in enumerate(Q))

    def check(z):
        total = counts.copy()
        for j, a in zip(missing, z):
            total[j] += a
        assert gain(z) == refit(x, [F(t, 140) for t in total])
        return round(float(gain(z)), 13)

    def boundary(vector):
        linear = dot(p, vector)
        square = gain(vector) - c - linear
        limit = next(k for k in range(1, 1001) if c+k*linear+k*k*square >= 0)
        before, at = [[k*v for v in vector] for k in (limit-1, limit)]
        return dict(threshold=limit, gain_before=check(before), gain_at=check(at),
                    line_totals_added_at_threshold=at)

    # Box: a fixed sign per partial derivative proves the maximizing corner.
    box = boundary([v if pi > 0 else 0 for v, pi in zip(m, p)])
    cap = box["threshold"]
    for pi, row in zip(p, Q):
        low = pi + 2*cap*dot(m, [min(t, 0) for t in row])
        high = pi + 2*cap*dot(m, [max(t, 0) for t in row])
        assert (pi > 0 and low > 0) or (pi < 0 and high < 0)

    # Simplex: the largest initial derivative stays positive and largest.
    # Each difference is affine, so checking the vertices suffices.
    j = p.index(max(p))
    total = boundary([int(i == j) for i in range(len(m))])
    for v in [None] + list(range(len(m))):
        d = [a + (0 if v is None else 2*row[v]*total["threshold"]) for a, row in zip(p, Q)]
        assert d[j] > 0 and all(d[j] > a for i, a in enumerate(d) if i != j)
    return dict(lines=labels, missing_harvests=m,
                observed_case_gain=round(float(refit(x, [F(t, n) for t, n in zip(counts, observed)])), 13),
                zero_completion_gain=check([0]*len(m)),
                minimum_total_fruits=total, minimum_cap_per_plant=box)


if __name__ == "__main__":
    print(json.dumps(analyse(), indent=2))
