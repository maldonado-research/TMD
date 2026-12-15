"""Separate follow-up. See IOWA.md for the source, split and predictions."""
from collections import defaultdict
import csv
import hashlib
from itertools import product
from statistics import mean
import sys
from pathlib import Path

from predict import F, average, group, leaders, read, STRATEGIES, table

HASH = '6da5fd751e8649152f6744825b85038262e0f3168115f594d06354245a11d291'
DONORS = ('Ame','Cra','Lew')
TARGETS = ('Nas','Sut')


def cells(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError('Check the version of edwards.oats.txt')
    entries = defaultdict(lambda: defaultdict(list))
    with path.open(encoding='utf-8',newline='') as f:
        for r in csv.DictReader(f,delimiter='\t'):
            entries[int(r['year']),r['loc'],r['gen']][r['block']].append(r['yield'])
    valid = defaultdict(dict)
    for (y,site,i), reps in entries.items():
        if not all(len(reps[k])==1 for k in ['B1','B2','B3']):
            continue
        v = [reps[k][0] for k in ['B1','B2','B3']]
        if not any(x in ('NA','NaN','') or F(x)<0 for x in v):
            valid[y,site][i] = v
    return valid


def by_panel(src):
    for y,site in product(range(1998,2004),TARGETS):
        common = set(src[y,site])
        for d,t in product(DONORS,(y-1,y)):
            common.intersection_update(src[t,d])
        if len(common)>=5:
            yield y,site,sorted(common)


def predictions(src):
    rows = []
    for y,s,ids in by_panel(src):
        for lag in (0,1):
            blocks = [[tuple(F(src[y-lag,d][i][r]) for i in ids)
                       for r in range(3)] for d in DONORS]
            one = [average(b) for b in blocks]
            three = [average(x) for x in product(*blocks)]
            assert average(one)==average(three)
            p = dict(one=leaders(one),three=leaders(three),all=leaders([average(one)]))
            for j in range(len(ids)):
                rows.append(dict(year=y,site=s,lag=lag,entry=j+1,
                                 **{k:str(v[j]) for k,v in p.items()}))
    return rows


def deficits(src):
    rows = []
    for y,s,ids in by_panel(src):
        target = [mean(map(F,src[y,s][i][1:])) for i in ids]
        for j,t in enumerate(target):
            rows.append(dict(year=y,site=s,entry=j+1,deficit=str(max(target)-t)))
    return rows


def score():
    observed = group(read('iowa_deficits'),'year','site')
    panels = []
    for (y,s,lag), rows in sorted(group(read('iowa_forecasts'),'year','site','lag').items()):
        targets = observed[y,s]
        assert [r['entry'] for r in rows]==[r['entry'] for r in targets]
        d = [F(t['deficit']) for t in targets]
        assert min(d)==0
        p = {k:[F(r[k]) for r in rows] for k in STRATEGIES}
        p['random'] = [F(1,len(d))]*len(d)
        assert all(sum(q)==1 for q in p.values())
        losses = {'loss_'+k:sum(x*q for x,q in zip(d,v)) for k,v in p.items()}
        hits = {'hit_'+k:sum((q for x,q in zip(d,v) if not x),F(0)) for k,v in p.items()}
        z = dict(**losses,**hits,saving=losses['loss_one']-losses['loss_three'])
        panels.append(dict(year=y,site=s,lag=lag,n=len(d),**{k:float(v) for k,v in z.items()}))
    summary = []
    for lag in ('0','1'):
        for col in ['none','year','site']:
            for val in ([''] if col=='none' else sorted({p[col] for p in panels})):
                sample = [p for p in panels if p['lag']==lag and p.get(col)!=val]
                avg = {k:mean(p[k] for p in sample) for k in z}
                summary.append(dict(lag=lag,omit=col,value=val,panels=len(sample),
                                    wins=sum(p['saving']>0 for p in sample),
                                    ties=sum(p['saving']==0 for p in sample),**avg))
    return panels,summary


if __name__=='__main__':
    write = '--write' in sys.argv
    if len(sys.argv)>1 and sys.argv[1] in ('freeze','source'):
        src = cells(Path(sys.argv[2]))
        table('iowa_forecasts',predictions(src),write)
        if sys.argv[1]=='freeze':
            sys.exit(0)
        table('iowa_deficits',deficits(src),write)
    panels, summary = score()
    table('iowa_scores',panels,write)
    table('iowa_summary',summary,write)
