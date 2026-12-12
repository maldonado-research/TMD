"""Extract archived family-level field emergence percentages, with no inferred counts.

Data under CC BY 4.0, Solé-Medina et al. (2020), https://doi.org/10.5281/zenodo.3865211.
Methods, Solé-Medina et al. (2020), https://doi.org/10.1093/aobpla/plaa019.
Use Python 3 with openpyxl. Without --input, download the versioned public file.
"""
import argparse
import csv
import hashlib
from collections import Counter
from io import BytesIO
from itertools import product
from pathlib import Path
from urllib.request import urlopen

import openpyxl

URL = ('https://zenodo.org/api/records/3865211/files/'
       'Data_Sol%C3%A9-Medina%20et%20al%20AoBPlants.xlsx/content')
SHA256 = 'b66e0651d7ddf686ffa75e8be2042d3cba0d3179eba8984b1d8fae6dcc5b86b4'
SHEET = 'Emergence&Survival'
# Only the 2016 lots with maternal identity retained, see Methods. The
# pooled ES2.17 lot has a numeric entry in Family and must be excluded.
FAMILIES = {'ES2': 20, 'DE1': 15, 'LT2': 20}
FIELDS = ['source_row', 'population', 'family', 'family_id', 'garden', 'block',
          'column', 'row', 'seed_weight_raw', 'emergence_pct', 'survival_pct']


def extract(data):
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError('The workbook does not match the verified Zenodo version')
    book = openpyxl.load_workbook(BytesIO(data), read_only=True, data_only=True)
    rows = book[SHEET].values
    header = next(rows)
    if header != ('Garden', 'Block', 'Column', 'Row', 'Population', 'Family',
                  'SeedWeight (g-3)', 'EmergenceRate', 'SeedlingSurvivalRate'):
        raise ValueError(f'Unexpected workbook columns {header!r}')
    output, masses, keys = [], {}, set()
    for index, record in enumerate(rows, 2):
        garden, block, column, row, pop, family, mass, emergence, survival = record
        if pop not in FAMILIES:
            continue
        if family in (None, '', 'NA') or not (mass > 0 and 0 <= emergence <= 100):
            raise ValueError(f'Invalid family, weight or emergence in row {index}')
        # Mixed text/numeric family identifiers include both 7 and M7.
        family = str(family)
        unit = pop, family, garden, block
        if unit in keys or masses.setdefault((pop, family), mass) != mass:
            raise ValueError(f'Duplicate unit or inconsistent weight at row {index}')
        keys.add(unit)
        if survival in (None, '', 'NA'):
            survival = ''
        elif not (garden == 'Germany' and 0 <= survival <= 100):
            raise ValueError(f'Unexpected survival at row {index}')
        output.append([index, pop, family, f'{pop}_{family}', garden, block,
                       column, row, mass, emergence, survival])
    book.close()
    expected = {(p, f, g, b) for (p, f), g, b in
                product(masses, ['Germany', 'Spain'], [1, 2, 3])}
    if Counter(p for p, _ in masses) != FAMILIES or keys != expected:
        raise ValueError('Unexpected family coverage or incomplete field design')
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, help='local copy of the Zenodo workbook')
    parser.add_argument('--output', type=Path, default=Path('birch_field.csv'))
    args = parser.parse_args()
    if args.input:
        data = args.input.read_bytes()
    else:
        with urlopen(URL, timeout=60) as response:
            data = response.read()
    rows = extract(data)
    with args.output.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.writer(handle, lineterminator='\n')
        writer.writerow(FIELDS)
        writer.writerows(rows)
    print(f'Extracted {len(rows)} units across {sum(FAMILIES.values())} families')


if __name__ == '__main__':
    main()
