"""Calculate frozen forecasts. No responses or scores are accessed by this program."""
from collections import defaultdict
import csv
from fractions import Fraction as F
from io import StringIO
from itertools import combinations, product
from pathlib import Path
from statistics import mean, covariance, variance
import sys

ROOT = Path(__file__).resolve().parent
STRATEGIES = ('one', 'three', 'all')


def read(name):
    with (ROOT/(name+'.csv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def table(name, rows, write):
    out = StringIO()
    w = csv.DictWriter(out, list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    dest = ROOT/(name+'.csv')
    payload = out.getvalue().encode()
    if write:
        dest.write_bytes(payload)
    elif dest.read_bytes() != payload:
        raise ValueError('Unexpected contents of '+name+'.csv')
    print(name, len(rows))


def group(rows, *keys):
    panels = defaultdict(list)
    for row in rows:
        panels[tuple(row[k] for k in keys)].append(row)
    return panels


def phase_map():
    return {(d['trait'],d['year']): 'planned' if d['eligible']=='1' else 'extra'
            for d in read('data/coverage')}


def fit():
    rows = []
    ratios = defaultdict(list)
    for (country,y,s), records in sorted(group(read('data/reference'),'archive','year','site').items()):
        assert int(y)<=2010 and len(records)>=5
        if country=='Swiss':
            assert int(s[1:])%2
        columns = [[float(z['x'+b]) for z in records] for b in '123']
        c = mean(covariance(a,b) for a,b in combinations(columns,2))
        p = mean(variance(a) for a in columns)
        if p:
            ratios[country].append(c/p)
        rows.append(dict(archive=country,year=y,site=s,n=len(records),cov=c,var=p,h=c/p if p else ''))
    weights = {k:max(0,min(1,(1+mean(v))/2)) for k,v in ratios.items()}
    return rows, weights


def blends(weights):
    results = []
    phase = phase_map()
    excluded = {r['variety'] for r in read('data/excluded')}
    for (archive,y,s), panel in sorted(group(read('data/first'),'archive','year','site').items()):
        swiss = archive=='Swiss'
        if swiss:
            assert int(y)>=2016 and int(s[1:])%2==0
            assert not excluded.intersection(r['variety'] for r in panel)
        label = phase['yield',y] if swiss else 'external'
        for t in panel:
            a = float(t['x1'])
            for u in panel:
                if t['variety']==u['variety']:
                    continue
                b = float(u['x1'])
                results.append(dict(archive=archive,year=y,site=s,phase=label,
                                    match=t['variety'],other=u['variety'],outside=b,
                                    half=(a+b)/2, three_quarters=(3*a+b)/4, full=a,
                                    **{k:w*a+(1-w)*b for k,w in weights.items()}))
    return results


def center(x):
    m = mean(x)
    return tuple(v-m for v in x)


def average(vectors):
    return tuple(map(mean, zip(*vectors,strict=True)))


def norm2(x):
    return mean(v*v for v in x)


def selections(panel):
    """List every donor choice. One repetition number per chosen site for 'three'."""
    ids = sorted({x['variety'] for x in panel})
    sites = {}
    for (loc,), rows in sorted(group(panel,'site').items()):
        assert int(loc[1:])%2
        reps = []
        for (b,), entries in sorted(group(rows,'repetition').items()):
            data = {v['variety']:F(v['value']) for v in entries}
            assert sorted(data)==ids and len(data)==len(entries)
            reps.append(tuple(data[i] for i in ids))
        assert len(reps)==(3 if panel[0]['trait']=='yield' else 1)
        sites[loc]=reps
    one = [average(rows) for rows in sites.values()]
    three = [average(draw) for triple in combinations(sites.values(),3) for draw in product(*triple)]
    pooled = [average(one)]
    assert average(three)==pooled[0]
    return ids, {'one':one, 'three':three, 'all':pooled}


def leaders(vectors):
    hits = [F(0)]*len(vectors[0])
    for row in vectors:
        top = max(row)
        share = F(1, row.count(top)*len(vectors))
        for i, v in enumerate(row):
            if v==top:
                hits[i]+=share
    assert sum(hits)==1
    return hits


def year_forecasts():
    odds, spread = [], []
    phase = phase_map()
    excluded = {r['variety'] for r in read('data/excluded')}
    for (trait,y), panel in sorted(group(read('data/donors'),'trait','year').items()):
        ids, draws = selections(panel)
        assert len(ids)>=5 and int(y)>=2016 and not excluded.intersection(ids)
        probs = {k:leaders(v) for k,v in draws.items()}
        tv = sum(abs(a-b) for a,b in zip(probs['one'],probs['three']))/2
        info = dict(trait=trait,year=y,phase=phase[trait,y])
        pooled = draws['all'][0]
        for i, vid in enumerate(ids):
            odds.append(dict(**info,variety=vid,mean=float(pooled[i]),
                             **{k:str(probs[k][i]) for k in STRATEGIES}))
        def dispersion(strategy, centered):
            residuals = [tuple(x-m for x,m in zip(row,pooled)) for row in draws[strategy]]
            return mean(norm2(center(z) if centered else z) for z in residuals)
        raw = [dispersion(k,False) for k in ['one','three']]
        centered = [dispersion(k,True) for k in ['one','three']]
        spread.append(dict(**info,n=len(ids),sites=len(draws['one']),triples=len(draws['three']),
                           tv=float(tv),raw_one=float(raw[0]),raw_three=float(raw[1]),
                           raw_saving=float(raw[0]-raw[1]),center_one=float(centered[0]),
                           center_three=float(centered[1]),center_saving=float(centered[0]-centered[1])))
    return odds, spread


if __name__=='__main__':
    training, weights = fit()
    print(weights)
    odds, spread = year_forecasts()
    for name,rows in [('training',training),('weights',[weights]),('blends',blends(weights)),
                      ('leaders',odds),('dispersion',spread)]:
        table(name,rows,'--write' in sys.argv)
