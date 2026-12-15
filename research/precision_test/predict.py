"""Make and check locked predictions. Reads only reference observations and availability."""
import csv
from collections import defaultdict
from io import StringIO
from itertools import permutations
from pathlib import Path
import statistics as st
import sys

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def table(name, rows, write):
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    txt = buf.getvalue().encode()
    path = ROOT / name
    if write:
        path.write_bytes(txt)
    elif path.read_bytes() != txt:
        raise ValueError(f'Replay differs in {name}')
    print(name, len(rows), 'rows')


def blocks(name):
    beech = name.startswith('beech')
    cells = defaultdict(dict)
    for row in read('data/' + name + '.csv'):
        site, year, s = row['site'], int(row['year']), row['origin']
        crop = row.get('crop', 'beech')
        for b in ([int(row['block'])] if beech else [1, 2, 3]):
            d = cells[crop, site, year, b]
            assert s not in d
            if beech:
                d[s] = float(row['mean']), float(row['variance']), int(row['n'])
            else:
                d[s] = float(row[f'block{b}']), 0., 1
    return cells


def choose(crop, site, year, r, h):
    return dict(crop=crop, site=site, year=year, r=r, h=h,
                choose='match' if h > .25 else 'pair', weight=max(0., min(1., (1+h)/2)))


def forecast():
    result, history = [], []
    late = {r['site']: int(r['late']) for r in read('data/trials.csv') if r['late']}
    for (crop, site, early, b), g in sorted(blocks('beech_reference').items()):
        assert b == 1 and early < late[site]
        s2 = st.mean(v for m, v, n in g.values())
        v0 = st.variance(m for m, v, n in g.values()) - st.mean(v/n for m, v, n in g.values())
        for r in range(1, 7):
            p = 2*(v0 + s2/r)
            result.append(choose(crop, site, late[site], r, 2*v0/p if p else 0.))
    refs = blocks('crop_reference')
    ratios = defaultdict(list)
    for crop, site, year, b in sorted(refs):
        if b != 1:
            continue
        assert year <= 2015
        matrix = [[refs[crop, site, year, i][s][0] for s in sorted(refs[crop, site, year, b])]
                  for i in [1, 2, 3]]
        c = 2*st.mean(st.covariance(x, y) for x, y in permutations(matrix, 2))
        p = 2*st.mean(map(st.variance, matrix))
        if p:
            ratios[crop, site].append(c/p)
        history.append(dict(crop=crop, site=site, year=year, n=len(matrix[0]), C=c, P=p,
                            h=c/p if p else ''))
    for row in read('data/panels.csv'):
        if row['role'] == 'test':
            crop, site, year = row['crop'], row['site'], int(row['year'])
            assert year > 2015 and int(row['training_years']) >= 2
            h = st.mean(ratios[crop, site] or [0.])
            result.append(choose(crop, site, year, 1, h))
    return result, history


if __name__ == '__main__':
    predictions, training = forecast()
    table('predictions.csv', predictions, '--write' in sys.argv)
    table('training.csv', training, '--write' in sys.argv)
