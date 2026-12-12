"""Forecast Roles site-specific total fitness using Weng private SNM counts."""
import argparse
import csv
import hashlib
import json
import sys
from math import fsum
from pathlib import Path
from statistics import fmean

FIELD_SHA = "cde83e8fd1132bf60e90e5ae8bc61fc743e0e7640b4978433a701b73bfabd107"
WENG_SHA = "4b3ddd65aee80114aec18d95cbd49d0df35b4e1326c1e76a3b215463395ea218"
CLASSES = ("C>A", "C>G", "C>T", "T>A", "T>C", "T>G")
SEEDS = 140


def read(name, digest):
    path = Path(__file__).with_name(name)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Data checksum mismatch in {name}")
    data = {}
    with path.open() as src:
        for row in csv.DictReader(src, delimiter="\t"):
            key = int(row.pop("line"))
            if key in data:
                raise ValueError(f"Duplicate line {key} in {name}")
            data[key] = {k: int(v) for k, v in row.items()}
    return data


def private(w):
    return sum(w[k] for k in CLASSES)


def predict(test_x, train):
    """Two training-only predictions. Rates are rescaled to counts per 100 Mb."""
    xbar = fmean(x for x, y in train)
    ybar = fmean(y for x, y in train)
    slope = (fsum((x-xbar)*(y-ybar) for x, y in train)
             / fsum((x-xbar)**2 for x, y in train))
    return ybar, ybar + slope*(test_x-xbar)


def score(lines, site, field, weng, fill=None):
    points = []
    for i in lines:
        x = 1e8 * private(weng[i]) / weng[i]["accessible_sites"]
        n, t = field[i][site+"_observed"], field[i][site+"_fruits"]
        y = t/n if fill is None else (t + fill*(SEEDS-n))/SEEDS
        points.append((x, y))
    records = []
    for k, i in enumerate(lines):
        x, y = points[k]
        reference, linear = predict(x, points[:k] + points[k+1:])
        gain = (reference-y)**2 - (linear-y)**2
        records.append(dict(line=i, private_snms=private(weng[i]),
                            accessible_sites=weng[i]["accessible_sites"],
                            observed=field[i][site+"_observed"],
                            fruits=field[i][site+"_fruits"], target=y,
                            reference=reference, linear=linear, gain=gain))
    summary = dict(reference_mse=fmean((r["reference"]-r["target"])**2 for r in records),
                   linear_mse=fmean((r["linear"]-r["target"])**2 for r in records),
                   gain=fmean(r["gain"] for r in records),
                   improved=sum(r["gain"] > 0 for r in records))
    return summary, records


def analyse():
    w = read("line_counts.tsv", WENG_SHA)
    f = read("field_counts.tsv", FIELD_SHA)
    primary = {i for i in w if w[i]["table_s1_starred"]}
    strict = {i for i in primary if not w[i]["named_in_shared_csv"]}
    cohorts = {"primary": primary, "all_matched": set(w),
               "exploratory_no_named_shared": strict}
    result = dict(weng_lines=len(w), field_ma_lines=len(f),
                  only_field=sorted(f.keys()-w.keys()), only_weng=sorted(w.keys()-f.keys()),
                  all_ma_site_totals={k: sum(r[k] for r in f.values())
                                      for k in next(iter(f.values()))}, cohorts={})
    forecasts = []
    for name, roster in cohorts.items():
        lines = sorted(roster.intersection(f))
        report = dict(weng_eligible=len(roster), matched=len(lines), lines=lines,
                      planted_per_site=SEEDS*len(lines),
                      michigan_missing=sum(SEEDS-f[i]["mi_observed"] for i in lines))
        for site, label in [("mi", "Michigan"), ("va", "Virginia")]:
            report[label], records = score(lines, site, f, w)
            forecasts.extend(dict(cohort=name, site=label, **r) for r in records)
        report["exploratory_michigan_fruits_per_missing_plant"] = {
            n: score(lines, "mi", f, w, n)[0] for n in (0, 7, 14, 100)}
        result["cohorts"][name] = report
    return result, forecasts


def rounded(item):
    if isinstance(item, float):
        return round(item, 12)
    if isinstance(item, dict):
        return {k: rounded(v) for k, v in item.items()}
    return item


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--forecasts", action="store_true")
    args = parser.parse_args()
    result, forecasts = analyse()
    if args.forecasts:
        writer = csv.DictWriter(sys.stdout, fieldnames=forecasts[0], delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(map(rounded, forecasts))
    else:
        print(json.dumps(rounded(result), indent=2))
