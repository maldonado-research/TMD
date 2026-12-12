"""Check rank comparisons using sorted ranks and unrounded source shares."""
from decimal import Decimal as D
from collections import Counter
from rank import read, analyse


def midranks(x, w):
    ordered = Counter(x.values())
    ranks = {}
    below = 0
    for val in sorted(ordered):
        ranks[val] = (D(below) + D(ordered[val])/2)/len(x)
        below += ordered[val]
    assert sum(ranks[v] for v in x.values()).quantize(D(".00001")) == D(len(x))/2
    return sum(w[i]*ranks[v] for i,v in x.items())/sum(w[i] for i in x)


cols, garden = read(9)
sites, abundance = read(13)
_, seeds = read(15)
ids = [i for i in abundance if "NA" not in garden[i].values() and seeds[i]["lab"] != "NA"]
report = analyse()
assert len(ids) == report["complete"] == 184
for s in sites:
    weights = {i: D(abundance[i][s]) for i in ids}
    for t in cols+["lab"]:
        values = {i: D((seeds if t=="lab" else garden)[i][t]) for i in ids}
        actual = report["sites"][s]["traits"][t]["common"]
        assert abs(float(midranks(values, weights))-actual) < 1e-7
print("Verified 36 Swedish rank scores against printed shares.")
