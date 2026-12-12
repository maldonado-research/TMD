"""Rebuild the partridge pea aggregates from Geyer, Kulbaba & Shaw v1.2."""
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
SITES = {'CS': 'csdat.csv', 'GC': 'GCdat.csv', 'KW': 'KWdat.csv'}
G2_LABELS = {'CS': 'G2YR3', 'GC': 'G2YR2', 'KW': 'field'}
YEARS = (2015, 2016, 2017)
MISSING = {'NA', '', '0'}
COUNTS = ['starts', 'germinants', 'flowerers', 'pods', 'pods_raw',
          'repairs', 'pods_collected', 'seeds_counted']
HEADERS = ['site', 'sire', 'year'] + COUNTS + ['seed_mass_n', 'seed_mass_mean']


def read_records(archive, filename):
    """Keep first occurrence of each field, as in the authors' R read.csv."""
    with archive.open(PREFIX + filename) as raw:
        tab = csv.reader(io.TextIOWrapper(raw, encoding='utf-8-sig', newline=''))
        names = next(tab)
        indices = {name: names.index(name) for name in names if name}
        for line, values in enumerate(tab, 2):
            if values:
                yield line, {name: values[j] for name, j in indices.items()}


def planting_key(row):
    return int(row['row']), Decimal(row['position']), int(row['maternalID']), int(row['paternalID'])


def aggregate(archive):
    groups = defaultdict(Counter)
    exclusions = Counter()
    repairs = []
    mass = defaultdict(list)
    linkage = []
    for site, filename in SITES.items():
        by_year = {y: Counter() for y in YEARS}
        for line, row in read_records(archive, filename):
            year, cohort = int(row['year']), row['cohort']
            if cohort == 'greenhouse':
                gen = 'G1'
            elif year == 2017 and cohort == G2_LABELS[site]:
                gen = 'G2'
            else:
                exclusions[site, year, cohort, 'outside_selected_cohorts'] += 1
                continue
            if row['maternalID'] in MISSING:
                exclusions[site, year, cohort, 'unknown_mother'] += 1
                continue
            if row['paternalID'] in MISSING:
                reason = 'unknown_sire' if gen == 'G1' else 'missing_grandsire'
                exclusions[site, year, cohort, reason] += 1
                continue
            # For G2 in 2017, paternalID identifies the mother's sire.
            sire = int(row['paternalID'])
            if gen == 'G1':
                by_year[year][planting_key(row)] += 1
            germ, flower, raw, collected, seeds = (
                int(row[key]) for key in ('Germ', 'flw', 'total.pods',
                                          'total.pods.collected', 'totalseeds'))
            assert 0 <= flower <= germ <= 1 and min(raw, collected, seeds) >= 0
            assert flower or raw == 0
            assert raw or collected == 0
            assert collected or seeds == 0
            pods = max(raw, collected)  # fixup-data.Rmd, consistency.fixup
            if pods > raw:
                repairs.append([filename, line, gen, site, sire, year,
                                row['row'], row['position'], raw, collected, pods])
            groups[gen, site, sire, year].update(
                starts=1, germinants=germ, flowerers=flower, pods=pods, pods_raw=raw,
                repairs=int(pods > raw), pods_collected=collected, seeds_counted=seeds)
            exclusions[site, year, cohort, 'included'] += 1

        # Check sowing year directly, independent of the dates in file names.
        measured = set()
        for _, row in read_records(archive, site + '_2015_planting_data.csv'):
            if row['cohort'] != 'greenhouse' or row['seed.mass'] in ('', 'NA'):
                continue
            key = planting_key(row)
            assert key not in measured
            measured.add(key)
            assert [by_year[y][key] for y in YEARS] == [0, 1, 0]
            weight = Decimal(row['seed.mass'])
            assert weight > 0
            mass[site, key[3]].append(weight)
        linkage.append([site, len(measured), len({key[2:] for key in measured}),
                        len({key[3] for key in measured})] + [
                            sum(by_year[y][key] for key in measured) for y in YEARS])
    return groups, mass, repairs, exclusions, linkage


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, default=ROOT / 'source.zip')
    parser.add_argument('--out', type=Path, default=ROOT)
    args = parser.parse_args()
    if hashlib.sha256(args.archive.read_bytes()).hexdigest() != SHA256:
        raise ValueError('Source differs from Zenodo v1.2. Check the source archive.')
    with ZipFile(args.archive) as archive:
        groups, mass, repairs, exclusions, linkage = aggregate(archive)

    families = sorted(mass)
    assert len(families) == 110 and sum(map(len, mass.values())) == 1772
    assert all({(s, k) for g, s, k, y in groups if g == 'G1' and y == year}
               == set(families) for year in YEARS)
    assert {(s, k) for g, s, k, y in groups if g == 'G2'} <= set(families)
    assert sum(n for (*_, status), n in exclusions.items() if status == 'included') == 33270
    assert sum(exclusions.values()) == 43385
    assert [sum(v['starts'] for (g, _, _, y), v in groups.items() if g == 'G1' and y == yr)
            for yr in YEARS] == [8851, 8855, 8926]
    assert sum(v['starts'] for (g, *_), v in groups.items() if g == 'G2') == 6638
    assert len(groups) == 426 and len(repairs) == 12

    def rows(gen, years):
        for site, sire in families:
            for year in years:
                counts = groups.get((gen, site, sire, year))
                values = [counts[f] for f in COUNTS] if counts else [0] + [''] * (len(COUNTS) - 1)
                weights = mass[site, sire] if gen == 'G1' and year == 2016 else []
                mean = format(sum(weights) / len(weights), '.12f') if weights else ''
                yield [site, sire, year, *values, len(weights), mean]

    args.out.mkdir(exist_ok=True, parents=True)
    def write(filename, headers, data):
        with (args.out / filename).open('w', encoding='utf-8', newline='') as file:
            writer = csv.writer(file, lineterminator='\n')
            writer.writerow(headers)
            writer.writerows(data)

    write('g1.csv', HEADERS, rows('G1', YEARS))
    write('g2_2017.csv', HEADERS, rows('G2', [2017]))
    write('pod_repairs.csv', ['source', 'line', 'generation', 'site', 'sire', 'year',
          'field_row', 'position', 'pods_raw', 'pods_collected', 'pods'], repairs)
    write('row_audit.csv', ['site', 'year', 'cohort', 'status', 'n'],
          [(*key, n) for key, n in sorted(exclusions.items())])
    write('mass_linkage.csv', ['site', 'mass_records', 'crosses', 'sires',
          'matches_2015', 'matches_2016', 'matches_2017'], linkage)
    print('Verified source and wrote five tables:', args.out)


if __name__ == '__main__':
    main()
