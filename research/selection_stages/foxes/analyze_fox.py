"""Retrospective validation on anonymous arctic fox aggregate data. Python 3.10+."""
from pathlib import Path
from itertools import product
from math import fsum, sqrt
import argparse
import csv
import hashlib

ROOT = Path(__file__).resolve().parent
INPUT_SHA256 = '42af30a81d3fcd46f7cb9e787a1af94665c503eccaa0e51844b04518fa787694'
HET, LOF, SYN = 'het_kb', 'lof_hom', 'syn_hom'


def samples(path):
    if hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest() != INPUT_SHA256:
        raise ValueError('Input does not match the verified export')
    with path.open(newline='', encoding='utf-8') as stream:
        rows = list(csv.DictReader(stream))
    focal = [r for r in rows if r['group'] == 'focal' and r['survival'] != '']
    adults = [r for r in focal if r['survival'] == '1']
    pooled = [r for r in rows if r['lrs'] != '']
    if (len(rows), len(focal), len(adults), len(pooled)) != (37, 28, 14, 18):
        raise ValueError('Unexpected denominator')
    if any(r['survival'] != '1' for r in pooled) or not all(r in pooled for r in adults):
        raise ValueError('Ambiguous reproductive endpoint')
    for r in focal:
        # Only assigned juvenile nonsurvivors receive a structural zero.
        r['from_tagging'] = '0' if r['survival'] == '0' else r['lrs']
    return [('focal_tagged', 'from_tagging', focal),
            ('focal_survival', 'survival', focal),
            ('focal_adults', 'lrs', adults),
            ('pooled_adults', 'lrs', pooled)]


def dot(a, b):
    return fsum(x*y for x, y in zip(a, b, strict=True))


def center(values):
    mu = fsum(values) / len(values)
    return mu, [v - mu for v in values]


def predict(train, test, outcome, features):
    """OLS intercept and up to two slopes, fit on training rows only."""
    mu, dy = center([float(r[outcome]) for r in train])
    if not features:
        return mu
    xbar, x = center([float(r[features[0]]) for r in train])
    xx, xy = dot(x, x), dot(x, dy)
    pred = mu + (float(test[features[0]]) - xbar) * xy / xx
    if len(features) == 2:
        # Residualize the second predictor against the first.
        zbar, z = center([float(r[features[1]]) for r in train])
        slope = dot(x, z) / xx
        u = [zi - slope * xi for xi, zi in zip(x, z, strict=True)]
        test_u = float(test[features[1]]) - zbar - slope * (float(test[features[0]]) - xbar)
        pred += test_u * dot(u, dy) / dot(u, u)
    return pred


def evaluate(rows, outcome, features):
    records = []
    for i, test in enumerate(rows):
        train = rows[:i] + rows[i+1:]
        value = int(test[outcome])
        raw = predict(train, test, outcome, features)
        pred = max(0., raw)
        if outcome == 'survival':
            pred = min(1., pred)
        records.append(dict(held_out=test['id'], observed=value, raw=raw,
                            prediction=pred, squared_error=(value - pred)**2,
                            absolute_error=abs(value - pred)))
    mse = fsum(r['squared_error'] for r in records) / len(rows)
    mae = fsum(r['absolute_error'] for r in records) / len(rows)
    return records, dict(mse=mse, rmse=sqrt(mse), mae=mae)


def tie_checks():
    """Try every Syn placement within each pair of equal displayed H in Figure S2."""
    records = []
    for swap_141, swap_181 in product((0, 1), repeat=2):
        sets = samples(ROOT / 'fox.csv')
        tagged = sets[0][2]
        # Adults share the original tagged rows, including both members of each tie
        # before survival is used for subsetting.
        for use, value in [(swap_141, '1.41'), (swap_181, '1.81')]:
            if use:
                first, second = [r for r in tagged if r[HET] == value]
                first[SYN], second[SYN] = second[SYN], first[SYN]
        for sample, outcome, rows in sets:
            if sample == 'pooled_adults':
                continue
            for name, base in [('mean', ()), ('H', (HET,))]:
                m = evaluate(rows, outcome, base + (SYN,))[1]['mse']
                b = evaluate(rows, outcome, base)[1]['mse']
                records.append(dict(swap_141=swap_141, swap_181=swap_181, sample=sample,
                                    baseline=name, gain=1 - m / b))
    return records


def run():
    summary, folds, sensitivity = [], [], []
    for sample, outcome, rows in samples(ROOT / 'fox.csv'):
        models = {'mean': (), 'LoF': (LOF,), 'H': (HET,), 'H+LoF': (HET, LOF)}
        if sample != 'pooled_adults':
            models.update(Syn=(SYN,))
            models['H+Syn'] = (HET, SYN)
        results = {}
        for name, features in models.items():
            records, loss = evaluate(rows, outcome, features)
            results[name] = loss
            folds.extend(dict(sample=sample, model=name, **record) for record in records)
        # Removing one animal means refitting all models in every remaining fold.
        deleted = {}
        for i, removed in enumerate(rows):
            sub = rows[:i] + rows[i+1:]
            deleted[removed['id']] = {k: evaluate(sub, outcome, v)[1]['mse']
                                      for k, v in models.items()}
        for name, loss in results.items():
            if name == 'mean':
                continue
            base = 'H' if '+' in name else 'mean'
            b = results[base]
            gain = 1 - loss['mse'] / b['mse']
            gains = []
            for rid, subset in deleted.items():
                g = 1 - subset[name] / subset[base]
                gains.append(g)
                sensitivity.append(dict(sample=sample, model=name, baseline=base,
                                        removed=rid, n=len(rows)-1, mse=subset[name],
                                        baseline_mse=subset[base], gain=g))
            summary.append(dict(sample=sample, n=len(rows), model=name, baseline=base,
                                **loss, baseline_mse=b['mse'], baseline_rmse=b['rmse'],
                                baseline_mae=b['mae'], gain=gain, drop_min=min(gains),
                                drop_max=max(gains), drop_positive=sum(g > 0 for g in gains)))
    return {'summary.csv': summary, 'folds.csv': folds, 'deletions.csv': sensitivity,
            'syn_ties.csv': tie_checks()}


def encode(records):
    import io
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(records[0]), lineterminator='\n')
    writer.writeheader()
    for record in records:
        writer.writerow({k: format(v, '.10g') if isinstance(v, float) else v
                         for k, v in record.items()})
    return buf.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='regenerate the bundled CSV outputs')
    args = parser.parse_args()
    for filename, rows in run().items():
        content = encode(rows)
        path = ROOT / filename
        if args.write:
            path.write_text(content, encoding='utf-8', newline='')
        elif path.read_text(encoding='utf-8') != content:
            raise SystemExit(f'Difference in {filename}')
        print('Wrote' if args.write else 'Verified', filename, len(rows), 'rows')


if __name__ == '__main__':
    main()
