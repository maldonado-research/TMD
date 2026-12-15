"""Exploratory full gap distributions. Use exact mass and all observed thresholds."""
from collections import defaultdict
from statistics import mean
import sys
from predict import F, read, group, table


def distributions(omit=None, value=None):
    # Equal mass on each site-year, then the frozen probabilities conditional on it.
    swiss = group(read('leaders'), 'trait', 'year')
    for trait, archive in [('yield','Swiss'), ('protein','protein')]:
        mass = defaultdict(lambda: [F(0), F(0)])
        for (a,y,s), rows in group(read('data/responses'),'archive','year','site').items():
            if (omit=='year' and y==value) or (omit=='site' and s==value):
                continue
            if a != archive or swiss[trait,y][0]['phase'] != 'planned':
                continue
            target = {r['variety']:mean(F(r[k]) for k in ['y2','y3'] if r[k]) for r in rows}
            for r in swiss[trait,y]:
                gap = max(target.values()) - target[r['variety']]
                for j,k in enumerate(['one','three']):
                    mass[gap][j] += F(r[k])
        yield trait, 'planned', mass
    if omit:
        return
    deficits = {(r['year'],r['site'],r['entry']):F(r['deficit']) for r in read('iowa_deficits')}
    for (lag,), rows in group(read('iowa_forecasts'),'lag').items():
        mass = defaultdict(lambda: [F(0), F(0)])
        for r in rows:
            gap = deficits[r['year'],r['site'],r['entry']]
            for j,k in enumerate(['one','three']):
                mass[gap][j] += F(r[k])
        yield 'Iowa oats', lag, mass


def curves(omit=None, value=None):
    for trait,tag,mass in distributions(omit, value):
        n = sum(a for a,b in mass.values())
        assert n == sum(b for a,b in mass.values()) and (n in (11,30) or omit and 0<n<30)
        a = b = prev = area = F(0)
        for gap,(x,y) in sorted(mass.items()):
            area += (gap-prev)*(b-a)
            a += x/n
            b += y/n
            prev = gap
            yield dict(trait=trait,group=tag,tolerance=float(gap),one=float(a),
                       three=float(b),difference=float(b-a),area_to_here=float(area))
        assert a == b == 1
        assert area == sum(g*(x-y)/n for g,(x,y) in mass.items())


def sensitivity():
    # Repeat the threshold comparison for each planned Swiss yield omission.
    for s in read('leader_summary'):
        if s['trait']!='yield' or s['phase']!='planned' or s['omit_by']=='none':
            continue
        rows = [r for r in curves(s['omit_by'],s['omit']) if r['trait']=='yield']
        diffs = [r['difference'] for r in rows]
        yield dict(omit_by=s['omit_by'],omit=s['omit'],minimum=min(diffs),
                   maximum=max(diffs),area=rows[-1]['area_to_here'])


if __name__ == '__main__':
    table('tolerance', list(curves()), '--write' in sys.argv)
    table('tolerance_omissions', list(sensitivity()), '--write' in sys.argv)
