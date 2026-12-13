"""Restrict recorded appearances to the 90 matched field mothers (Wadgymar et al., CC0)."""
from collections import Counter
import csv
from pathlib import Path
import argparse
from extract_batches import field_key, load, position

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input-dir', type=Path)
    p.add_argument('--output', type=Path, default=Path('dates.csv'))
    args = p.parse_args()
    raw = load('ME_field_Dryad.csv', args.input_dir)
    counts = Counter(map(position, raw))
    with Path(__file__).with_name('batches.csv').open() as stream:
        keys = {tuple(list(r.values())[:5]) for r in csv.DictReader(stream)
                if r['maternal_garden'] != 'GH'}
    rows = []
    for i,r in enumerate(raw,2):
        key = field_key(r)
        if key not in keys or counts[position(r)] != 1:
            continue
        ok = int(r['germinated_2016'])
        # A recorded date on a failure row is not a germination.
        day = r['germination_time (ordinal date)']
        rows.append([i,key[2],r['Offspring_garden'],r['block'],ok,
                     int(day) if ok and day != 'NA' else ''])
    assert len(keys) == 90 and len(rows) == 8414 and sum(x[4] for x in rows) == 1527
    with args.output.open('w', newline='') as stream:
        writer = csv.writer(stream,lineterminator='\n')
        writer.writerow(['source_row','mother','site','block','germinated','day'])
        writer.writerows(rows)
