"""Build the 2022 MyGardenOfTrees pilot trial panel from hash-checked inputs."""
import argparse
import hashlib
import tempfile
import urllib.request
from pathlib import Path

import pandas as pd
import pyreadr

REVISION = "53eed03dc61243f3c9ac35c585a41534ec3e46de"
DATA = f"https://raw.githubusercontent.com/kcsillery/MyGardenOfTrees_PilotTrials/{REVISION}/data/"
DIGESTS = {
    "dat.RData": "70a9171432f81e0c5e30c2a5277559943265bf16f48d4c6efbc89b3c25b32dc5",
    "dat2022.RData": "7716ae96ddebb35af5d84326b7584479e449a18aa8062ff28e0b9cfd350de126",
    "climate_chamber_pheno_stages_seeds.csv": "3b306016873a05af6f74b0e3c2d736ec1a7ba30d66d9e9829b25f736d00e091d",
    "seed_provenance_details.csv": "4da106da27a4fb5adc8213d0c7cbecf000aa58e347f25497f38fde987a573cf6",
}
GARDENS = (1, 3, 4, 5, 6, 7, 8, 11, 12, 13, 14, 16, 17, 20, 22, 23, 24)
SOURCES = ("AA_FR1", "AA_FR2", "AA_FR3", "AA_PL1", "AA_RO1", "AA_SK1",
           "FS_CH1", "FS_FR1", "FS_IT1", "FS_RO1", "FS_SI1", "FS_SK1")
CELL = ["garden_id", "provenance"]
SPOT = CELL + ["Garden_block_spot"]


def check(test, message):
    if not test:
        raise ValueError(message)


def verify(directory, download):
    for name, expected in DIGESTS.items():
        path = directory / name
        if download:
            with urllib.request.urlopen(DATA + name, timeout=60) as response:
                path.write_bytes(response.read())
        check(hashlib.sha256(path.read_bytes()).hexdigest() == expected, f"Hash mismatch in {name}")


def read_field(directory, name):
    raw = pyreadr.read_r(str(directory / name))["dat.all"]
    eligible = raw.Garden_ID.astype(str).isin(map(str, GARDENS)) & raw.ID.isin(SOURCES)
    cols = ["Garden_ID", "ID", "Garden_block_spot", "Date", "Numind"]
    if name == "dat2022.RData":
        cols += ["New_germination", "germ", "germ.cum", "Total_individuals"]
    data = raw.loc[eligible, cols].rename(columns={"Garden_ID": "garden_id", "ID": "provenance"})
    data["garden_id"] = data.garden_id.astype(int)
    data["provenance"] = data.provenance.astype(str)
    data["Date"] = pd.to_datetime(data.Date)
    check(not data.duplicated(["Garden_block_spot", "Date"]).any(), "Repeated spot on a date")
    check(not data.isna().any().any(), "Missing observations in selected columns")
    check(data.groupby("Garden_block_spot").provenance.nunique().eq(1).all(), "Source changed")
    check(data.Numind.between(0, 10).all(), "Live count out of range")
    return data.sort_values(SPOT + ["Date"]).reset_index(drop=True)


def live_by_year(records, year):
    x = records[records.Date.dt.year.eq(year)]
    spots = x.groupby(SPOT, observed=True).agg(last=("Date", "max"), live=("Numind", "last"))
    tab = spots.groupby(level=CELL).agg(
        spots=("live", "size"), alive=("live", "sum"), last_min=("last", "min"), last_max=("last", "max")
    )
    # Keep coverage information, but withhold counts when a spot was unobserved.
    check(tab.spots.le(5).all(), "More than five spots per source and garden")
    tab["alive"] = tab.alive.astype("Int64").where(tab.spots.eq(5))
    return tab.add_suffix(f"_{year}")


def field(directory):
    x = read_field(directory, "dat2022.RData")
    records = read_field(directory, "dat.RData")
    same_year = records[records.Date.dt.year.eq(2022)].reset_index(drop=True)
    pd.testing.assert_frame_equal(x[records.columns], same_year)
    check(len(x) == 7986, "Unexpected 2022 visit count")
    check(x.New_germination.eq(x.germ).all(), "Emergence variables disagree")
    x["anomaly"] = x.Total_individuals.ne(10)
    check(x.anomaly.sum() == 8, "Unexpected number of nonstandard visit totals")
    x["by_june"] = x.New_germination.where(x.Date.le("2022-06-30"), 0)
    x["by_oct"] = x.New_germination.where(x.Date.le("2022-10-31"), 0)
    spots = x.groupby(SPOT, observed=True).agg(
        first=("Date", "min"), visits=("Date", "size"), anomaly=("anomaly", "sum"),
        emergence=("New_germination", "sum"), max_live=("Numind", "max"),
        june=("by_june", "sum"), oct=("by_oct", "sum")
    )
    check(spots.anomaly.lt(spots.visits).all(), "Spot never had a nominal visit total")
    check(spots["first"].le("2022-06-30").all(), "Spot first observed after June")
    check(spots.emergence.between(spots.max_live, 10).all(), "Inconsistent emerging and live counts")
    cells = spots.groupby(level=CELL).agg(
        n_spots=("visits", "size"), germinated_2022=("emergence", "sum"),
        germinated_june=("june", "sum"), germinated_oct=("oct", "sum"),
        first_2022=("first", "min"), first_max_2022=("first", "max"),
        visits_min_2022=("visits", "min"), visits_max_2022=("visits", "max"),
        nonstandard_visits=("anomaly", "sum")
    )
    expected = pd.MultiIndex.from_product([GARDENS, SOURCES], names=CELL)
    check(cells.index.equals(expected) and cells.n_spots.eq(5).all(), "Incomplete roster")
    check(cells.germinated_2022.eq(x.groupby(CELL)["germ.cum"].max()).all(), "Cumulative mismatch")
    cells.insert(0, "n_sown", cells.pop("n_spots") * 10)
    for year in (2022, 2023, 2024):
        cells = cells.join(live_by_year(records, year))
        key = f"spots_{year}"
        cells[key] = cells[key].fillna(0).astype(int)
    check(cells.alive_2022.le(cells.germinated_2022).all(), "Live counts exceed emergence")
    return cells.reset_index()


def traits(directory):
    sources = pd.read_csv(directory / "seed_provenance_details.csv")
    sources = sources[sources.ID.isin(SOURCES)].copy()
    check(len(sources) == len(SOURCES) and sources.ID.is_unique, "Duplicate sources")
    sources["region"] = sources.Longitude.lt(14).map({True: "west", False: "east"})
    check(sources.groupby(["Species", "region"]).size().eq(3).all(), "Unbalanced regions")
    trays = pd.read_csv(directory / "climate_chamber_pheno_stages_seeds.csv")
    trays = trays.merge(sources[["Species", "Provenance", "ID"]], on=["Species", "Provenance"],
                        validate="many_to_one")
    seed_cols = [f"Seed_{i}" for i in range(1, 101)]
    check(not trays[seed_cols].isna().any().any(), "Missing chamber stage")
    trays["positive"] = trays[seed_cols].gt(0).sum(axis=1)
    # Day 71 is the last common visual census within the first 72 days.
    common = trays[trays.Days_since_setup.eq(71)]
    final = trays[trays.Position_chamber.eq("absolut")]
    for frame in (common, final):
        check(len(frame) == 2 * len(SOURCES) and frame.Tray_ID.is_unique, "Incomplete trays")
    check(set(common.Tray_ID) == set(final.Tray_ID), "Mismatched trays across chamber endpoints")
    chamber = common.pivot(index="ID", columns="Moisture_treatment", values="positive")
    check(not chamber.isna().any().any(), "Missing treatment")
    chamber = chamber[["dry", "moist"]].add_prefix("chamber_")
    chamber["chamber_days"] = 71
    chamber["chamber_n"] = 2 * len(seed_cols)
    chamber["chamber_germinated"] = chamber.chamber_dry + chamber.chamber_moist
    check(final.groupby("ID").Days_since_setup.nunique().eq(1).all(), "Varying cycle per source")
    chamber["chamber_final_days"] = final.groupby("ID").Days_since_setup.max()
    chamber["chamber_final_germinated"] = final.groupby("ID").positive.sum()
    chamber["chamber_cycle"] = chamber.chamber_final_days.map({72: 1, 104: 2})
    result = sources.rename(columns={
        "ID": "provenance", "Species": "species", "Latitude": "source_lat",
        "Longitude": "source_lon", "Altitude": "source_elev_m", "Seed_weight_g": "seed_weight_repo",
        "Moisture_content_percent": "moisture_repo"
    })[["provenance", "species", "region", "source_lat", "source_lon", "source_elev_m",
        "seed_weight_repo", "moisture_repo"]]
    result = result.join(chamber, on="provenance", validate="one_to_one")
    check(not result.isna().any().any(), "Incomplete source or chamber data")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, help="Local repository data folder, otherwise fetch to temporary storage")
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("field.csv"))
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        directory = args.source_dir or Path(tmp)
        verify(directory, download=args.source_dir is None)
        out = field(directory).merge(traits(directory), on="provenance", validate="many_to_one")
    check(len(out) == len(GARDENS) * len(SOURCES), "Unexpected output size")
    first = ["garden_id", "species", "provenance", "region", "source_lat", "source_lon",
             "source_elev_m", "seed_weight_repo", "moisture_repo", "n_sown",
             "germinated_2022", "alive_2022"]
    out = out[first + [col for col in out.columns if col not in first]]
    out.sort_values(CELL).to_csv(args.output, index=False, lineterminator="\n", date_format="%Y-%m-%d")
    print(f"Verified {len(out)} garden × provenance cells and wrote {args.output}")


if __name__ == "__main__":
    main()
