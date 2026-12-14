"""Inputs and rolling panels. Rates use fractions."""
from collections import defaultdict
import csv
from dataclasses import dataclass
import io
import math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
METHODS = ("KIEL", "BARW", "KROJ")


def table(path):
    with (HERE / path).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def emit(name, rows, write):
    assert rows
    fields = list(rows[0])
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(fields)
    for r in rows:
        assert list(r) == fields
        def fmt(x):
            if isinstance(x, (float, np.floating)):
                assert math.isfinite(x)
                return format(x, ".12g")
            return x
        writer.writerow([fmt(x) for x in r.values()])
    path = HERE / (name + ".csv")
    if write:
        path.write_bytes(output.getvalue().encode("utf8"))
    expected = table(path)
    assert len(rows) == len(expected)
    for i, (r, e) in enumerate(zip(rows, expected), 2):
        assert list(r) == list(e)
        for k, v in r.items():
            if isinstance(v, (float, np.floating)):
                ok = math.isclose(v, float(e[k]), rel_tol=6e-12, abs_tol=1e-12)
            else:
                ok = str(v) == e[k]
            assert ok, (name, i, k, v, e[k])
    print(f"Verified {len(rows):,} rows in {name}.csv")


def inputs():
    series = defaultdict(lambda: defaultdict(list))
    for r in table("poland/fresh.csv"):
        d, y, m = r["district"], int(r["year"]), r["method"]
        assert m in METHODS
        for tag, include in [("", True), ("_unrepaired", not r["repaired"]),
                             ("_climate", y < 2024 and d != "Międzyzdroje")]:
            if include:
                series[m+tag][d,y].append((float(r["rate_pct"])/100, float(r["mass_g_per_1000"])))
    for r in table("wheat/germination.csv"):
        series["Wheat"][r["cultivar"],int(r["harvest_year"])].append((float(r["germination_pct"])/100, 0))
    for r in table("croatia/quality.csv"):
        d, y = r["site"], int(r["year"])
        if d in {"FSY1", "FSY2", "FSY3", "FSY4"}:
            pair = (float(r["viability_percent"])/100, float(r["mass_g_per_1000"]))
            series["Croatia"][d,y].append(pair)
            if d != "FSY3":
                series["Croatia_common_lab"][d,y].append(pair)
    for r in table("gardner/rates.csv"):
        d, y = r["source"], int(r["year"])
        for label in ("Harperocallis", "Harperocallis_"+r["setting"]):
            series[label][d,y].append((float(r["germ_pct"])/100, 0))
    for r in table("iberodes/seeds.csv"):
        d, y = r["source"], int(r["year"])
        for label in ["Iberodes", "soil"+r["soil"], "parity"+str(int(r["tray"])%2)]:
            series[label][d,y].append((int(r["status"]), float(r["mass_mg"])))
    return series


@dataclass
class Panel:
    series: str
    year: int
    ids: list
    years: list
    current: list
    h: np.ndarray
    last: np.ndarray
    b: np.ndarray

    def rates(self):
        return np.array([a.mean(axis=0) for a in self.current]).T

    def pick(self, mask):
        return Panel(self.series, self.year, *[[v for v, yes in zip(col, mask) if yes]
                    for col in [self.ids, self.years, self.current]],
                    self.h[mask], self.last[mask], self.b[mask])


def panels(label, records, coverage):
    history = defaultdict(list)
    minimum = 10 if label.split("_")[0] in METHODS else 2
    for year in sorted(set(y for d, y in records)):
        group = {d:np.asarray(a, float) for (d,y),a in sorted(records.items()) if y == year}
        ids = [d for d in group if len(history[d]) >= 2]
        repeats = sum(len(group[d]) >= 2 for d in ids)
        coverage.append(dict(series=label, year=year, sources=len(group),
                             records=sum(map(len,group.values())), eligible=len(ids),
                             repeated=repeats, shares=int(len(ids)>=minimum),
                             pairs=int(label.split("_")[0] in METHODS and repeats>=10)))
        if len(ids) >= minimum:
            years = [[a[0] for a in history[d]] for d in ids]
            past = [np.array([a[1] for a in history[d]]) for d in ids]
            yield Panel(label, year, ids, years, [group[d] for d in ids],
                        np.array([a[:,0].mean() for a in past]),
                        np.array([a[-1,0] for a in past]),
                        np.array([a[:,1].mean() for a in past]))
        for d, a in group.items():
            history[d].append((year, a.mean(axis=0)))
