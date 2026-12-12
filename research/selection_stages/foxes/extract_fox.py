"""Extract anonymous aggregate rows from Hasselgren et al., Nat Commun (2024), Fig. 1 & S2.
Usage: python extract_fox.py source.xlsx fox.csv
No raw data, identifiers or localities are exported. See README.md.
"""
import csv
import hashlib
from pathlib import Path
import sys

from xml.etree import ElementTree as ET
from zipfile import ZipFile

SOURCE = 'https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-024-52741-4/MediaObjects/41467_2024_52741_MOESM4_ESM.xlsx'
SOURCE_SHA256 = 'ec1ceb562cb1cfe122b14bc0be3f030300294d7c230a2ca156c8687f17220c54'
FIELDS = 'id group sex phase ancestry het_kb lof_hom missense_hom syn_hom survival age lrs litter_size'.split()


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def extract(path):
    """Read only the specified panels in the checksum-pinned Excel file."""
    with ZipFile(path) as book:
        strings = [''.join(t.text or '' for t in item.iterfind('.//{*}t'))
                   for item in ET.fromstring(book.read('xl/sharedStrings.xml'))]
        targets = {r.get('Id'): 'xl/' + r.get('Target')
                   for r in ET.fromstring(book.read('xl/_rels/workbook.xml.rels'))}
        sheets = ET.fromstring(book.read('xl/workbook.xml')).findall('.//{*}sheet')
        rel_id = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
        paths = {s.get('name'): targets[s.get(rel_id)] for s in sheets}
        panels = {key: book.read(paths['fig ' + key])
                  for key in ['1' + c for c in 'abcdefghijkl'] + ['s2a', 's2b', 's2c']}

    def panel(key):
        rows = []
        for row in ET.fromstring(panels[key]).iterfind('.//{*}row'):
            data = {}
            for cell in row.iterfind('{*}c'):
                value = cell.findtext('{*}v')
                if value is not None:
                    data[cell.get('r')[0]] = strings[int(value)] if cell.get('t') == 's' else value
            if data.get('B'):
                rows.append(tuple(data.get(k) for k in 'BCDEFGH'))
        check([r[0] for r in rows] == [f'Data {i+1}' for i in range(len(rows))], key)
        return rows

    source = {}
    # S2a/b/c report, in order, synonymous, missense and LoF homozygosity
    # versus heterozygosity in the focal subpopulation.
    for syn, mis, lof in zip(*[panel('s2' + c) for c in 'abc'], strict=True):
        check(syn[:2] == mis[:2] == lof[:2], 'S2 order or heterozygosity mismatch')
        key = (lof[2], mis[2])
        check(key not in source, 'S2 duplicate pair')
        source[key] = dict(group='focal', het_kb=lof[1], lof_hom=lof[2],
                           missense_hom=mis[2], syn_hom=syn[2])
    check(len(source) == 30, 'S2 size')
    populations = {}
    for trait, keys, n in [('survival', 'dhl', 35), ('age', 'bfj', 21),
                           ('lrs', 'aei', 18), ('litter_size', 'cgk', 18)]:
        seen = set()
        for a, b, c in zip(*[panel('1' + i) for i in keys], strict=True):
            check(a[0] == b[0] == c[0] and a[2:7] == b[2:7] == c[2:7], f'{trait} panel mismatch')
            _, lof, y, ancestry, pop, sex, phase = a[:7]
            key = (lof, b[1])
            check(key not in seen, f'{trait} duplicate pair')
            seen.add(key)
            if key not in source:
                check(trait == 'survival', f'{trait} unmatched pair')
                source[key] = dict(group='secondary', het_kb=c[1], lof_hom=lof, missense_hom=b[1])
            row = source[key]
            check(row['het_kb'] == c[1], 'heterozygosity mismatch')
            populations.setdefault(pop, row['group'])
            check(populations[pop] == row['group'], 'population mismatch')
            for label, value in [('sex', sex), ('phase', phase), ('ancestry', ancestry)]:
                check(row.setdefault(label, value) == value, f'inconsistent {label}')
            row[trait] = y if trait == 'litter_size' else int(y)
        check(len(seen) == n, f'{trait} n')
    check(len(populations) == 2 and set(populations.values()) == {'focal', 'secondary'}, 'population')
    check(len(source) == 37, 'union size')
    for feature in ('lof_hom', 'missense_hom'):
        check(len(set(row[feature] for row in source.values())) == 37, feature)
    for i, row in enumerate(source.values(), 1):
        row['id'] = f'F{i:02d}'
        check(('age' in row) == (row.get('survival') == 1), 'survivor mismatch')
        check(('lrs' in row) == ('litter_size' in row), 'reproductive sample mismatch')
        if 'lrs' in row:
            check(row.get('survival') == 1, 'reproductive data without survival')
        if row['group'] == 'focal':
            check(('lrs' in row) == ('age' in row), 'focal LRS missing')
        else:
            check(row.get('survival') == 1, 'secondary survival')
    return list(source.values())


def main():
    if len(sys.argv) != 3:
        raise SystemExit('Usage: python extract_fox.py source.xlsx fox.csv')
    path = Path(sys.argv[1])
    check(hashlib.sha256(path.read_bytes()).hexdigest() == SOURCE_SHA256, 'unrecognized source file')
    rows = extract(path)
    with open(sys.argv[2], 'w', encoding='utf-8', newline='') as out:
        writer = csv.DictWriter(out, FIELDS, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    main()
