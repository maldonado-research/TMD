"""Rebuild scarlet monkeyflower family records from Vtipil & Sheth (Dryad)."""
import argparse
import csv
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

URL = ('https://zenodo.org/api/records/4450771/files/'
       'cardinalis_phenology_Ecol_and_Evol.zip/content')
SHA256 = '31bcddd033d8f0dbe86b211e1579710a1358c0546d350b6b0e9039f7f4709fb9'
PREFIX = 'cardinalis_phenology_Ecol_and_Evol/Data/'
# Published Table A1. Each tuple gives families, germinated families and seeds germinated.
TABLE = {
    ('N1', 2010): (57, 48, 121), ('N1', 2017): (163, 158, 434),
    ('N2', 2010): (103, 92, 235), ('N2', 2017): (176, 176, 487),
    ('C1', 2010): (204, 168, 418), ('C1', 2017): (200, 196, 527),
    ('C2', 2010): (58, 54, 152), ('C2', 2017): (81, 67, 180),
    ('S1', 2010): (216, 195, 547), ('S1', 2017): (186, 153, 395),
    ('S2', 2010): (206, 195, 535), ('S2', 2017): (115, 107, 282),
}


def extract(data):
    if sha256(data).hexdigest() != SHA256:
        raise ValueError('Unexpected source ZIP digest')
    with ZipFile(BytesIO(data)) as z:
        def records(name, key):
            rows = csv.DictReader(StringIO(z.read(PREFIX+name+'.csv').decode('utf-8-sig')))
            by_key = {}
            for row in rows:
                assert row[key] and row[key] not in by_key
                by_key[row[key]] = row
            assert len(by_key) == 1765
            return by_key
        pots = records('Trays_May2018', 'Plant_ID')
        markers = records('Germination_toothpick_codes', 'Tray_Position')
        phenotypes = records('cardinalis_resurrection_phenology_data', 'Plant_ID')
    assert pots.keys() == phenotypes.keys()
    rows = []
    for family, pot in sorted(pots.items()):
        trait = phenotypes[family]
        assert all(pot[key] == trait[key] for key in
                   ['Population', 'Region', 'Year', 'Site_code_or_collector', 'ID'])
        tray, cell = int(pot['randomized_tray']), pot['cellID']
        germ = markers.pop(f'{tray} - {cell}')
        emerged = [int(bool(germ[f'T{i}'].strip())) for i in range(1, 5)]
        assert emerged == sorted(emerged, reverse=True)
        mass = [trait[k] for k in ['seed_count', 'mass', 'avg_seed_mass']]
        if mass[-1] == 'NA':
            assert mass == ['NA']*3
            mass = ['', '', '']
        else:
            n, total, mean = mass
            assert 14 <= int(n) <= 23 and float(mean) > 0
            assert abs(float(total)/int(n)-float(mean)) < 5e-9
        rows.append(dict(family=family, population=pot['Population'], region=pot['Region'],
                         year=int(pot['Year']), tray=tray, cell=cell, bench=trait['old_bench'],
                         seeds=3, germinated=sum(emerged[:3]), fourth=emerged[3],
                         number_weighed=mass[0], mass_ug=mass[1], mean_mass_ug=mass[2]))
    assert not markers
    assert sum(r['fourth'] for r in rows) == 46
    assert {r['tray'] for r in rows} == set(range(1, 57))
    weighed = [r for r in rows if r['number_weighed']]
    assert len(weighed) == 350 and sum(int(r['number_weighed']) for r in weighed) == 7043
    assert all(r['germinated'] for r in weighed)
    for key, expected in TABLE.items():
        group = [r for r in rows if (r['population'], r['year']) == key]
        assert (len(group), sum(r['germinated'] > 0 for r in group),
                sum(r['germinated'] for r in group)) == expected
        assert 28 <= sum(bool(r['mean_mass_ug']) for r in group) <= 30
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, help='Local copy of the original ZIP')
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('families.csv'))
    args = parser.parse_args()
    if args.input:
        data = args.input.read_bytes()
    else:
        with urlopen(URL, timeout=90) as response:
            data = response.read()
    rows = extract(data)
    with args.output.open('w', encoding='utf-8', newline='') as out:
        writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(f'Wrote {len(rows)} families. All 12 cohort totals agree with Table A1.')
