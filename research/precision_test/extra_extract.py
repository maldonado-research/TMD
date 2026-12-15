"""Additional raw checks after the primary comparisons, see FOLLOWUP.md."""
from collections import Counter, defaultdict
import csv
import hashlib
import sys
from pathlib import Path
from extract import FILES, write, value
from predict import read, ROOT


def tree_keys(raw, out):
    mask = {r['site']: r for r in read('data/trials.csv') if r['late']}
    expected = {(r['site'], r['block'], r['origin']): int(r['n'])
                for t in ('reference', 'test') for r in read('data/beech_'+t+'.csv')}
    samples, trees, spatial, missing = Counter(), defaultdict(set), defaultdict(set), Counter()
    with raw.open(encoding='latin-1', newline='') as f:
        for r in csv.DictReader(f):
            site, b, s = r['Trial'], r['Block'], r['ID_ProvCode']
            k = site, b, s
            if k not in expected:
                continue
            y = mask[site]['early' if b=='1' else 'late']
            if r['H'+y[-2:]+'cm'] == 'NA':
                continue
            samples[k] += 1
            trees[site,b].add((s,r['Tree']))
            spatial[site,b].add((s,r['Row'],r['Col']))
            missing[site,b] += r['Tree'] in ('NA','')
    assert samples == expected
    rows = []
    for (site,b), tt in sorted(trees.items()):
        n = sum(num for (t,block,s),num in samples.items() if (site,b)==(t,block))
        rows.append([site,b,n,len(tt),missing[site,b],len(spatial[site,b])])
    write(out, 'keys.csv','site block records origin_tree missing_tree origin_row_col',rows)


def fourth_block(raw, out):
    extra = {}
    with raw.open(newline='') as f:
        for r in csv.DictReader(f):
            if r['BLOCK']=='4':
                j = r['LOCATION'],r['YEAR'],r['Entry_Number']
                assert j not in extra
                extra[j] = value(r['YIELD'],Counter())
    rows = []
    for r in read('data/crop_test.csv'):
        if r['crop']=='wheat':
            k = r['site'],r['year'],r['origin']
            x = extra.get(k)
            if x is not None and x>=0:
                rows.append([*k,x])
    write(out,'block4.csv','site year origin yield4',rows)


if __name__=='__main__':
    for name, f in zip(FILES, [tree_keys,fourth_block]):
        path = Path(sys.argv[1])/name
        with path.open('rb') as stream:
            assert hashlib.file_digest(stream, 'sha256').hexdigest()==FILES[name]
        f(path, Path(sys.argv[2]))
