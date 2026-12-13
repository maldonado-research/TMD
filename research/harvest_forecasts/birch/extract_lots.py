"""Rebuild lot by garden by block means for the 2018 birch emergence observations.

Derived from Solé-Medina et al. (2020), https://doi.org/10.5281/zenodo.3865211
(CC BY 4.0). Retain seed weights on the archived scale and rates in percent.
"""
import argparse
from collections import defaultdict
import csv
from hashlib import sha256
from io import BytesIO
from itertools import product
from pathlib import Path
from statistics import mean
from urllib.request import urlopen

import openpyxl

URL = ('https://zenodo.org/api/records/3865211/files/'
       'Data_Sol%C3%A9-Medina%20et%20al%20AoBPlants.xlsx/content')
SHA256 = 'b66e0651d7ddf686ffa75e8be2042d3cba0d3179eba8984b1d8fae6dcc5b86b4'
YEARS = {'DE1': 2016, 'DE1.17': 2017, 'ES2': 2016, 'ES2.17': 2017, 'LT2': 2016}
FAMILY_COUNTS = {'ES2': 20, 'DE1': 15, 'LT2': 20}
LOTS = 'CH1 DE1 DE1.17 ES1 ES2 ES2.17 FR1 FR2 GB1 IT1 IT2 LT1 LT2'.split()
FIELDS = ['population','lot','harvest','garden','block','sampling','units',
          'weight_raw','emergence_pct','source_rows']


def extract(data):
    if sha256(data).hexdigest() != SHA256:
        raise ValueError('Unexpected input file SHA-256')
    book = openpyxl.load_workbook(BytesIO(data), read_only=True, data_only=True)
    rows = book['Emergence&Survival'].values
    header = next(rows)
    if header != ('Garden','Block','Column','Row','Population','Family',
                  'SeedWeight (g-3)','EmergenceRate','SeedlingSurvivalRate'):
        raise ValueError('Unexpected columns')
    seen, groups, mass = set(), defaultdict(list), {}
    for index, row in enumerate(rows, 2):
        site, block, x, y, lot, family, weight, er, _ = row
        key = site,block,x,y
        if key in seen or not (weight>0 and 0<=er<=100):
            raise ValueError(f'Unexpected location, mass or percentage in row {index}')
        seen.add(key)
        if lot in FAMILY_COUNTS and family in ('',None,'NA'):
            raise ValueError(f'Missing maternal family in row {index}')
        # The methods identify ES2.17 as pooled despite Family = 17.
        unit = str(family) if lot in FAMILY_COUNTS else 'pooled'
        if mass.setdefault((lot,unit),weight) != weight:
            raise ValueError(f'Weight changes across sites or blocks in row {index}')
        groups[lot,site,block].append((unit,weight,er,index))
    book.close()
    expected = list(product(LOTS, ['Germany','Spain'], [1,2,3]))
    if set(groups)!=set(expected) or len(seen)!=510:
        raise ValueError('Unexpected field coverage')
    result = []
    for lot,site,block in expected:
        units, weights, rates, indices = zip(*groups[lot,site,block])
        if lot in FAMILY_COUNTS:
            if len(units)!=FAMILY_COUNTS[lot] or len(set(units))!=len(units):
                raise ValueError('Unexpected maternal units')
            if set(units)!={f for p,f in mass if p==lot}:
                raise ValueError('Inconsistent family roster')
        elif len(units)!=3 or len(set(weights))!=1:
            raise ValueError('Unexpected pooled units')
        result.append([lot.split('.')[0],lot,YEARS.get(lot,''),site,block,
                       'families' if lot in FAMILY_COUNTS else 'pooled',len(units),
                       mean(weights),mean(rates),' '.join(map(str,indices))])
    return result


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,help='local copy of the Zenodo workbook')
    p.add_argument('--output',type=Path,default=Path('lots.csv'))
    a = p.parse_args()
    if a.input:
        data = a.input.read_bytes()
    else:
        with urlopen(URL,timeout=60) as response:
            data = response.read()
    values=extract(data)
    with a.output.open('w',encoding='utf-8',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(FIELDS)
        out.writerows(values)
    print(f'Wrote {len(values)} block means')
