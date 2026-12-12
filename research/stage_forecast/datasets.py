"""Assemble test rosters. Fit no models and read only the bundled CSVs."""
import csv
import hashlib
from pathlib import Path

import numpy as np
from model import Roster, standardize

ROOT = Path(__file__).resolve().parent
SAMPLES = {"NA": 171, "NB": 199, "SR": 208, "ST": 137}


def rows(path, sep=","):
    with (ROOT/path).open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream, delimiter=sep))


def check_inputs():
    for row in (ROOT/"inputs.sha256").read_text().splitlines():
        expected, filename = row.split("  ")
        if hashlib.sha256((ROOT/filename).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Wrong input file: {filename}")


def keyed(n, field):
    data = rows(f"sweden/fig{n}.csv", ";" if n == 13 else ",")
    values = {int(r[field]): r for r in data}
    assert len(data) == len(values)
    return values


class Sweden:
    def __init__(self):
        self.source = keyed(1, "lines")
        self.garden = keyed(9, "genotype")
        self.spring = keyed(13, "accession")
        self.seed = keyed(15, "accession")
        self.columns = list(next(iter(self.garden.values())))[1:]
        assert len(self.columns) == 8
        assert self.garden.keys() == self.seed.keys() == self.source.keys()
        assert len(self.spring) == 198 and self.source.keys()-self.spring.keys() == {7517,9332}
        self.ids = sorted(i for i in self.spring if "NA" not in self.garden[i].values()
                          and self.seed[i]["lab"] != "NA")
        assert len(self.ids) == 184
        self.region = {i: self.source[i]["region"] for i in self.ids}
        self.regions = sorted(set(self.region.values()))
        for site, n in SAMPLES.items():
            raw = np.array([n*float(r[site]) for r in self.spring.values()])
            assert max(abs(raw-np.rint(raw))) < 1e-6 and np.rint(raw).sum() == n

    def roster(self, site, ids=None):
        ids = self.ids if ids is None else ids
        garden = [[float(self.garden[i][c]) for c in self.columns] for i in ids]
        features = dict(adult=standardize(garden).mean(axis=1),
                        early=[float(self.seed[i]["lab"]) for i in ids],
                        lat=[float(self.source[i]["lat"]) for i in ids],
                        lon=[float(self.source[i]["long"]) for i in ids])
        counts = [round(SAMPLES[site]*float(self.spring[i][site])) for i in ids]
        return Roster(site, ids, np.ones(len(ids)), counts, features)


def pea(site, year=2017, descendants=False, drop_repeats=False):
    data = [r for r in rows("pea/g1.csv") if r["site"] == site]
    series = {(int(r["sire"]), int(r["year"])):r for r in data}
    assert len(data) == len(series)
    targets = rows("pea/g2_2017.csv") if descendants else data
    test = {int(r["sire"]): r for r in targets
            if r["site"] == site and int(r["year"]) == year and int(r["starts"]) > 0}
    ids = sorted(test)
    def sums(field):
        return np.array([sum(int(series[i, y][field]) for y in range(2015, year))
                         for i in ids], dtype=float)
    n, f, y = map(sums, ("starts", "flowerers", "pods"))
    assert np.all(n > 0) and np.all(f <= n) and np.all(y[f==0] == 0)
    output = np.divide(y, f, out=np.full_like(f, y.sum()/f.sum()), where=f>0)
    features = dict(adult=np.log1p(output), early=f/n, rate=np.log1p(y/n),
                    germ=sums("germinants")/n)
    if year == 2017:
        features["mass"] = [float(series[i, 2016]["seed_mass_mean"]) for i in ids]
    starts = np.array([int(test[i]["starts"]) for i in ids])
    pods = np.array([int(test[i]["pods"]) for i in ids])
    if drop_repeats and site == "KW":
        assert year == 2017 and not descendants
        starts, pods = remove_repeated(ids, starts, pods)
    return Roster(site, ids, starts, pods, features)


def remove_repeated(ids, starts, pods):
    repeat = {int(r["sire"]):r for r in rows("pea/kw_positions.csv")}
    assert set(repeat) == set(ids)
    starts = starts - [int(repeat[i]["repeated_starts"]) for i in ids]
    pods = pods - [int(repeat[i]["repeated_pods"]) for i in ids]
    assert starts.sum() == 3390 and pods.sum() == 906
    return starts, pods
