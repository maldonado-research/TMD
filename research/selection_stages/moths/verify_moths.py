"""Enumerate every small reassignment and independently evaluate binary losses."""
from fractions import Fraction as F
from itertools import combinations_with_replacement
from score_moths import read, analyse


def direct(rows):
    total = 0
    for i, r in enumerate(rows):
        others = rows[:i] + rows[i+1:]
        mr = 1 - F(sum(o.am for o in others), sum(o.m for o in others))
        tr = 1 - F(sum(o.at for o in others), sum(o.t for o in others))
        p = 1/(1 + tr*r.t/(mr*r.m))
        q = F(r.m, r.t+r.m)
        m, t = r.m-r.am, r.t-r.at
        total += (m*((1-q)**2 - (1-p)**2) + t*(q*q-p*p))/(m+t)
    return total/len(rows)


rows = read()
report = analyse(rows)
assert direct(rows) == report["held_out"]["equal_year"]["gain"] > 0
assert abs(float(report["association"]["two_sided"]) - 0.004677415763265) < 1e-14
assert report["recode_to_remove_pooled_deficit"] == 28
assert report["exploratory_recode"][-1]["recoded"] == 5
checked = 0
for record in report["exploratory_recode"]:
    k = record["recoded"]
    scores = []
    for change in combinations_with_replacement(range(len(rows)), k):
        if any(change.count(i)>r.am for i, r in enumerate(rows)):
            continue
        scores.append(direct([r.recode(change.count(i)) for i, r in enumerate(rows)]))
    assert min(scores) == record["minimum_gain"]
    assert (min(scores)>0) == (k < 5)
    checked += len(scores)
print(f"Verified {checked} allocations of zero through five recodings.")
