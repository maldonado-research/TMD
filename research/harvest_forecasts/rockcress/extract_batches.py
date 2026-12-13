"""Join greenhouse parental-generation controls and field offspring by family.

Source data from Wadgymar et al. (2018), https://doi.org/10.5061/dryad.nf45q26
(CC0). Study methods and Fig. 1 at https://doi.org/10.1086/700097.
"""
import argparse
import csv
from collections import Counter, defaultdict
from hashlib import sha256
import io
from pathlib import Path
from statistics import mean
from urllib.request import urlopen

BASE = 'https://zenodo.org/api/records/4945767/files/'
HASHES = {
    'ME_field_Dryad.csv': '343e60534fa35fb982fa9b4038eeaf2324a7ae020363f05c100ec5a5b992008e',
    'ME_GC_Dryad.csv': '027e8d01013aef612822104e6e5065bd5a5463a7b020c4f576163507c6c11919',
}
SITES = {'Gothic':'G', 'Peanut Mine':'PM', 'North Pole':'NP', 'GH':'GH'}
COLUMNS = ['population','genotype','mother_id','maternal_garden','maternal_treatment',
           'n_siblings','sibling_mass_mean_raw','offspring_garden','n_field',
           'n_germinated_2016','n_alive_2017']


def load(name,folder):
    if folder:
        data = (folder/name).read_bytes()
    else:
        with urlopen(BASE + name + '/content', timeout=60) as response:
            data = response.read()
    if sha256(data).hexdigest()!=HASHES[name]:
        raise ValueError('Unexpected archive SHA-256 for ' + name)
    return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'),newline='')))


def field_key(r):
    return (r['Population'],r['Maternal_family'],r['Mother_ID'],
            r['Maternal_Garden'],r['Maternal_treatment'])


def sibling_key(r):
    return (r['Population'],r['Maternal_Genotype'],r['Mom_ID'],
            SITES[r['Garden']],r['Maternal_Treatment'])


def position(r):
    return r['Offspring_garden'],r['block'],r['column '],r['row']


def extract(field,siblings,retain=False):
    a,b = set(map(field_key,field)), set(map(sibling_key,siblings))
    if len(a)!=112 or len(b)!=112 or {k[0] for k in a^b}!={'GV183'}:
        raise ValueError('Unexpected key coverage')
    # GV183 has a matched greenhouse control and six nonmatching field mothers.
    keep = {k for k in a&b if k[0]!='GV183'}
    labels = set(k[:2] for k in keep)
    envs = {(g,t) for g in ('G','PM','NP') for t in ('r','c')} | {('GH','S1')}
    if (len(keep)!=105 or len(labels)!=15 or len({k[2] for k in keep})!=105 or
            {(k[:2],k[3:]) for k in keep}!={(label,e) for label in labels for e in envs}):
        raise ValueError('Unexpected family or seed batch roster')
    seen, weights = set(), defaultdict(list)
    for r in siblings:
        k=sibling_key(r)
        if k not in keep or r['Seed_ID']!=r['Mom_ID']+'_'+r['Individual']:
            continue
        if r['Seed_ID'] in seen or float(r['Seed_mass'])<=0:
            raise ValueError('Repeated or invalid measurement')
        seen.add(r['Seed_ID'])
        weights[k].append(float(r['Seed_mass']))
    if (set(weights)!=keep or len(seen)!=2397 or
            sum(len(v) for k,v in weights.items() if k[3]=='GH')!=353):
        raise ValueError('Unexpected sibling measurement coverage')

    positions=Counter(map(position,field))
    totals=defaultdict(lambda:[0,0,0])
    for r in field:
        k=field_key(r)
        if k not in keep or (not retain and positions[position(r)]!=1):
            continue
        g,s=r['germinated_2016'],r['survival_through_2017']
        if (g,s) not in {('0','NA'),('1','0'),('1','1')}:
            raise ValueError('Unexpected field outcome')
        v=totals[k,r['Offspring_garden']]
        v[0]+=1
        v[1]+=int(g)
        v[2]+=int(s=='1')
    if set(totals)!={(k,g) for k in keep for g in ('G','PM','NP')}:
        raise ValueError('Incomplete field design')
    counts=tuple(sum(v[0] for (k,g),v in totals.items() if (k[3]=='GH')==flag)
                 for flag in (False,True))
    if counts!=((8424,1389) if retain else (8414,1387)):
        raise ValueError('Unexpected sample size')
    return [(*k,len(weights[k]),mean(weights[k]),g,*totals[k,g]) for k,g in sorted(totals)]


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input-dir',type=Path)
    p.add_argument('--output-dir',type=Path,default=Path('.'))
    a=p.parse_args()
    a.output_dir.mkdir(exist_ok=True,parents=True)
    field,siblings=[load(name,a.input_dir) for name in HASHES]
    for flag,filename in ((False,'batches.csv'),(True,'retained.csv')):
        rows=extract(field,siblings,flag)
        with (a.output_dir/filename).open('w',encoding='utf-8',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(COLUMNS)
            w.writerows(rows)
        print(filename,len(rows),'rows')
