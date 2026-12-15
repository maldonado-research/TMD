"""Score the frozen predictions against reserved plots and protein data."""
from collections import defaultdict
from math import isclose
from statistics import mean
from fractions import Fraction as F
import sys

from predict import read, table, group, selections, phase_map, center, norm2, STRATEGIES

KEYS = ('outside','half','three_quarters','full','Swiss','California')
RULES = ('random',)+STRATEGIES


def evaluate_a(targets):
    scores = []
    for key, rows in sorted(group(read('blends'),'archive','year','site').items()):
        archive,y,s = key
        panel = targets[key]
        actual = {d['variety']:(float(d['y2']),float(d['y3'])) for d in panel}
        n = len(actual)
        assert len(rows)==n*(n-1) and n>=5
        losses = defaultdict(list)
        for row in rows:
            a,b = actual[row['match']]
            for k in KEYS:
                estimate = float(row[k])
                losses[k].append(((a-estimate)**2+(b-estimate)**2)/2)
        mse = {k:mean(v) for k,v in losses.items()}
        if mse['outside']==0:
            raise ValueError(f'Report zero denominator: {key}')
        scaled = {'scaled_'+k:v/mse['outside'] for k,v in mse.items()}
        scores.append(dict(archive=archive,year=y,site=s,town=panel[0]['town'],
                           phase=rows[0]['phase'],n=n,**mse,**scaled))
    return scores


def benefit(d):
    return d['loss_one']-d['loss_three']


def evaluate_b(targets):
    scores, annual = [], []
    probabilities = group(read('leaders'),'trait','year')
    spread = {(d['trait'],d['year']):d for d in read('dispersion')}
    coverage = phase_map()
    for key, rows in sorted(group(read('data/donors'),'trait','year').items()):
        trait, y = key
        book = 'Swiss' if trait=='yield' else trait
        ids, draws = selections(rows)
        d = spread[key]
        prob = {'random':[F(1,len(ids))]*len(ids)}
        assert ids == [z['variety'] for z in probabilities[key]]
        for k in STRATEGIES:
            prob[k]=[F(row[k]) for row in probabilities[key]]
            assert sum(prob[k])==1
        tv = sum(abs(x-y) for x,y in zip(prob['three'],prob['one']))/2
        assert float(tv)==float(d['tv'])
        combinations = []
        for (a,t,s), panel in sorted(targets.items()):
            if (a,t)!=(book,y):
                continue
            records = {z['variety']:mean(F(z[col]) for col in ('y2','y3') if z[col])
                       for z in panel}
            assert sorted(records)==ids and int(s[1:])%2==0
            target = [records[i] for i in ids]
            top = max(target)
            span = top-min(target)
            losses = {'loss_'+k:sum(q*(top-v) for q,v in zip(p,target)) for k,p in prob.items()}
            hits = {'hit_'+k:sum((q for q,v in zip(p,target) if v==top),F(0))
                    for k,p in prob.items()}
            # Score each actual donor draw. Averaging the vectors first is a different forecast.
            raw, relative = {}, {}
            for k,batch in draws.items():
                errors = [tuple(x-y for x,y in zip(row,target)) for row in batch]
                raw['raw_'+k]=mean(norm2(x) for x in errors)
                relative['center_'+k]=mean(norm2(center(x)) for x in errors)
            for mode, values in [('raw',raw),('center',relative)]:
                for k in ('one','three'):
                    gap = values[mode+'_'+k]-values[mode+'_all']
                    assert float(gap)==float(d[mode+'_'+k])
            saving = benefit(losses)
            assert abs(saving)<=tv*span
            combinations.append(saving)
            numeric = dict(**losses,**hits,**raw,**relative,span=span,tv_bound=tv*span,saving=saving)
            scores.append(dict(trait=trait,year=y,site=s,phase=coverage[key],n=len(ids),
                               **{k:float(v) for k,v in numeric.items()}))
        avg = mean(combinations)
        annual.append(dict(trait=trait,year=y,phase=coverage[key],sites=len(combinations),
                           saving=float(avg),wins=sum(x>0 for x in combinations),
                           ties=sum(x==0 for x in combinations),
                           raw_agree=int(float(d['raw_saving'])*avg>0),
                           center_agree=int(float(d['center_saving'])*avg>0)))
    return scores, annual


def subsets(data, field, location):
    for (label,), all_rows in sorted(group(data,field).items()):
        for phase in (['external'] if all_rows[0]['phase']=='external' else ['planned','extra','combined']):
            rows = [d for d in all_rows if phase=='combined' or d['phase']==phase]
            yield label,phase,'none','',rows
            for column in [location,'year']:
                for value in sorted({d[column] for d in rows}):
                    rest = [d for d in rows if d[column]!=value]
                    if rest:
                        yield label,phase,column,value,rest


def summarize(a,b):
    out_a, out_b = [], []
    for label,phase,unit,omit,group_a in subsets(a,'archive','town'):
        m = {k:mean(z['scaled_'+k] for z in group_a) for k in KEYS}
        wins = {'wins_vs_'+k:sum(z['Swiss']<z[k] for z in group_a)
                for k in ('half','three_quarters','full','California')}
        out_a.append(dict(archive=label,phase=phase,omit_by=unit,omit=omit,
                          panels=len(group_a),entries=sum(v['n'] for v in group_a),
                          **m,**wins,gain_vs_75=m['three_quarters']-m['Swiss']))
    for label,phase,unit,omit,group_b in subsets(b,'trait','site'):
        m = {k:mean(z[k] for z in group_b) for k in group_b[0]
             if k.startswith(('loss_','hit_','raw_','center_','saving','tv_bound'))}
        out_b.append(dict(trait=label,phase=phase,omit_by=unit,omit=omit,
                          panels=len(group_b),wins=sum(z['saving']>0 for z in group_b),
                          ties=sum(z['saving']==0 for z in group_b),**m))
    return out_a,out_b


if __name__=='__main__':
    targets = group(read('data/responses'),'archive','year','site')
    a = evaluate_a(targets)
    b, yearly = evaluate_b(targets)
    u,v = summarize(a,b)
    for name,rows in [('plot_errors',a),('leader_errors',b),('annual',yearly),
                      ('plot_summary',u),('leader_summary',v)]:
        table(name,rows,'--write' in sys.argv)
