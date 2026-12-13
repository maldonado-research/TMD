"""Checks of held-out sources, directions, saved tables and score certificates."""
from collections import defaultdict
from dataclasses import replace
import numpy as np
from panels import all_folds,read
from forecast import unit,predict


def check_folds():
    paired=defaultdict(list)
    for d in all_folds():
        p=predict(d)
        alt=predict(replace(d,rates=np.zeros_like(d.rates)))
        for k,v in p.items():
            assert v.min()>0 and abs(v.sum()-1)<1e-12
            np.testing.assert_array_equal(v,alt[k])
        if d.scenario=='main' and d.panel!='rockcress':
            paired[d.panel,d.setting].append((unit(d.rates),p))
    assert len(paired)==7
    for pairs in paired.values():
        (a,p),(b,q)=pairs
        np.testing.assert_array_equal(p['same'],q['different'])
        np.testing.assert_array_equal(q['same'],p['different'])
        x=np.log(p['same']/p['different'])
        forward=b@np.log(q['same']/q['different'])
        assert abs((a@x+forward)-(a-b)@x)<1e-12


def check_sources():
    oak=read('oak/seeds.csv')
    assert sum(int(x['germinated']) for x in oak)==1058
    assert sum(x['elapsed']=='0' and x['germinated']=='1' for x in oak)==230
    assert sum(not x['mass'] for x in oak)==11
    monkey=read('monkeyflower/families.csv')
    assert sum(int(x['seeds']) for x in monkey)==5295
    assert sum(int(x['germinated']) for x in monkey)==4313
    assert sum(int(x['germinated'])==0 for x in monkey)==156
    assert len({(x['year'],x['tray']) for x in monkey})==112
    for split,expected in [(lambda t:t%2,1),(lambda t:int(t>28),7)]:
        counts=defaultdict(int)
        for r in monkey:
            if r['mean_mass_ug']:
                counts[r['year'],r['population'],split(int(r['tray']))]+=1
        assert len(counts)==24 and min(counts.values())==expected


def check_results():
    forward={('oak','2022'),('monkeyflower','2017')}
    rows=[r for r in read('setting_limits.csv') if (r['panel'],r['target']) in forward]
    assert len([r for r in rows if r['scenario']=='main'])==5
    assert all(float(r['margin'])>float(r['other_tangent_gap']) for r in rows)
    assert all(float(r['joint_upper_gap'])<1e-10 for r in read('mixtures.csv')
               if (r['panel'],r['target']) in forward and r['scenario']=='main')
    for r in read('selection.csv'):
        if r['step']=='last_negative':
            assert float(r['attained_max'])+float(r['max_error'])<0
        elif r['step']=='first_nonnegative':
            assert float(r['attained_max'])>=0
    blocks=read('blocks.csv')
    assert len(blocks)==484 and sum(int(r['labels'])>1 for r in blocks)==289
    assert sum(int(r['undated']) for r in blocks)==12
    for r in read('first_summary.csv'):
        assert float(r['lower'])<=float(r['joint'])<0<float(r['uniform'])<=float(r['upper'])


if __name__=='__main__':
    check_folds()
    check_sources()
    check_results()
    print('Forecast identities, source counts, bounds and first observations verified.')
