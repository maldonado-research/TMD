"""Validate and select fields from Sánchez Vilas et al. (2026), Figshare v2."""
import argparse
from collections import Counter
import csv
from decimal import Decimal
from hashlib import sha256
from io import BytesIO, StringIO
from itertools import product
from pathlib import Path
import re
from urllib.request import urlopen
import xml.etree.ElementTree as ET
from zipfile import ZipFile

URL = 'https://ndownloader.figshare.com/files/62971528'
SHA = '56d22710caaed5be92852189d134bf8b96bab6eaf6fe09f42e51a080bf3126e8'
OUTPUT = Path(__file__).with_name('seeds.csv')
YEARS = (2010, 2013, 2016, 2017, 2018, 2020, 2021)


def require(condition, problem):
    if not condition:
        raise ValueError(problem)


def sheet(z, index, labels):
    """Read string and numeric cells including cached formula results."""
    xml = ET.fromstring(z.read(f'xl/worksheets/sheet{index}.xml'))
    rows = []
    for row in xml.findall('./{*}sheetData/{*}row'):
        cells = {}
        for cell in row.findall('{*}c'):
            v = cell.findtext('{*}v', '')
            if v:
                col = re.sub('[0-9]', '', cell.get('r'))
                cells[col] = labels[int(v)] if cell.get('t') == 's' else v
        if cells:
            rows.append(cells)
    headers = rows[0]
    by_id = {int(row['A']): row for row in rows[1:]}
    require(len(rows) - 1 == len(by_id) == 2800, 'Missing or duplicated seed ID')
    return headers, by_id


def extract(data):
    require(sha256(data).hexdigest() == SHA, 'Check the source file version')
    with ZipFile(BytesIO(data)) as z:
        sheets = ET.fromstring(z.read('xl/workbook.xml')).findall('.//{*}sheet')
        require([s.get('name') for s in sheets[:2]] == ['GerminationOriginal', 'GerminationClima'],
                'Wrong sheets')
        labels = [''.join(s.itertext()) for s in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        names, original = sheet(z, 1, labels)
        cols, clim = sheet(z, 2, labels)
    require([names[k] for k in 'ABCDEF'] == ['Sem', 'Pob', 'Año', 'Suelo', 'tray', 'SeedMass_mg'],
            'Unexpected original data columns')
    require([cols[k] for k in [*'ABCDEF', 'AU', 'AV']] ==
            ['Sem', 'pop', 'year', 'soil', 'tray', 'SeedMass_mg', 'Status', 'Days'],
            'Unexpected outcome columns')
    checks = {k: int(v) for k, v in cols.items() if v.isdigit()}
    require(len(checks) == len(set(checks.values())) == 40 and min(checks.values()) == 10
            and max(checks.values()) == 75, 'Invalid observation schedule')
    out = StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['seed', 'source', 'year', 'soil', 'tray', 'mass_mg', 'status', 'days'])
    counts, totals, trays = Counter(), Counter(), {}
    for seed, row in sorted(clim.items()):
        require(all(row[c] == original[seed][c] for c in 'ABCDEF'), 'Seed linkage failed')
        source, year, soil, tray = [int(row[c]) for c in 'BCDE']
        counts[source, year, tray] += 1
        require(trays.setdefault(tray, soil) == soil, 'Conflicting substrate information')
        mass = Decimal(row['F'])
        mass_mg = mass.quantize(Decimal('0.01'))
        require(mass_mg > 0 and abs(mass - mass_mg) < Decimal('1e-12'), 'Unexpected mass')
        status, days = int(row['AU']), int(row['AV'])
        require(all(int(row[k]) == (day >= days) for k, day in checks.items()),
                'Observation columns disagree with recorded days')
        require((status == 1 and days in checks.values()) or (status == 0 and days == 76),
                'Inconsistent recorded event')
        totals[year] += status
        writer.writerow([seed, source, year, soil, tray, mass_mg, status, days])
    require(counts == {key: 2 for key in product(range(1, 6), YEARS, range(1, 41))},
            'Unexpected tray composition')
    for split in (lambda t: t % 2 == 0, lambda t: t <= 20):
        require(Counter((split(t), s) for t, s in trays.items()) ==
                {key: 10 for key in product([True, False], [1, 2])}, 'Unexpected substrate balance')
    require([totals[y] for y in YEARS] == [0, 3, 97, 86, 147, 188, 212],
            'Unexpected germination counts')
    return out.getvalue().encode('utf-8')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--xlsx', type=Path, help='Local copy of IberodesGerminationData_AoBPlants.xlsx')
    ap.add_argument('--write', action='store_true', help='Replace the derived CSV')
    args = ap.parse_args()
    if args.xlsx:
        data = args.xlsx.read_bytes()
    else:
        with urlopen(URL, timeout=60) as r:
            data = r.read()
    csv_bytes = extract(data)
    if args.write:
        OUTPUT.write_bytes(csv_bytes)
    elif OUTPUT.read_bytes() != csv_bytes:
        raise ValueError('seeds.csv differs from the extracted table')
    print('Verified 2,800 linked seeds, 733 germinations and 112,000 observation entries.')
