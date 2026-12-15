"""Direct enumeration on uneven toy plots and consistency checks on published rows."""
from itertools import combinations, product
import statistics as st
from predict import read
from score import direction, close


def exact(x, y, same, r):
    def records(group, used=()):
        for idx in combinations([j for j in range(len(group)) if j not in used], r):
            yield idx, st.mean(group[j] for j in idx)

    def summaries(values):
        return {s: (st.mean(g),st.variance(g),len(g)) for s,g in values.items()}

    for w, pick in ((.7,'match'),(.1,'pair')):
        result = direction(summaries(x), summaries(y), r, w, pick, same)
        for i in x:
            j, k = [s for s in x if s != i]
            outside = [a for ids,a in records(x[j])]
            other = [a for ids,a in records(x[k])]
            vals = {name: [] for name in result[i]}
            for tid,t in records(y[i]):
                loc = list(records(x[i],tid if same else ()))
                vals['match'].append(st.mean((t-l)**2 for lid,l in loc))
                vals['two_match'].append(st.mean((t-(l+l2)/2)**2 for lid,l in loc
                    for _,l2 in records(x[i], lid+tid if same else lid)))
                vals['pair'].append(st.mean((t-(a+b)/2)**2 for a,b in product(outside,other)))
                # The two outside origins get equal probability despite unequal record counts.
                for group in (outside,other):
                    vals['single'].append(st.mean((t-a)**2 for a in group))
                    vals['P'].append(st.mean((l-a)**2 for _,l in loc for a in group))
                    vals['half'].append(st.mean((t-(l+a)/2)**2 for _,l in loc for a in group))
                    vals['learned'].append(st.mean((t-w*l-(1-w)*a)**2 for _,l in loc for a in group))
            vals['choice'] = vals[pick]
            for name,values in vals.items():
                close(st.mean(values),result[i][name])


def panels():
    trials = read('data/trials.csv')
    assert len(trials)==38 and sum(int(d['origins']) for d in trials)==534
    assert [sum(int(d['block'+i]) for d in trials) for i in '123']==[23022,20112,19456]
    assert len(read('predictions.csv'))==142
    assert len(read('origins.csv'))==13736
    scores = read('scores.csv')
    assert len(scores)==466
    bounds = {(d['site'],d['direction']):d for d in read('thresholds.csv')}
    for d in scores:
        f = lambda name: float(d[name])
        close(f('pair')-f('match'), f('C')-f('P')/4)
        if (d['site'],d['direction']) in bounds:
            z = bounds[d['site'],d['direction']]
            close(f('C'),float(z['C']))
            close(f('P'),float(z['A'])+float(z['B'])/f('r'))
            assert (f('match') < f('pair')) == (bool(z['first_win']) and f('r')>=int(z['first_win']))
    for d in read('weights.csv'):
        assert float(d['optimum'])<=min(float(d[k]) for k in ('half','fixed','common','match'))+1.e-10
    assert len(read('fourth.csv'))==20
    assert all(float(d['gap'])>0 for d in read('gaps.csv'))
    print('Direct enumeration, rosters, thresholds, gap and common-weight checks passed.')


if __name__=='__main__':
    a = {1:[5,6,1,6,2,4],2:[9,3,1,8,9,5,4],3:[9,2,3,4,4,6,8,2]}
    b = {1:[3,7,5,11,2,6,6],2:[6,5,2,9,9,8],3:[2,3,4,6,5,2]}
    for r in [1,2]:
        exact(a,a,True,r)
        exact(a,b,False,r)
    panels()
