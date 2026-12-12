"""Cross-check the two possible KW 2017 G2 mother links in Zenodo v1.2.

The authors use the recorded maternal grandsire in KWdat.csv. This exploratory
check compares maternalpositionID with (maternalrow, maternalposition) in
KW.planting.data.final.csv. It excludes unresolved links without reassigning
descendants. Run with --archive source.zip and an optional --out directory.
"""
import argparse
import csv
import hashlib
import io
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
SHA256 = 'e4d6f5f32c180375985ea2e81257fac0849377a1783a25f8a0cf051c6d5babed'


def read(z, name):
    with z.open('cjgeyer-MeanFitness-fd5b7dd/analysis/' + name) as f:
        yield from csv.DictReader(io.TextIOWrapper(f, encoding='utf-8-sig', newline=''))


def place(r):
    return int(r['row']), Decimal(r['position'])


def audit(z):
    parents, children = {}, defaultdict(list)
    for r in read(z, 'KWdat.csv'):
        if r['year'] == '2016' and r['cohort'] == 'greenhouse' and r['paternalID'] != '0':
            assert place(r) not in parents
            parents[place(r)] = r
        if r['year'] == '2017' and r['cohort'] == 'field':
            children[place(r)].append(r)
    # The filename uses 2015, but the key is explicitly named 2016positionID.
    by_id = {}
    for r in read(z, 'KW_2015_planting_data.csv'):
        if r['cohort'] != 'greenhouse' or r['paternalID'] == 'NA':
            continue
        p = parents[place(r)]
        assert (p['paternalID'], p['maternalID']) == (r['paternalID'], r['maternalID'])
        by_id[int(r['2016positionID'])] = place(r)
    assert len(parents) == len(by_id) == len(set(by_id.values())) == 3447

    issues = defaultdict(Counter)
    retained = defaultdict(Counter)
    for r in read(z, 'KW.planting.data.final.csv'):
        if r['cohort'] != 'field':
            continue
        obs = children.pop(place(r))
        mid = int(r['maternalpositionID'])
        loc = by_id[mid]
        p = parents[loc]
        sire, dam = r['sireID'], r['damID']
        assert (p['paternalID'], p['maternalID']) == (sire, dam)
        assert all((t['paternalID'], t['maternalID']) == (sire, dam) for t in obs)
        pods = sum(max(int(t['total.pods']), int(t['total.pods.collected'])) for t in obs)
        row, pos = r['maternalrow'], Decimal(r['maternalposition'])
        alt = (int(row), pos) if row.isdigit() else None
        if alt == loc:
            assert int(p['totalseeds']) > 0
            retained[int(sire)].update(starts=len(obs), pods=pods)
        else:
            q = parents[alt] if alt else {}
            if alt:
                assert p['Germ'] == '0' and int(q['totalseeds']) > 0
            assert len(obs) == 1  # no overlap with the repeated-position exclusion
            key = (int(sire), int(dam), mid, *loc, p['Germ'], p['totalseeds'], row,
                   pos, q.get('paternalID', ''), q.get('totalseeds', ''))
            issues[key].update(starts=len(obs), pods=pods)
    assert not children and len(issues) == 8 and len(retained) == 42
    assert sum(issues.values(), Counter()) == Counter(starts=161, pods=14)
    assert sum(retained.values(), Counter()) == Counter(starts=3905, pods=1380)
    return issues, retained


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, default=ROOT / 'source.zip')
    parser.add_argument('--out', type=Path, default=ROOT)
    args = parser.parse_args()
    if hashlib.sha256(args.archive.read_bytes()).hexdigest() != SHA256:
        raise ValueError('Source differs from Zenodo v1.2.')
    with ZipFile(args.archive) as z:
        issues, retained = audit(z)
    args.out.mkdir(exist_ok=True, parents=True)
    with (args.out / 'kw_mother_audit.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['sire', 'dam', 'maternalpositionID', 'row_by_id', 'position_by_id',
                    'germ_by_id', 'seeds_by_id', 'maternalrow', 'maternalposition',
                    'sire_by_location', 'seeds_by_location', 'excluded_starts', 'excluded_pods'])
        for key, v in sorted(issues.items()):
            w.writerow([*key, v['starts'], v['pods']])
    with (args.out / 'kw_g2_agree.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['site', 'sire', 'year', 'starts', 'pods'])
        for sire, v in sorted(retained.items()):
            w.writerow(['KW', sire, 2017, v['starts'], v['pods']])


if __name__ == '__main__':
    main()
