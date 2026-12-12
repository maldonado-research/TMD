"""Audit KW 2017 coordinates and write the G1 and G2 repeated-position exclusions.

A position is a (field row, position) pair in KW.planting.data.final.csv.
The audit checks the cohort and both parent identifiers at every match.
The exclusion removes every record at repeated coordinates. It does not
assume that one particular observation gives the true output there.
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
PREFIX = 'cjgeyer-MeanFitness-fd5b7dd/analysis/'


def read(archive, name):
    with archive.open(PREFIX + name) as raw:
        yield from csv.DictReader(io.TextIOWrapper(raw, encoding='utf-8-sig', newline=''))


def coordinate(row):
    return int(row['row']), Decimal(row['position'])


def audit(archive, selected):
    plan = {}
    for row in read(archive, 'KW.planting.data.final.csv'):
        if row['cohort'] in ('greenhouse', 'field'):
            key = coordinate(row)
            assert key not in plan
            plan[key] = row['cohort'], int(row['sireID']), int(row['damID'])

    observations = defaultdict(list)
    for row in read(archive, 'KWdat.csv'):
        key = coordinate(row)
        if key in plan:
            assert row['year'] == '2017'
        if row['year'] == '2017' and row['cohort'] in ('greenhouse', 'field'):
            assert plan[key] == (row['cohort'], int(row['paternalID']), int(row['maternalID']))
            observations[key].append(row)
    assert observations.keys() == plan.keys()

    totals = defaultdict(Counter)
    multiplicity = defaultdict(Counter)
    for key, rows in observations.items():
        cohort, sire, _ = plan[key]
        multiplicity[cohort][len(rows)] += 1
        if cohort != selected:
            continue
        group = totals[sire]
        group['planting_positions'] += 1
        if len(rows) > 1:
            group['repeated_positions'] += 1
            group['repeated_starts'] += len(rows)
            # Apply the same per-record correction as in fixup-data.Rmd.
            group['repeated_pods'] += sum(max(int(r['total.pods']), int(r['total.pods.collected']))
                                          for r in rows)
            group['different_pod_totals'] += len({r['total.pods'] for r in rows}) > 1
            group['different_germination'] += len({r['Germ'] for r in rows}) > 1
            group['identical_records'] += len(rows) - len({tuple(r.values()) for r in rows})

    assert multiplicity['greenhouse'] == {1: 3390, 2: 54, 3: 6}
    assert multiplicity['field'] == {1: 3979, 2: 36, 3: 5}
    if selected == 'field':
        assert len(totals) == 44
        return totals
    assert len(totals) == 48
    assert sum(totals.values(), Counter()) == Counter(
        planting_positions=3450, repeated_positions=60, repeated_starts=126,
        repeated_pods=993, different_pod_totals=46, different_germination=9,
        identical_records=1)
    return totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, default=ROOT / 'source.zip')
    parser.add_argument('--out', type=Path, default=ROOT)
    args = parser.parse_args()
    if hashlib.sha256(args.archive.read_bytes()).hexdigest() != SHA256:
        raise ValueError('Source differs from Zenodo v1.2. Check the source archive.')
    with ZipFile(args.archive) as archive:
        args.out.mkdir(parents=True, exist_ok=True)
        columns = ['planting_positions', 'repeated_positions', 'repeated_starts', 'repeated_pods']
        for cohort, output in (('greenhouse','kw_positions.csv'), ('field','kw_positions_g2.csv')):
            totals = audit(archive, cohort)
            with (args.out / output).open('w', encoding='utf-8', newline='') as out:
                writer = csv.writer(out, lineterminator='\n')
                writer.writerow(['site', 'sire', 'year', *columns])
                for sire, values in sorted(totals.items()):
                    writer.writerow(['KW', sire, 2017, *(values[c] for c in columns)])


if __name__ == '__main__':
    main()
