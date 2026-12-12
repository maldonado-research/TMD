"""Independent regression check via deleted residuals and high-precision arithmetic."""
import csv
import json
from decimal import Decimal as D, localcontext
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def table(name):
    with (ROOT / name).open() as source:
        return list(csv.DictReader(source, delimiter="\t"))


def check_close(actual, expected):
    if abs(actual - D(str(expected))) > D("1e-10"):
        raise ValueError(f"{actual} vs {expected}")


def check():
    f = {r["line"]: r for r in table("field_counts.tsv")}
    w = {r["line"]: r for r in table("line_counts.tsv")}
    results = json.loads((ROOT / "results.json").read_text())
    predictions = table("forecasts.tsv")
    folds = {(r["cohort"], r["site"], r["line"]): r for r in predictions}
    if len(folds) != len(predictions) or len(folds) != 168:
        raise ValueError("Wrong size or duplicate forecasts")
    all_lines = f.keys() & w.keys()
    primary = {i for i in all_lines if w[i]["table_s1_starred"] == "1"}
    strict = {i for i in primary if w[i]["named_in_shared_csv"] == "0"}
    if (len(f), len(w), len(all_lines), len(primary), len(strict)) != (50, 107, 46, 20, 18):
        raise ValueError("Mismatch in line overlap")
    for cohort, lines in [("primary", primary), ("all_matched", all_lines),
                          ("exploratory_no_named_shared", strict)]:
        report = results["cohorts"][cohort]
        ids = sorted(lines, key=int)
        n = len(ids)
        if list(map(int, ids)) != report["lines"]:
            raise ValueError("Line labels disagree")
        x = [sum(D(v) for k, v in w[i].items() if ">" in k)/D(w[i]["accessible_sites"])
             for i in ids]
        dx = [v-sum(x)/n for v in x]
        ssx = sum(v*v for v in dx)
        leverage = [D(1)/n + delta**2/ssx for delta in dx]
        for site, prefix in [("Michigan", "mi"), ("Virginia", "va")]:
            for fill in ([None, 0, 7, 14, 100] if site == "Michigan" else [None]):
                y = []
                for i in ids:
                    t = D(f[i][prefix+"_fruits"])
                    m = D(f[i][prefix+"_observed"])
                    y.append(t/m if fill is None else (t+fill*(140-m))/140)
                center = sum(y)/n
                slope = sum(v*z for v, z in zip(dx, y))/ssx
                gains = []
                for i, v, z, h in zip(ids, y, dx, leverage):
                    err0 = (v-center)*n/(n-1)
                    err1 = (v-center-slope*z)/(1-h)
                    gains.append(err0**2 - err1**2)
                    if fill is None:
                        record = folds[cohort, site, i]
                        check_close(v, record["target"])
                        check_close(v-err0, record["reference"])
                        check_close(v-err1, record["linear"])
                        check_close(gains[-1], record["gain"])
                summary = (report[site] if fill is None else
                           report["exploratory_michigan_fruits_per_missing_plant"][str(fill)])
                check_close(sum(gains)/n, summary["gain"])
                if sum(g > 0 for g in gains) != summary["improved"]:
                    raise ValueError("Count of improved predictions disagrees")


if __name__ == "__main__":
    with localcontext() as context:
        context.prec = 60
        check()
    print("Verified 168 observed forecasts and 12 Michigan sensitivity comparisons.")
