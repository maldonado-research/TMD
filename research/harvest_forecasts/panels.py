"""Build paired prediction problems from published plant phenotype summaries."""
import csv
import hashlib
from pathlib import Path
from dataclasses import dataclass, replace
import numpy as np

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT/name).open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))


def verify():
    for line in (ROOT/'inputs.sha256').read_text().splitlines():
        digest,name=line.split('  ')
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:
            raise ValueError(name)


@dataclass
class Fold:
    panel: str
    scenario: str
    target: str
    setting: str
    batch: str
    sources: list
    exposure: np.ndarray
    rates: np.ndarray
    same: np.ndarray
    other: np.ndarray
    mass: np.ndarray
    previous: np.ndarray

    def __post_init__(self):
        for v in (self.exposure,self.rates,self.same,self.other,self.mass,self.previous):
            assert v.shape == (len(self.sources),) and np.isfinite(v).all() and v.min()>=0
        assert min(self.exposure.min(),self.mass.min(),self.previous.min())>0

    def omit(self, names):
        mask=np.array([i not in names for i in self.sources])
        assert mask.sum()==len(mask)-len(names)
        return replace(self,scenario='omit_'+'_'.join(names),sources=list(np.array(self.sources)[mask]),
                       **{key:getattr(self,key)[mask] for key in
                          ['exposure','rates','same','other','mass','previous']})


def harvest(panel,rows,years,settings,scenario='main'):
    """Row tuples give source, year, setting, trials, successes and mass or None."""
    ids=sorted({r[0] for r in rows})
    assert len(ids)=={'oak':8,'monkeyflower':6}[panel]
    index={v:i for i,v in enumerate(ids)}
    for target in years:
        other=next(y for y in years if y!=target)
        for held in settings:
            # Two history channels and a target channel. All share the same source order.
            n=np.zeros((3,len(ids)))
            y=np.zeros_like(n)
            mass=np.zeros((2,len(ids)))
            count=np.zeros_like(mass)
            for src,year,site,exposure,success,weight in rows:
                i=index[src]
                assert site in settings and year in years and 0<=success<=exposure
                k=int(year!=target)
                if weight is not None and (site!=held or 'refmass' not in scenario):
                    mass[k,i]+=weight
                    count[k,i]+=1
                if site==held and k:
                    continue
                channel=2 if site==held else k
                n[channel,i]+=exposure
                y[channel,i]+=success
            assert n.min()>0 and count.min()>0
            same,diff,test=y/n
            m,b=mass/count
            d=Fold(panel,scenario,target,str(held),other,ids,n[2],test,same,diff,m,b)
            yield d
            if scenario=='main':
                for i in ids:
                    yield d.omit([i])
                if panel=='oak':
                    yield d.omit(['QUI','TAB'])
                    yield d.omit(['FER','TAB'])


def oak():
    data=read('oak/seeds.csv')
    assert len(data)==1589 and len({(r['code'],r['seed']) for r in data})==1589
    for test in ['main','refmass','exclude_day0','exclude_disputed']:
        rows=[]
        for r in data:
            hit=int(r['germinated'])
            drop=((test=='exclude_day0' and hit==1 and r['elapsed']=='0') or
                  (test=='exclude_disputed' and r['seed']=='alc_01_05'))
            rows.append((r['source'],r['year'],r['temperature'],int(not drop),
                         0 if drop else hit,float(r['mass']) if r['mass'] else None))
        yield from harvest('oak',rows,['2021','2022'],['15','20','25'],test)


def monkeyflower():
    data=read('monkeyflower/families.csv')
    assert len(data)==len({r['family'] for r in data})==1765
    assert len({(r['tray'],r['cell']) for r in data})==len(data)
    assert sum(bool(r['mean_mass_ug']) for r in data)==350
    assert not any(r['mean_mass_ug'] and int(r['germinated'])==0 for r in data)
    for test in ['main','refmass','halves','halves_refmass','weighed']:
        rows=[]
        for r in data:
            tray=int(r['tray'])
            mass=float(r['mean_mass_ug']) if r['mean_mass_ug'] else None
            if test=='weighed' and mass is None:
                continue
            side=int(tray>28) if 'halves' in test else tray%2
            rows.append((r['population'],r['year'],side,int(r['seeds']),int(r['germinated']),mass))
        yield from harvest('monkeyflower',rows,['2010','2017'],[0,1],test)


def birch():
    rows=read('birch/lots.csv')
    ids=['DE1','ES2']
    for target,other in [('2016','2017'),('2017','2016')]:
        for garden,ref in [('Germany','Spain'),('Spain','Germany')]:
            def vector(year,site,key='emergence_pct',drop=''):
                return np.array([np.mean([float(r[key]) for r in rows if r['population']==i
                    and r['harvest']==year and r['garden']==site and r['block']!=drop]) for i in ids])
            for block in ('','1','2','3'):
                yield Fold('birch','omit_block_'+block if block else 'main',target,garden,other,ids,
                           np.ones(2),vector(target,garden,drop=block)/100,
                           vector(target,ref)/100,vector(other,ref)/100,
                           vector(target,ref,'weight_raw'),vector(other,ref,'weight_raw'))


def rockcress():
    for filename in ['batches','retained']:
        data=read('rockcress/'+filename+'.csv')
        sites=['G','NP','PM']
        sources=sorted(set(r['genotype'] for r in data))
        lookup={(r['maternal_garden']+'_'+r['maternal_treatment'],r['offspring_garden'],
                 r['genotype']):r for r in data}
        assert len(lookup)==len(data)==315 and len(sources)==15
        for maternal in sites:
            for tr,alt in [('c','r'),('r','c')]:
                group=maternal+'_'+tr
                for test in sites:
                    refs=[s for s in sites if s!=test]
                    def col(g,s,k):
                        return np.array([float(lookup[g,s,i][k]) for i in sources])
                    def rate(g,k):
                        return sum(col(g,s,k) for s in refs)/sum(col(g,s,'n_field') for s in refs)
                    n=col(group,test,'n_field')
                    for year,endpoint in [('2016','n_germinated_2016'),('2017','n_alive_2017')]:
                        for other in [maternal+'_'+alt,'GH_S1']:
                            name='parent' if other=='GH_S1' else 'main'
                            if filename=='retained':
                                name+='_retained'
                            yield Fold('rockcress',name,year,test,group,sources,n,
                                       col(group,test,endpoint)/n,rate(group,endpoint),rate(other,endpoint),
                                       col(group,test,'sibling_mass_mean_raw'),
                                       col(other,test,'sibling_mass_mean_raw'))


def all_folds():
    verify()
    yield from oak()
    yield from monkeyflower()
    yield from birch()
    yield from rockcress()
