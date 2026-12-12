"""Exploratory checks on the 20 same-number matches. Refit all remaining folds."""
import itertools
import json
from bounds import parameters, table
from statistics import fmean


def score(pairs):
    gains = []
    for i, (x, y) in enumerate(pairs):
        others = pairs[:i]+pairs[i+1:]
        mx = fmean(u for u, v in others)
        my = fmean(v for u, v in others)
        slope = sum((u-mx)*(v-my) for u, v in others) / sum((u-mx)**2 for u, v in others)
        gains.append((y-my)**2 - (y-my-slope*(x-mx))**2)
    return round(fmean(gains), 12)


def variations(keys, values):
    return dict(minimum=min(values), maximum=max(values),
                number=len(values), positive=sum(v > 0 for v in values),
                reversals=[k for k, v in zip(keys, values) if v >= 0])


def analyse():
    ids, x, counts, observed, _ = parameters()
    f = table("field_counts.tsv")
    report = {}
    for name, y in [("Michigan", [a/b for a, b in zip(counts, observed)]),
                    ("Virginia", [int(f[i]["va_fruits"])/140 for i in ids])]:
        pairs = list(zip([float(v*10**8) for v in x], y))
        deletions = [score(pairs[:i]+pairs[i+1:]) for i in range(len(ids))]
        swaps = []
        for i, j in itertools.combinations(range(len(ids)), 2):
            altered = pairs[:]
            altered[i], altered[j] = (pairs[i][0], y[j]), (pairs[j][0], y[i])
            swaps.append(score(altered))
        assert min(map(abs, deletions+swaps)) > 1e-9
        report[name] = dict(original_gain=score(pairs), drop=variations(ids, deletions),
                            swap=variations(itertools.combinations(ids, 2), swaps))
    return report


if __name__ == "__main__":
    print(json.dumps(analyse(), indent=2))
