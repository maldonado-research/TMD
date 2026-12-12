"""Independent identities and stress tests for the released tables."""
import argparse
from collections import defaultdict
from dataclasses import replace
from fractions import Fraction

import numpy as np
from analysis import save, METRICS
from iberian import load, forecast
from integer_check import score
from panels import read, birch, forest, check_inputs
from model import predictions, gain, unit, country_mean
from siblings import inputs, forecasts


def unchanged(before,after):
    assert before.keys()==after.keys()
    for name,p in before.items():
        assert p.min()>0 and abs(p.sum()-1)<1e-11
        np.testing.assert_array_equal(p,after[name])



def trees(tables):
    for d in [birch(),forest('fir'),forest('beech')]:
        for c in sorted(set(d.countries)):
            keep=d.countries!=c
            alt=d.output.copy()
            alt[~keep]=np.arange(len(d.ids))
            unchanged(predictions(d,c,.1),predictions(replace(d,output=alt),c,.1))
            if d.name=='birch':
                continue
            sub=replace(d,output=d.output[keep],countries=d.countries[keep],
                        gardens=list(np.array(d.gardens)[keep]))
            for model,base in [('weight','start'),('history_weight','history')]:
                scores=[]
                for y,label in zip(sub.output,sub.countries):
                    f=predictions(sub,label,.1)
                    scores.append(gain(unit(y),f[model],f[base],sub.groups)[:3])
                means=country_mean(np.array(scores),sub.countries).mean(axis=0)
                tables['country_refits'].append(dict(species=d.name,omitted=c,
                    model=model,base=base,**dict(zip(METRICS[:3],means))))
    for r in read('summary.csv')+read('sibling_summary.csv')+read('iberian_summary.csv'):
        assert abs(float(r['within'])+float(r['between'])-float(r['total']))<1e-9
    main=[r for r in read('summary.csv') if (r['variant'],r['penalty'],r['model'],r['base'])
          ==('main','0.1','weight','start')]
    assert len(main)==3
    for r in main:
        assert not (float(r['within'])>0 and float(r['between'])<0)
    beech=[r for r in read('gardens.csv') if (r['species'],r['variant'],r['penalty'],r['model'],r['base'])
           ==('beech','main','0.1','weight','start')]
    assert [r['country'] for r in beech if float(r['between'])>=0]==['Sweden'] and len(beech)==17


def sibling_test():
    _,_,_,x,data=inputs(False)
    n=data['n_field']
    for i in range(3):
        for col in ['n_germinated_2016','n_alive_2017']:
            y=data[col]
            alt=y.copy()
            alt[i]=n[i]-y[i]
            unchanged(forecasts(x,n,n,y,i),forecasts(x,n,n,alt,i))


def iberia(tables):
    blocks=read('iberia/blocks.csv')
    for outcome in ['rosettes','adults']:
        d,missing=load(outcome)
        for c in set(d.countries):
            alt=d.output.copy()
            alt[d.countries==c]=np.arange(len(d.ids))
            unchanged(forecast(d,c),forecast(replace(d,output=alt),c))
        coef,means=score(d)
        cap=np.zeros_like(missing)
        obs=np.zeros_like(missing)
        for r in blocks:
            i,j=d.gardens.index(int(r['experiment'])),d.ids.index(r['code'])
            if int(r['start_year'])<2012 or int(r['block'])<=6:
                if r[outcome]:
                    obs[i,j]+=int(r[outcome])
                else:
                    cap[i,j]+=60
        np.testing.assert_array_equal(obs,d.output)
        for row in read('integer_crossings.csv'):
            if row['outcome']!=outcome:
                continue
            k=METRICS.index(row['component'])
            assert means[k]<0
            r=Fraction(row['fraction'])
            for strict in [1,0]:
                completed=obs.copy()
                for i,n in enumerate(obs.sum(axis=1)):
                    left=(n*r.numerator-strict)//(r.denominator-r.numerator)
                    # Allocate counts by source while each addition improves the running mean.
                    s=obs[i]@coef[i,:,k]
                    for j in np.argsort(-coef[i,:,k],kind='stable'):
                        if left==0 or coef[i,j,k]<=s/n:
                            break
                        add=min(cap[i,j],left)
                        completed[i,j]+=add
                        left-=add
                        n+=add
                        s+=add*coef[i,j,k]
                values=(unit(completed)[:,:,None]*coef).sum(axis=1)
                avg=country_mean(values,d.countries).mean(axis=0)
                assert (avg[k]<0)==bool(strict)
                assert abs(avg[k]-float(row['before' if strict else 'at']))<1e-10
                if not strict:
                    delta=completed-obs
                    tables['joint_scores'].append(dict(outcome=outcome,
                        optimized=row['component'],fraction=str(r),added=delta.sum(),
                        **dict(zip(METRICS[:3],avg))))
                    for i,j in zip(*np.nonzero(delta)):
                        tables['allocations'].append(dict(outcome=outcome,optimized=row['component'],
                            experiment=d.gardens[i],code=d.ids[j],extra=delta[i,j],capacity=cap[i,j]))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    check_inputs()
    tables=defaultdict(list)
    trees(tables)
    sibling_test()
    iberia(tables)
    save(tables,parser.parse_args().write)
    print('Held-out outcomes excluded, score identities and integer crossings verified.')
