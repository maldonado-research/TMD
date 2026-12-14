"""Check or extract Gardner and Pérez (2025), Table 1. See README.md."""
import argparse
import csv
from io import StringIO
from itertools import product
from pathlib import Path
import re
from urllib.request import urlopen
import xml.etree.ElementTree as ET

URL = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=12638294'
DOI = '10.1093/conphys/coaf079'
OUTPUT = Path(__file__).with_name('rates.csv')


def label(e):
    return ' '.join(''.join(e.itertext()).split())


def extract(xml):
    root = ET.fromstring(xml)
    ids = {el.attrib['pub-id-type']: label(el)
           for el in root.findall('.//article-meta/article-id')}
    if ids.get('doi') != DOI or ids.get('pmcid-ver') != 'PMC12638294.1':
        raise ValueError('Review updated source and licence before continuing')
    table, = root.findall('.//table-wrap[@id="TB1"]')
    if label(table.find('label')) != 'Table 1' or 'Harperocallis flava' not in label(table.find('caption')):
        raise ValueError('Unexpected table')
    names = [label(e) for e in table.findall('./table/thead/tr/th')]
    if names[:4] != ['Temp. (°C)', 'Seed lot/collection year', 'n', 'Final germ. (%)']:
        raise ValueError('Unexpected headers')
    out = StringIO()
    w = csv.writer(out, lineterminator='\n')
    w.writerow(['year', 'source', 'setting', 'n', 'germ_pct'])
    keys = set(product((2018, 2019, 2020), ('AB', 'FT', 'RS'), ('20/10', '25/15', '30/20', '35/25')))
    setting = ''
    total = 0
    for tr in table.findall('./table/tbody/tr'):
        values = [label(el) for el in tr.findall('td')]
        temp, code, n, pct = values[:4]
        setting = temp or setting
        if len(values) != 8 or not re.fullmatch(r'(AB|FT|RS)(18|19|20)', code):
            raise ValueError('Unexpected columns or lot code')
        key = 2000 + int(code[2:]), code[:2], setting
        keys.remove(key)
        n, pct = int(n), int(pct)
        if n <= 0 or not 0 <= pct <= 100:
            raise ValueError('Out of range')
        total += n
        w.writerow([*key, n, pct])
    if keys or total != 3758:
        raise ValueError('Missing cells or sample size changed')
    return out.getvalue().encode('utf-8')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--xml', type=Path, help='Local copy of NCBI PMC EFetch XML')
    ap.add_argument('--write', action='store_true', help='Replace the derived CSV')
    args = ap.parse_args()
    if args.xml:
        data = args.xml.read_bytes()
    else:
        with urlopen(URL, timeout=60) as r:
            data = r.read()
    csv_bytes = extract(data)
    if args.write:
        OUTPUT.write_bytes(csv_bytes)
    elif OUTPUT.read_bytes() != csv_bytes:
        raise ValueError('rates.csv differs from the extracted table')
    print('Verified 36 published percentages and sample sizes, 3,758 seeds.')
