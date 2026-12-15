"""Split checked field records into reference, forecast inputs and withheld responses."""
import csv
import hashlib
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import sqlite3
import sys

HERE = Path(__file__).resolve().parent


def save(where, name, keys, rows):
    where.mkdir(exist_ok=True, parents=True)
    with (where / (name+'.csv')).open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(keys.split())
        w.writerows(rows)
    print(name, len(rows))


def valid(x):
    if x in ('NA', '', None):
        return False
    y = Decimal(str(x))
    return y.is_finite() and y >= 0


def parse(path, endpoint):
    # Old codes and locations are identified regardless of availability.
    cells = defaultdict(lambda: defaultdict(list))
    sites, old = defaultdict(set), set()
    with path.open(newline='',encoding='utf-8-sig') as f:
        reader = csv.reader(f,delimiter=';')
        assert next(reader)[:3] == ['year','location_code','variety_code']
        for yr, loc, vid, *tail in reader:
            year = int(yr)
            assert loc.startswith('L') and vid.startswith('V')
            site = int(loc[1:])
            sites[year].add(site)
            if year <= 2010:
                old.add(vid)
            b, v = tail if endpoint=='yield' else ('1',tail[0])
            if valid(v):
                cells[year,site,vid][int(b)].append(v)
    full = defaultdict(dict)
    keys = [1,2,3] if endpoint=='yield' else [1]
    for (y,l,i), reps in cells.items():
        if all(len(reps[k])==1 for k in keys):
            full[y,l][i] = tuple(reps[k][0] for k in keys)
    return full, sites, old


def main(raw, public, withheld):
    for line in (HERE/'raw.sha256').read_text().splitlines():
        digest, name = line.split()
        with (raw/name).open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest() != digest:
                raise ValueError('File mismatch '+name)
    archive = {k:parse(raw/(stem+'_v1.0.0.csv'),k) for k,stem in
               [('yield','yield'),('protein','proteinContent')]}
    old = set.union(*(o for d,s,o in archive.values()))
    reference, coverage, cohorts, donors, blinded, targets = [], [], [], [], [], []
    for (y,l), d in sorted(archive['yield'][0].items()):
        if y <= 2010 and l%2 and len(d)>=5:
            for i, x in sorted(d.items()):
                reference.append(['Swiss',y,'L'+str(l),i,*x])
    with (raw/'crop_reference.csv').open(newline='') as f:
        for r in csv.DictReader(f):
            if r['crop']=='wheat' and int(r['year'])<=2010:
                reference.append(['California',r['year'],r['site'],r['origin'],
                                  r['block1'],r['block2'],r['block3']])
    for trait,(records,sites,_) in archive.items():
        for y in range(2016,2024):
            locs = sorted(sites[y])
            intersection = set.intersection(*(set(records[y,l]) for l in locs))
            roster = sorted(intersection-old)
            src = [l for l in locs if l%2]
            dst = [l for l in locs if not l%2]
            eligible = len(roster)>=5 and len(src)>=3 and len(dst)>0
            names = lambda ls: ' '.join('L'+str(l) for l in ls)
            coverage.append([trait,y,names(src),names(dst),len(intersection),len(roster),int(eligible)])
            if not eligible:
                locs = [l for l in locs if records[y,l]]
                roster = sorted(set.intersection(*(set(records[y,l]) for l in locs))-old)
                assert len(roster)>=5 and sum(l%2 for l in locs)>=3 and any(l%2==0 for l in locs)
            for l in locs:
                site = 'L'+str(l)
                for i in roster:
                    vals = records[y,l][i]
                    if l%2:
                        for rep, v in enumerate(vals,1):
                            donors.append([trait,y,site,i,rep,v])
                    elif trait=='yield':
                        key = ['Swiss',y,site,site,i]
                        blinded.append([*key,vals[0]])
                        targets.append([*key,*vals[1:]])
                    else:
                        targets.append(['protein',y,site,site,i,vals[0],''])
    for code, kind in [('SW','wheat'),('SG','barley'),('SH','oats')]:
        path = raw/f'IBLA_SOGE_{code}_zenodo_2025_04_30.sqlite'
        db = sqlite3.connect(path.absolute().as_uri()+'?mode=ro&immutable=1',uri=True)
        try:
            rows = db.execute("""
              SELECT h.year,s.fk_site_id,t.Town,s.fk_variety_id,s.block,h.yield_biomass
              FROM harvest_tbl h JOIN spatial_design_tbl s
              ON h.fk_spatial_design_id=s.pk_spatial_design_id
              JOIN site_tbl t ON t.pk_site_id=s.fk_site_id
            """).fetchall()
            assert len(rows)==db.execute('SELECT COUNT(*) FROM harvest_tbl').fetchone()[0]
        finally:
            db.close()
        panels = defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
        for y,l,t,i,b,v in rows:
            if 2019<=int(y)<=2024:
                reps = panels[int(y),l,t][i]
                if valid(v):
                    reps[int(b)].append(str(v))
        for (y,l,t),cells in sorted(panels.items()):
            roster = sorted(i for i,d in cells.items() if all(len(d[b])==1 for b in [1,2,3]))
            cohorts.append([kind,y,l,t,len(cells),len(roster),int(len(roster)>=5)])
            if len(roster)>=5:
                for i in roster:
                    x = cells[i]
                    key = [kind,y,l,t,i]
                    blinded.append([*key,x[1][0]])
                    targets.append([*key,x[2][0],x[3][0]])
    save(public,'reference','archive year site variety x1 x2 x3',reference)
    save(public,'excluded','variety',[[x] for x in sorted(old)])
    save(public,'coverage','trait year donors targets shared unseen eligible',coverage)
    save(public,'external','archive year site town labels complete eligible',cohorts)
    save(public,'donors','trait year site variety repetition value',donors)
    save(public,'first','archive year site town variety x1',blinded)
    save(withheld,'responses','archive year site town variety y2 y3',targets)


if __name__=='__main__':
    main(*(Path(p) for p in sys.argv[1:]))
