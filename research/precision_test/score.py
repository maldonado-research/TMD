"""Expected losses, with exact averaging over origin draws and fixed references."""
from collections import defaultdict
from itertools import permutations
from math import isclose
import statistics as st
import sys

from predict import blocks, read, table

LOSSES = ('single', 'match', 'pair', 'choice', 'half', 'learned')
STATS = ('single', 'match', 'P', 'pair', 'choice', 'half', 'learned')


def close(a, b):
    if not isclose(a, b, abs_tol=1e-7, rel_tol=1e-10):
        raise ArithmeticError((a, b))


def direction(x, y, r, w, choice, same):
    """x and y map origin -> (mean, sample variance, count). One direction."""
    assert set(x) == set(y) and len(x) >= 3 and 0 <= w <= 1
    assert not same or x == y
    ids = sorted(x)
    assert all(n >= (3*r if same else r) for m, v, n in y.values())
    assert all(n >= r for m, v, n in x.values())
    mx = [x[s][0] for s in ids]
    my = [y[s][0] for s in ids]
    vx = {s: v*(1/r-1/n) for s, (m, v, n) in x.items()}
    vy = {s: v*(1/r-1/n) for s, (m, v, n) in y.items()}
    detail = {}
    for i in ids:
        others = [j for j in ids if j != i]
        # Conditional on target i, use the variance among the remaining origin means.
        mu = st.mean(x[j][0] for j in others)
        var = st.variance(x[j][0] for j in others)
        noise = st.mean(vx[j] for j in others)
        outside = (mu-y[i][0])**2 + (1-1/len(others))*var + noise + vy[i]
        local = 2*x[i][1]/r if same else (x[i][0]-y[i][0])**2 + vx[i] + vy[i]
        pair = outside - (var+noise)/2
        p = (mu-x[i][0])**2 + (1-1/len(others))*var + noise + vx[i]
        mixed = w*local+(1-w)*outside-w*(1-w)*p
        detail[i] = dict(single=outside, match=local, P=p, pair=pair,
                         choice=local if choice == 'match' else pair,
                         half=(local+outside)/2-p/4, learned=mixed)
        if x[i][2] >= 2*r:
            detail[i]['two_match'] = local - x[i][1]/(2*r)
    stats = average(detail.values())
    c = 2*st.covariance(mx, my)
    if same:
        c -= 2*st.mean(v/n for m, v, n in x.values())
    p = 2*(st.variance(mx)+st.mean(vx.values()))
    close(stats['P'], p)
    close(stats['single']-stats['match'], c)
    close(stats['single']-stats['pair'], p/4)
    close(stats['learned'], stats['single']-w*c-w*(1-w)*p)
    return detail


def average(rows):
    rows = list(rows)
    return {key: st.mean(d[key] for d in rows) for key in rows[0]}


def evaluate():
    trees = blocks('beech_test')
    crops = blocks('crop_test')
    panels, origins, limits = [], [], []
    for pred in read('predictions.csv'):
        kind, site, yr, r = pred['crop'], pred['site'], int(pred['year']), int(pred['r'])
        w, choice = float(pred['weight']), pred['choose']
        assert choice in ('match', 'pair')
        tree = kind == 'beech'
        data = trees if tree else crops
        runs = ([(2, 2), (2, 3), (3, 3), (3, 2)] if tree else list(permutations([1, 2, 3], 2)))
        parts = defaultdict(list)
        for a, b in runs:
            x = data[kind, site, yr, a]
            y = data[kind, site, yr, b]
            tag = f'{a}to{b}' if tree else 'all6'
            parts[tag].append(direction(x, y, r, w, choice, a == b))
            if tree and a != b and r == 1:
                c = 2*st.covariance([x[i][0] for i in sorted(x)], [y[i][0] for i in sorted(y)])
                intercept = 2*(st.variance(m for m, v, n in x.values()) -
                               st.mean(v/n for m, v, n in x.values()))
                slope = 2*st.mean(v for m, v, n in x.values())
                margin = 4*c-intercept
                limit = min(min(n for m,v,n in x.values()), min(n for m,v,n in y.values()))
                limits.append(dict(site=site, direction=tag, C=c, A=intercept, B=slope,
                                   denominator=margin, threshold=slope/margin if margin > 0 else '',
                                   max_r=limit, first_win=next((z for z in range(1, limit+1)
                                                             if margin*z > slope), '')))
        for tag, pieces in parts.items():
            details = {i: average(part[i] for part in pieces) for i in pieces[0]}
            scores = average(details.values())
            assert scores['single'] > 0
            c = scores['single']-scores['match']
            p = scores['P']
            close(scores['learned'], scores['single']-w*c-w*(1-w)*p)
            better = sum(d['match'] < d['pair'] for d in details.values())
            key = dict(crop=kind, site=site, year=yr, r=r, direction=tag)
            panels.append(dict(**key, n=len(details), choose=choice, weight=w,
                               match_wins=better, C=c, **scores))
            # Per-origin values for primary and secondary comparisons, in squared units.
            for i, d in details.items():
                origins.append(dict(**key, origin=i, **d))
    return panels, origins, limits


def summary(panels):
    groups = defaultdict(list)
    for p in panels:
        groups[p['crop'], p['direction'], p['r']].append(p)
    results = []
    for (kind, tag, r), rows in sorted(groups.items()):
        keys = LOSSES + (('two_match',) if kind == 'beech' else ())
        z = [{k: d[k]/d['single'] for k in keys} for d in rows]
        m = average(z)
        binary = lambda d: min(d['match'], d['pair'])-d['choice']
        omissions = [average(z[:j]+z[j+1:]) for j in range(len(rows))]
        counts = dict(panels=len(rows), origins=sum(d['n'] for d in rows),
                      match_origins=sum(d['match_wins'] for d in rows),
                      match_panels=sum(d['match'] < d['pair'] for d in rows),
                      pick_match=sum(d['choose'] == 'match' for d in rows),
                      correct=sum(d['choice'] == min(d['match'],d['pair']) for d in rows),
                      ties=sum(d['match'] == d['pair'] for d in rows),
                      blend_wins=sum(d['learned'] < d['half'] for d in rows))
        results.append(dict(crop=kind, direction=tag, r=r, **counts, **m,
                            gain_choice=binary(m), regret=-st.mean(map(binary, z)),
                            gain_blend=m['half']-m['learned'],
                            choice_omit_min=min(map(binary, omissions)),
                            choice_omit_max=max(map(binary, omissions)),
                            blend_omit_min=min(d['half']-d['learned'] for d in omissions),
                            blend_omit_max=max(d['half']-d['learned'] for d in omissions)))
    return results


if __name__ == '__main__':
    scores, details, thresholds = evaluate()
    for name, rows in [('scores', scores), ('origins', details), ('thresholds', thresholds),
                       ('summary', summary(scores))]:
        table(name+'.csv', rows, '--write' in sys.argv)
