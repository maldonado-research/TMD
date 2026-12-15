"""Optional rebuild from three public downloads. Usage in SOURCES.md and README.md."""
import argparse
import csv
from collections import Counter, defaultdict
import hashlib
import math
from pathlib import Path
import sqlite3
import statistics

FILES = {
    'Fsylvatica.csv': 'a844d995740cf3e7a40bbb9d37df8ccffd4ef59fd39bb8685dd8b0421508bb42',
    'George_et_al_2019.csv': 'd1ea0cfe9ef60b00eb874570c9a579a90eaee544cdfaa13fc15820afc3153d70',
    'ITAB_Soybean-2003_2022_zenodo_2025_06_19.sqlite': '0a725c90442a880ac26401429934cd326195c6a85c881ad44a758afce373f6d4',
}
BLOCKS = (1, 2, 3)
YEARS = range(1995, 2009)


def write(folder, name, header, data):
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / name).open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(header.split())
        writer.writerows(data)


def value(x, counts):
    if x is None or x in ('NA', '', 'NaN', '#VALUE!'):
        counts['missing'] += 1
        return None
    y = float(x)
    if not math.isfinite(y):
        counts['nonfinite'] += 1
        return None
    counts['positive' if y > 0 else 'zero' if y == 0 else 'negative'] += 1
    return y


def beech(path, train, held):
    data, trials, ids, counts = defaultdict(list), set(), set(), Counter()
    with path.open(encoding='latin-1', newline='') as f:
        for row in csv.DictReader(f):
            t, s, b, rid = (row[k] for k in ('Trial', 'ID_ProvCode', 'Block', 'ID'))
            assert rid and rid not in ids and s not in ('', 'NA')
            trials.add(t)
            ids.add(rid)
            if b not in ('1', '2', '3'):
                counts['other_block_rows'] += 1
                continue
            for yr in YEARS:
                v = value(row[f'H{yr%100:02d}cm'], counts)
                if v is not None and v > 0:
                    data[t, yr, int(b), s].append(v)
    print('Beech', len(ids), 'records', dict(counts))
    eligible = defaultdict(set)
    for (t, y, b, s), xs in data.items():
        if len(xs) >= 18:
            eligible[t, y, b].add(s)
    masks, reference, evaluation = [], [], []
    for t in sorted(trials):
        candidates = []
        for late in reversed(YEARS):
            for early in range(1995, late):
                roster = eligible[t, early, 1] & eligible[t, late, 2] & eligible[t, late, 3]
                candidates.append((early, late, roster))
        nmax = max(len(z) for _, _, z in candidates)
        if nmax < 10:
            masks.append([t, nmax, '', '', 0, 0, 0, 0])
            continue
        e, l, roster = next(c for c in candidates if len(c[2]) >= 10)
        sizes = []
        for b in BLOCKS:
            year = e if b == 1 else l
            sizes.append(sum(len(data[t, year, b, s]) for s in roster))
            for s in sorted(roster):
                xs = data[t, year, b, s]
                out = reference if b == 1 else evaluation
                out.append([t, year, b, s, len(xs), statistics.mean(xs), statistics.variance(xs)])
        masks.append([t, nmax, e, l, len(roster), *sizes])
    write(train, 'trials.csv', 'site max_shared early late origins block1 block2 block3', masks)
    for dest, rows, name in [(train, reference, 'reference'), (held, evaluation, 'test')]:
        write(dest, f'beech_{name}.csv', 'site year block origin n mean variance', rows)


def yield_rows(wheat, soy):
    with wheat.open(newline='') as f:
        for r in csv.DictReader(f):
            yield ('wheat', r['LOCATION'], int(r['YEAR']), r['Entry_Number'],
                   int(r['BLOCK']), r['YIELD'])
    cn = sqlite3.connect(soy.absolute().as_uri() + '?mode=ro&immutable=1', uri=True)
    try:
        for t, y, s, b, x in cn.execute("""
            SELECT fk_treatment_id, year, fk_variety_id, block, yield_biomass
            FROM harvest_tbl JOIN spatial_design_tbl
            ON fk_spatial_design_id = pk_spatial_design_id
        """):
            yield 'soybean', t, int(y), s, int(b), x
    finally:
        cn.close()


def crops(wheat, soy, train, held):
    counts, raw = defaultdict(Counter), defaultdict(list)
    for crop, t, y, s, b, x in yield_rows(wheat, soy):
        assert t and s and s != 'NA'
        counts[crop]['rows'] += 1
        if b in BLOCKS:
            raw[crop, t, y, s, b].append(value(x, counts[crop]))
        else:
            counts[crop]['other_block'] += 1
    groups = defaultdict(dict)
    for (crop, t, y, s, b), xs in raw.items():
        cells = groups[crop, t, y, s]
        if len(xs) == 1 and xs[0] is not None and xs[0] >= 0:
            cells[b] = xs[0]
        if len(xs) > 1:
            counts[crop]['duplicates'] += 1
    for crop in counts:
        print(crop, dict(counts[crop]))
    panels, possible = defaultdict(list), Counter()
    for (crop, t, y, s), entries in sorted(groups.items()):
        key = crop, t, y
        possible[key] += 1
        if len(entries) == 3:
            panels[key].append([crop, t, y, s, *[entries[b] for b in BLOCKS]])
    years = Counter((crop, t) for (crop, t, y), g in panels.items() if y <= 2015 and len(g) >= 5)
    reference, evaluation, masks = [], [], []
    for key, total in sorted(possible.items()):
        crop, t, y = key
        g = panels[key]
        status = 'incomplete'
        if len(g) >= 5:
            if y <= 2015:
                reference.extend(g)
                status = 'reference'
            elif years[crop, t] >= 2:
                evaluation.extend(g)
                status = 'test'
            else:
                status = 'short_history'
        masks.append([*key, total, len(g), years[crop, t], status])
    write(train, 'panels.csv', 'crop site year entries complete training_years role', masks)
    for dest, rows, name in [(train, reference, 'reference'), (held, evaluation, 'test')]:
        write(dest, f'crop_{name}.csv', 'crop site year origin block1 block2 block3', rows)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for folder in ('raw', 'reference', 'test'):
        p.add_argument(folder, type=Path)
    a = p.parse_args()
    for name, expected in FILES.items():
        with (a.raw / name).open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != expected:
                raise ValueError('Different source file: ' + name)
    trees, wheat, soy = [a.raw / name for name in FILES]
    beech(trees, a.reference, a.test)
    crops(wheat, soy, a.reference, a.test)
