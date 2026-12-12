"""Derive the paired field-garden tables. No forecasts or scores are computed.

Use Python 3 with pandas and openpyxl. Inputs are the three files specified in
SOURCES below. Put them in one directory, then run
python extract.py INPUT_DIRECTORY OUTPUT_DIRECTORY
"""
import argparse
import hashlib
from pathlib import Path

import pandas as pd


CA_REPO = (
    "https://raw.githubusercontent.com/lleventhal/ClimateEvo_CommonGarden/"
    "27036f146da4054fba08668864a970d20974e274/data/"
)
EU = "S_DATASETS.xlsx"
ROSTER = "Dataset_1_accession_information.csv"
CA = "Dataset_2_experimental_and_fitnes_information.csv"
SOURCES = {
    EU: ("https://ndownloader.figshare.com/files/17131214",
         "032045433e3ace035977c11ff5d0ae8731335e8210c6cee14d64575ae0bebd05"),
    ROSTER: (CA_REPO + ROSTER,
             "81597b2825e43a78e3ccceb6a968cae5dea1fdb136d7c94be1515972e5093c32"),
    CA: (CA_REPO + CA,
         "b0491153b86242793a9ecb3e7ac4e89527f471324abbd19508cee2c60a947289"),
}


def ensure(ok, msg):
    if not ok:
        raise ValueError(msg)


def write_table(data, out, filename):
    data.to_csv(out / filename, index=False, lineterminator="\n", float_format="%.10f")


def summary(records, environment_count, ids):
    data = records.groupby(["id", "environment"], as_index=False).agg(
        starts=("id", "size"), survivors=("surv", "sum"), output=("out", "sum")
    ).rename(columns={"id": "accession"})
    ensure(data.environment.nunique() == environment_count, "environment count")
    ensure(all(set(g.accession) == ids for _, g in data.groupby("environment")), "roster drift")
    ensure(data.starts.ge(1).all() and data.survivors.between(0, data.starts).all(), "counts")
    ensure(data.output.ge(0).all() and data.loc[data.survivors.eq(0), "output"].eq(0).all(),
           "output without survivor")
    return data


def extract(inp, out):
    for name, (_, digest) in SOURCES.items():
        ensure(hashlib.sha256((inp / name).read_bytes()).hexdigest() == digest, name)
    out.mkdir(exist_ok=True, parents=True)
    eu = pd.read_excel(inp / EU, sheet_name="D2_accessions", header=3)
    ca = pd.read_csv(inp / ROSTER)
    ids = set(ca.id)
    ensure(len(ids) == len(ca) == 245 and len(eu) == 517 and ids <= set(eu.id), "accessions")
    crosswalk = eu.merge(ca, on="id", validate="one_to_one", suffixes=("_eu", "_ca"))
    same_names = crosswalk.name_eu.eq(crosswalk.name_ca)
    coord_diff = (crosswalk.longitude_eu.ne(crosswalk.longitude_ca) |
                  crosswalk.latitude_eu.ne(crosswalk.latitude_ca))
    ensure(same_names.sum() == 191, "name discrepancies")
    ensure(set(crosswalk.id[coord_diff]) == {7255, 10014}, "coordinate discrepancies")
    ensure(same_names[coord_diff].all(), "name and coordinate conflicts")
    write_table(crosswalk[["id"]].assign(name_matches=same_names.astype(int),
                                         coordinates_match=(~coord_diff).astype(int))
                .sort_values("id").rename(columns={"id": "accession"}),
                out, "crosswalk_audit.csv")

    # Europe. One established plant per individual pot. Use the accession
    # roster to restrict the source before reading any California outcomes.
    full = pd.read_excel(inp / EU, sheet_name="D3_datareplicate", header=3)
    ensure(len(full) == 23154 and full.indpop.eq("i").sum() == 13663, "source rows")
    raw = full[full.indpop.eq("i") & full.id.isin(ids)].copy()
    ensure(len(raw) == 6465, "individual records")
    ensure(raw.Survival_fruit.isin([0, 1]).all() and raw.Survival_flowering.isin([0, 1]).all(),
           "incomplete stage flags")
    ensure(raw.Survival_fruit.eq(raw.Fruits.notna()).all(), "unexplained missing output")
    ensure(raw.Fruits.dropna().gt(0).all(), "nonpositive estimated fruit counts")
    ensure(raw.Fitness.eq(raw.Seeds.fillna(0)).all(), "inconsistent zero coding")
    ensure((raw.Seeds - 28.3 * raw.Fruits).abs().max() < 0.0001, "seed estimates")
    raw["environment"] = raw.site + "_" + raw.water.map({"l": "low", "h": "high"})
    ensure(raw.environment.notna().all() and raw.potindex.notna().all(), "source keys")
    raw["out"] = raw.Fruits.fillna(0)
    raw["surv"] = raw.Survival_fruit.astype(int)
    raw["flower"] = raw.Survival_flowering.astype(int)
    bypot = raw.groupby("potindex")
    ensure(bypot.size().value_counts().to_dict() == {1: 6335, 2: 65}, "pot repeats")
    ensure(bypot[["id", "environment", "surv", "flower", "rep"]].nunique().eq(1).all().all(),
           "inconsistent repeats")
    pots = bypot.agg(id=("id", "first"), environment=("environment", "first"),
                     surv=("surv", "first"), flower=("flower", "first"),
                     out=("out", "mean"), records=("id", "size")).reset_index()
    ensure(len(pots) == 6400 and pots.surv.sum() == 4169, "unique starts or survivors")
    source = summary(pots, 4, ids)
    write_table(source, out, "europe.csv")

    # Alternative component estimates. The earlier flowering flag conflicts
    # with fruit presence for 84 pots. Omit those pots in this sensitivity
    # table only. Keep observed zero fruit among plants that flowered.
    conflict = pots.surv.gt(pots.flower)
    ensure(conflict.sum() == 84, "flowering conflicts")
    flowering = pots.loc[~conflict].copy()
    flowering["surv"] = flowering.flower
    write_table(summary(flowering, 4, ids), out, "europe_flowering.csv")
    write_table(summary(pots[pots.records.eq(1)], 4, ids), out, "europe_unique_only.csv")
    write_table(summary(raw, 4, ids), out, "europe_source_rows.csv")

    # California. Every recorded cell has a binary survival status. Survivors
    # with zero fruit are observed zeros. Only failures have a missing count.
    target = pd.read_csv(inp / CA)
    ensure(len(target) == 14240 and set(target.id) == ids, "California roster")
    ensure(not target.duplicated(["tray", "rw", "cl"]).any(), "repeated California cell")
    ensure(target.surv.isin([0, 1]).all() and target.surv.eq(target.sil.notna()).all(),
           "unexplained missing silique counts")
    ensure(target.surv.sum() == 12286 and target.sil.eq(0).sum() == 2606,
           "California survival or zero count")
    target["out"] = target.sil.fillna(0)
    ensure(target["out"].ge(0).all(), "negative silique count")
    fractional = target.loc[target["out"].mod(1).ne(0), ["id", "trmt", "sil"]]
    ensure(fractional.values.tolist() == [[6201, "Daily min", 0.1]],
           "unexpected fractional silique count")
    target["environment"] = target.trmt
    test = summary(target, 14, ids)
    write_table(test, out, "california.csv")

    totals = pd.concat([source.assign(role="source"), test.assign(role="target")])
    audit = totals.groupby(["role", "environment"], as_index=False).agg(
        accessions=("accession", "nunique"), starts=("starts", "sum"),
        survivors=("survivors", "sum"), output=("output", "sum"))
    write_table(audit, out, "environment_audit.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    extract(args.input, args.output)
