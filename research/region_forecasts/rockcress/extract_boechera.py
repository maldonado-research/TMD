"""Match sibling seed masses to Boechera stricta field outcomes by maternal identity.

Data from Wadgymar, Mactavish and Anderson (2018), CC0,
https://doi.org/10.5061/dryad.nf45q26 mirrored at https://zenodo.org/records/4945767.
Study methods https://doi.org/10.1086/700097. Field seeds were not weighed.
Uses only the Python 3 standard library.
"""
import argparse
import csv
import hashlib
import io
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from urllib.request import urlopen

BASE = 'https://zenodo.org/api/records/4945767/files/'
HASHES = {
    'ME_field_Dryad.csv': '343e60534fa35fb982fa9b4038eeaf2324a7ae020363f05c100ec5a5b992008e',
    'ME_GC_Dryad.csv': '027e8d01013aef612822104e6e5065bd5a5463a7b020c4f576163507c6c11919',
}
SITES = {'Gothic': 'G', 'Peanut Mine': 'PM', 'North Pole': 'NP'}
MOTHER = ['population', 'genotype', 'mother_id', 'maternal_garden', 'maternal_treatment']
MASS = ['n_siblings', 'sibling_mass_mean_raw']
SITE = ['offspring_garden', 'offspring_treatment']


def read(name, folder):
    if folder is None:
        with urlopen(BASE + name + '/content', timeout=60) as response:
            raw = response.read()
    else:
        raw = (folder / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != HASHES[name]:
        raise ValueError('Archive hash mismatch for ' + name)
    return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline='')))


def write(folder, name, fields, rows):
    with (folder / name).open('w', newline='', encoding='utf-8') as handle:
        writer = csv.writer(handle, lineterminator='\n')
        writer.writerow(fields)
        writer.writerows(rows)


def extract(field, siblings, folder, retain_repeats=False):
    def mother_field(row):
        return (row['Population'], row['Maternal_family'], row['Mother_ID'],
                row['Maternal_Garden'], row['Maternal_treatment'])

    def mother_siblings(row):
        return (row['Population'], row['Maternal_Genotype'], row['Mom_ID'],
                SITES[row['Garden']], row['Maternal_Treatment'])

    def position(row):
        return (row['Offspring_garden'], row['block'], row['column '], row['row'])

    field_ids = {mother_field(r) for r in field if r['Maternal_Garden'] != 'GH'}
    sib_ids = {mother_siblings(r) for r in siblings if r['Garden'] != 'GH'}
    # No corrections inferred from a similar identifier or a shared population.
    if (len(field_ids), len(sib_ids)) != (96, 96) or {
        k[0] for k in field_ids ^ sib_ids
    } != {'GV183'}:
        raise ValueError('Unexpected mismatching identities')
    keep = field_ids & sib_ids
    if len(keep) != 90 or set(Counter(k[1] for k in keep).values()) != {6}:
        raise ValueError('Incomplete set of maternal environments')
    weights, mass_rows = defaultdict(list), []
    for idx, row in enumerate(siblings, 2):
        if row['Garden'] == 'GH':
            continue
        key = mother_siblings(row)
        if key not in keep or row['Seed_ID'] != row['Mom_ID'] + '_' + row['Individual']:
            continue
        # Include all pre-planting measurements that pass the ID checks,
        # without selecting on later sibling germination or viability.
        weights[key].append(float(row['Seed_mass']))
        mass_rows.append((idx,) + key + (row['Seed_ID'], row['Seed_mass']))
    if set(weights) != keep or len({x[-2] for x in mass_rows}) != len(mass_rows):
        raise ValueError('Missing maternal mass or repeated sibling seed ID')
    mass = {key: (len(values), mean(values)) for key, values in weights.items()}
    positions = Counter(map(position, field))
    field_rows, counts = [], defaultdict(lambda: [0, 0, 0])
    for idx, row in enumerate(field, 2):
        key = mother_field(row)
        # Exclude all rows at any repeated grid location, including both sides
        # of conflicting assignments, without reference to seed outcomes.
        if key not in keep or (not retain_repeats and positions[position(row)] != 1):
            continue
        group = key + mass[key] + (row['Offspring_garden'], row['Offspring_treatment'])
        germ, surv = int(row['germinated_2016']), row['survival_through_2017']
        if (germ, surv) not in {(0, 'NA'), (1, '0'), (1, '1')}:
            raise ValueError(f'Unexpected outcome at field row {idx}')
        field_rows.append((idx,) + group + position(row)[1:] + (germ, surv))
        cell = counts[group]
        cell[0] += 1
        cell[1] += germ
        cell[2] += int(surv == '1')
    expected_n = 8424 if retain_repeats else 8414
    if (len(mass_rows), len(field_rows), len(counts)) != (2044, expected_n, 539):
        raise ValueError('Unexpected archival record counts')
    write(folder, 'boechera_siblings.csv',
          ['source_row'] + MOTHER + ['seed_id', 'sibling_mass_raw'], mass_rows)
    write(folder, 'boechera_field.csv', ['source_row'] + MOTHER + MASS + SITE +
          ['block', 'column', 'row', 'germinated_2016', 'survival_through_2017'], field_rows)
    write(folder, 'boechera_cells.csv', MOTHER + MASS + SITE +
          ['n_field', 'n_germinated_2016', 'n_alive_2017'],
          (group + tuple(counts[group]) for group in sorted(counts)))
    pooled = defaultdict(lambda: [0, 0, 0])
    for group, values in counts.items():
        pooled[group[:-1]] = [a+b for a, b in zip(pooled[group[:-1]], values)]
    if (len({k[2] for k in keep}) != 90 or len(pooled) != 270 or
            Counter(group[-1] for group in pooled) != {g: 90 for g in SITES.values()}):
        raise ValueError('Unexpected mother ID reuse or incomplete site coverage')
    write(folder, 'boechera_sites.csv', MOTHER + MASS + ['offspring_garden',
          'n_field', 'n_germinated_2016', 'n_alive_2017'],
          (group + tuple(pooled[group]) for group in sorted(pooled)))
    print(f'{len(mass_rows)} sibling weights, {len(mass)} mothers, '
          f'{len(field_rows)} field records, {len(counts)} observed cells')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input-dir', type=Path, help='directory containing both raw Dryad CSVs')
    parser.add_argument('--output-dir', type=Path, default=Path('.'))
    parser.add_argument('--retain-repeats', action='store_true',
                        help='keep repeated coordinates for a sensitivity check')
    args = parser.parse_args()
    args.output_dir.mkdir(exist_ok=True, parents=True)
    extract(read('ME_field_Dryad.csv', args.input_dir),
            read('ME_GC_Dryad.csv', args.input_dir), args.output_dir, args.retain_repeats)


if __name__ == '__main__':
    main()
