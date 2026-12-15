# Field records, credits and measurement definitions

[Study report](README.md) · [Swiss analysis plan](DESIGN.md) · [External checks](EXTERNAL.md)

The original teams collected the measurements. This report selects records, reshapes the relevant fields into CSV tables, separates reference data from evaluation data and calculates forecasts and errors. The source licenses below apply to the reused data. The source authors did not supply the forecasts.

## Switzerland · Winter wheat

Lilia Levy Häner, Silvan Strebel, Margot Visse-Mansiaux, Nathalie Wuyts, Juan Manuel Herrera and Didier Pellet, Agroscope. [Winter wheat performance data for varieties grown under low input conditions in Switzerland over the period 1990–2023](https://doi.org/10.5281/zenodo.22106438). Zenodo, 26 August 2026. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The [source README](https://zenodo.org/api/records/22106438/files/README.txt/content) recommends citing the [2025 deposit](https://doi.org/10.5281/zenodo.16420898). We used record **22106438**. Its table names still contain `v1.0.0`. The August 2026 revision cites [Friedli et al. (2026)](https://doi.org/10.1007/s13253-026-00749-2), which uses this archive. That paper and these tables share observations.

| File | Source rows | Quantity and grouping |
|---|---:|---|
| `yield_v1.0.0.csv` | 11,609 | Grain yield at 15% moisture in decitonnes per hectare (dt/ha, where 1 dt = 100 kg). One row per recorded plot repetition, variety, site and harvest year. |
| `proteinContent_v1.0.0.csv` | 3,667 | Grain protein percentage. One row per recorded variety, site and harvest year. No repetition field. |

Both files use semicolon delimiters and designate `NA` as missing. The identifiers are `year`, `location_code` and `variety_code`. The archive anonymizes 16 locations and 98 varieties. The odd/even split is an analysis convention with no geographic meaning assigned to the numbers. We check whether a variety appeared through 2010 in **either** table before treating it as new. A code's absence establishes only its absence from these records.

The yield archive describes three plot repetitions per variety in a lattice design. The `repetition` field identifies a numbered plot repetition within variety and location. Equal numbers across varieties do not establish that the plots shared a physical block. Test B selects a common repetition number at each sampled site to keep the rule for choosing records consistent across varieties. The protein comparison uses one measurement per variety at each selected site. Its three-site option uses three times as many records as its one-site option.

## California · Reference weight only

Nicholas George and Mark Lundy (2019). [Data for *Quantifying genotype × environment effects in long-term common wheat yield trials from an agroecologically diverse production region*](https://doi.org/10.5061/dryad.bf8rt6b). University of California, Davis Small Grains Program. [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). [Study article](https://doi.org/10.2135/cropsci2019.01.0010) · [Download record](https://zenodo.org/records/4976503).

The reference weight uses the [archived 0.21.0 extract](https://github.com/maldonado-research/TMD/blob/53c670e2ac2e3be0d38a4b126e3823304e23f8b4/research/precision_test/data/crop_reference.csv). Only wheat rows through harvest year 2010 contribute. The earlier [extraction notes](https://github.com/maldonado-research/TMD/blob/53c670e2ac2e3be0d38a4b126e3823304e23f8b4/research/precision_test/SOURCES.md) document selection of the first three blocks, complete entries and the original grain yield unit of kg/ha. These measurements have been analyzed previously. The quantity carried to the other countries is a dimensionless weight. The underlying yields remain on their own scales.

## Luxembourg · External checks

Hanna Heidt, Mathieu Wolter, Tamina Schürmann, Evelyne Stoll, Sabine Keßler and Stéphanie Zimmer. *Organic variety trials in Luxembourg*, IBLA and OrganicYieldsUP, Zenodo, version 1, 30 April 2025. All three archives use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

| Spring crop | Harvest rows before filtering | Archive |
|---|---:|---|
| Wheat | 612 | [10.5281/zenodo.15297136](https://doi.org/10.5281/zenodo.15297136) |
| Barley | 468 | [10.5281/zenodo.15297303](https://doi.org/10.5281/zenodo.15297303) |
| Oats | 438 | [10.5281/zenodo.15297404](https://doi.org/10.5281/zenodo.15297404) |

The [data dictionary](https://doi.org/10.5281/zenodo.15276082) and the embedded `table_schema_oyup_tbl` identify the measures and keys. The harvest table supplies `year` and `yield_biomass` (marketable yield in t/ha). Join `harvest_tbl.fk_spatial_design_id` to `spatial_design_tbl.pk_spatial_design_id` for the site, variety and block. Join `fk_site_id` to `site_tbl.pk_site_id` for `Town`.

Each crop has one `fk_file_meta_id` per harvest year. The dictionary limits `fk_variety_id` to that source dataset. We compare entries within a crop, site and year. The site keys include the year, so location omissions use town. Hupperdange appears in 2019–2024, Bastendorf in 2019 and Hautbellain in 2020–2024. The three crops share this calendar and these towns. Counts of crop comparisons should not be interpreted as counts of independent environments.

## Download and verification

Use the linked filenames when downloading. SHA-256 values identify the complete files before the selections in this report. The five Swiss and Luxembourg inputs also matched the MD5 checksums in the corresponding Zenodo records. The last row documents the original California file behind the archived reference extract.

| File | SHA-256 |
|---|---|
| [yield_v1.0.0.csv](https://zenodo.org/api/records/22106438/files/yield_v1.0.0.csv/content) | `351f1300952d31bbfe895be22449547c9261903f19466a880fea22f2aece74ad` |
| [proteinContent_v1.0.0.csv](https://zenodo.org/api/records/22106438/files/proteinContent_v1.0.0.csv/content) | `037a983443a36a5fca4f0c6d8743b07a0702eb46042608558952c3e1c172429d` |
| [IBLA_SOGE_SW_zenodo_2025_04_30.sqlite](https://zenodo.org/api/records/15297136/files/IBLA_SOGE_SW_zenodo_2025_04_30.sqlite/content) | `c56a52fd86fb9d2cd1eb65e41d49bd09b3cdb561ed9382e1b4fa225695697c78` |
| [IBLA_SOGE_SG_zenodo_2025_04_30.sqlite](https://zenodo.org/api/records/15297303/files/IBLA_SOGE_SG_zenodo_2025_04_30.sqlite/content) | `f566a78e1b1796d10e03f230282222c6186f0c5145a40836ba70d3c72fbe68bb` |
| [IBLA_SOGE_SH_zenodo_2025_04_30.sqlite](https://zenodo.org/api/records/15297404/files/IBLA_SOGE_SH_zenodo_2025_04_30.sqlite/content) | `cc3ef831cf09a27dae027c106d82dcae8d06891644d3cc6412aa894025287611` |
| [crop_reference.csv](https://raw.githubusercontent.com/maldonado-research/TMD/53c670e2ac2e3be0d38a4b126e3823304e23f8b4/research/precision_test/data/crop_reference.csv) | `f48dec9ea50e81bc91057188161847548ceaab72b9f76a2659f4af93ba0d9f75` |
| [George_et_al_2019.csv](https://zenodo.org/api/records/4976503/files/George_et_al_2019.csv/content) | `d1ea0cfe9ef60b00eb874570c9a579a90eaee544cdfaa13fc15820afc3153d70` |

## Iowa · Follow-up on oats

Jode W. Edwards provided the Iowa State oat data in the agridat package. See [Edwards and Jannink (2006)](https://doi.org/10.2135/cropsci2005.0164), the [dataset documentation](https://raw.githubusercontent.com/kwstat/agridat/b29a5fa74ae44b96bca7388e4652084251728eda/man/edwards.oats.Rd), [pinned table](https://raw.githubusercontent.com/kwstat/agridat/b29a5fa74ae44b96bca7388e4652084251728eda/data/edwards.oats.txt) and [follow-up plan and SHA-256](IOWA.md).

The package carries an [MIT license](AGRIDAT_LICENSE.md). We make no separate license claim for the underlying trial observations. We include derived probabilities and differences from the observed leader, using an entry index local to each panel. The original Iowa table is external. Its documentation does not specify a unit for yield. The source already excludes five low-yielding entries. One repeated label in 2000 produced ambiguous block keys at all five sites. The one-record rule excludes these keys. Use of the same label in adjacent years assumes a consistent identifier. Enrollment, eligibility and filtering may all limit transfer to other samples.

## Data quality check after scoring

The three Swiss repetition vectors at L4 in 2016 are identical across all 14 complete variety codes. All seven codes retained in our main analysis share this pattern. In the source table L14 and L16 in 1999 and L8 in 2013 also have this property. None of those three earlier panels enters the training or scoring sets. The source gives no explanation for the equality. We retain the recorded values in the primary test and [also omit the affected target panel](repetition_check.csv). The numbered repetitions alone cannot establish that a record provides independent information.
