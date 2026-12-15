"""Replay checks on the archived splits, score identities and sensitivity results."""
from math import isclose
from statistics import mean
from predict import read, group, F, leaders, phase_map, table
import sys


def checked_split():
    excluded = {r['variety'] for r in read('data/excluded')}
    training = [r for r in read('data/reference') if r['archive']=='Swiss']
    assert len(excluded)==46 and {r['variety'] for r in training} <= excluded
    assert max(int(r['year']) for r in training)==2010
    assert all(int(r['site'][1:])%2 for r in training)
    counts = {}
    for r in read('data/responses'):
        if r['archive'] in ('Swiss','protein'):
            assert int(r['year'])>=2016 and int(r['site'][1:])%2==0
            assert r['variety'] not in excluded
            if r['archive']=='Swiss' and phase_map()['yield',r['year']]=='planned':
                counts.setdefault((r['year'],r['site']),set()).add(r['variety'])
    assert len(counts)==30 and sum(map(len,counts.values()))==265
    assert len(set.union(*counts.values()))==37
    assert leaders([(1,1,0),(1,2,0)])==[F(1,4),F(3,4),0]


def identical_records():
    # Exploratory. Exclude a panel if its three vectors match on every entry.
    key = lambda r: (r['year'],r['site'],r['variety'])
    x = {key(r):F(r['x1']) for r in read('data/first') if r['archive']=='Swiss'}
    target = [r for r in read('data/responses') if r['archive']=='Swiss']
    same = {k for k,rows in group(target,'year','site').items() if
            all(x[key(r)]==F(r['y2'])==F(r['y3']) for r in rows)}
    assert same=={('2016','L4')}
    for omit in [False, True]:
        def take(r):
            return r['phase']=='planned' and not (omit and (r['year'],r['site']) in same)
        a = [r for r in read('plot_errors') if r['archive']=='Swiss' and take(r)]
        b = [r for r in read('leader_errors') if r['trait']=='yield' and take(r)]
        assert len(a)==len(b)==30-int(omit)
        ma = {k:mean(float(r[k]) for r in a)
              for k in ['scaled_half','scaled_three_quarters','scaled_Swiss','scaled_full']}
        mb = {k:mean(float(r[k]) for r in b) for k in ['loss_one','loss_three','hit_one','hit_three']}
        yield dict(omit_identical=int(omit),panels=len(a),**ma,**mb)


def check_curves():
    close = lambda x,y: isclose(float(x),float(y),abs_tol=1e-12)
    comp = {(r['trait'],r['group']):r for r in read('misses')}
    for k,v in group(read('tolerance'),'trait','group').items():
        assert float(v[0]['tolerance'])==0
        for rule in ['one','three']:
            assert close(v[0][rule],comp[k]['hit_'+rule])
            p = [float(r[rule]) for r in v]
            assert p==sorted(p) and p[-1]==1
        assert close(v[-1]['area_to_here'],comp[k]['total_saved'])
    assert len([r for r in read('tolerance') if r['trait']=='yield'])==196
    assert min(float(r['difference']) for r in read('tolerance') if r['trait']=='yield')==0
    saved = {(r['omit_by'],r['omit']):r['saving'] for r in read('leader_summary')
             if r['trait']=='yield' and r['phase']=='planned'}
    for r in read('tolerance_omissions'):
        assert close(r['area'],saved[r['omit_by'],r['omit']])
        assert (float(r['minimum'])<0)==(r['omit']=='2017')
    for v in group(read('iowa_summary'),'omit','value').values():
        now,prior = sorted(v,key=lambda r:r['lag'])
        assert float(now['saving'])>0>float(prior['saving'])
        assert float(now['loss_three'])<float(prior['loss_three'])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    checked_split()
    table('repetition_check',list(identical_records()),'--write' in sys.argv)
    check_curves()
    print('Split, ties, sensitivity and distribution checks passed')
