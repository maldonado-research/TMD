"""Rebuild the Iberian phenotypic tables. Python 3.10+, pandas, openpyxl, xlrd.
Use python3 extract_iberia.py INPUT_DIR OUTPUT_DIR [--download].
Read only the source coordinates, seed-weight and field-phenotype sheets.
"""
import argparse
import hashlib
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

MASS = "Arabidopsis_data_279accessions_8jan14.xls"
FIELD = "Arabidopsis_data_GRA_SNE_4may18.xlsx"
SOURCES = {
    MASS: (4961483, "39940c42f732233d864ec901e8738ef3542a1bfa5d0caed2467b3cf90b533016"),
    FIELD: (5006422, "e68eb3092e83f230acaef462c14fce802277d0a5c47d3848e1d3a39536265c4e"),
}
KEYS = ["code", "experiment", "garden", "sowing_month", "start_year", "end_year"]
OUTCOMES = ["rosettes", "adults", "seeds", "fruits"]


def check(value, reason):
    if not value:
        raise ValueError(reason)


def validate(folder, download):
    if download:
        folder.mkdir(parents=True, exist_ok=True)
    for file, (record, digest) in SOURCES.items():
        path = folder / file
        if not path.exists() and download:
            with urlopen(f"https://zenodo.org/api/records/{record}/files/{file}/content",
                         timeout=120) as response:
                raw = response.read()
            check(hashlib.sha256(raw).hexdigest() == digest, f"Unexpected download of {file}")
            path.write_bytes(raw)
        check(hashlib.sha256(path.read_bytes()).hexdigest() == digest, f"Wrong hash for {file}")


def get_cases(folder):
    names = ["code", "source_longitude", "source_latitude"]
    origins = pd.read_excel(folder / MASS, sheet_name="environmental variables", engine="xlrd",
                            header=None, skiprows=2, usecols=[0, 1, 2], names=names).dropna(how="all")
    weights = pd.read_excel(folder / MASS, sheet_name="phenotypic traits", engine="xlrd",
                            header=None, skiprows=2, usecols=[0, 1],
                            names=["code", "weight_1e_minus5_g"]).dropna(how="all")
    masses = origins.merge(weights, on="code", validate="one_to_one")
    masses["seed_weight_micrograms"] = masses.pop("weight_1e_minus5_g") * 10
    check(len(masses) == 279 and masses.seed_weight_micrograms.gt(0).all(), "Seed records")
    sites = pd.read_excel(folder / FIELD, sheet_name="Data 50 accessions", usecols=[0, 1, 2, 3])
    sites.columns = ["code", "population", "longitude", "latitude"]
    check(len(sites) == 50 and sites.code.is_unique, "Site records")
    cases = sites.merge(masses, on="code", validate="one_to_one")
    check(len(cases) == 48 and set(sites.code)-set(cases.code) == {"PIZ", "VIN"}, "Code overlap")
    for column in ["longitude", "latitude"]:
        check((cases[column] - cases["source_" + column]).abs().le(0.01).all(), column)
    return cases.sort_values("code")


def get_blocks(folder, cases):
    df = pd.read_excel(folder / FIELD, sheet_name="Life cycle 50 accessions")
    df.columns = ["experiment", "info", "code", "block", "rosettes", "adults",
                  "flowering_days", "fruits", "seeds"]
    df[KEYS[2:]] = df["info"].str.extract(r"^(October|December) (GRA|SNE) (\d{4})-(\d{4})$")[[1, 0, 2, 3]].to_numpy()
    check(len(df) == 3600 and df[KEYS].notna().all().all(), "Experiment labels")
    df = df.loc[df.code.isin(cases.code), KEYS + ["block"] + OUTCOMES + ["flowering_days"]].copy()
    for name in ["start_year", "end_year", "rosettes", "adults", "flowering_days"]:
        df[name] = df[name].astype("Int64")
    check(len(df) == 3456 and not df.duplicated(["code", "experiment", "block"]).any(), "Blocks")
    check(df.groupby(KEYS).size().eq(8).all(), "Eight blocks per case")
    check(df[OUTCOMES].count().tolist() == [2707, 1915, 1915, 1915], "Nonmissing counts")
    check((df.rosettes.isna() & df.adults.notna()).sum() == 9, "Cross-check missing rosettes")
    return df.sort_values(["code", "experiment", "block"])


def aggregate(blocks, keys):
    grouped = blocks.groupby(keys, sort=True)
    table = grouped.size().rename("n_blocks").to_frame()
    for trait in OUTCOMES:
        table[trait + "_n"] = grouped[trait].count()
        table[trait + "_sum"] = grouped[trait].sum(min_count=1)
    return table.reset_index()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    validate(args.source, args.download)
    cases = get_cases(args.source)
    blocks = get_blocks(args.source, cases)
    tables = {"cases": cases, "blocks": blocks, "experiments": aggregate(blocks, KEYS),
              "gardens": aggregate(blocks, ["code", "garden"])}
    args.output.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(args.output / (name + ".csv"), index=False, float_format="%.15g", lineterminator="\n")
        print(name, len(table))


if __name__ == "__main__":
    main()
