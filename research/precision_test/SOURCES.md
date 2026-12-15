# Sources and measurement notes

[Report](README.md) · [Analysis plan](DESIGN.md) · [Mathematical notes](MATH.md)

The three archives below document field observations collected by other research teams. The forecast comparisons, selection of records and derived tables are part of this report. The source licenses and credits remain attached to the reused material. No endorsement by the original investigators is implied.

## European beech height

T. Matthew Robson, Marta Benito Garzón and [the full BeechCOSTe52 team](https://zenodo.org/records/1240931) (2018). [*BeechCOSTe52 Database*, version 3.0](https://doi.org/10.5281/zenodo.1240931). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Trial holders and field teams contributed the data compiled under COST Action E52. The [Scientific Data article](https://doi.org/10.1038/sdata.2018.149) describes the design.

The Zenodo description lists 39 trial sites. The article and the 38 distinct `Trial` values in `Fsylvatica.csv` agree. Trial BU1905 has only blocks 1 and 2. The other 37 have labels 1, 2 and 3. The article reports 217 provenances. The file has 136 distinct `ID_ProvCode` labels in series BU19 and 127 in BU20. These codes include the trial series, so adding the counts can count a geographic origin twice. We compare origins within trials.

The archive's metadata descriptor defines `ID` as entry order. All 176,032 rows have distinct IDs. Combining `Trial`, `ID_ProvCode`, `Block` and `Tree` yields only 129,996 distinct keys. We count recorded rows and cannot establish biological independence from those keys. Trees in the same plot can share growing conditions.

The height fields `H95cm` through `H08cm` refer to the last year of growth measured. A visit in early 2009 can therefore contribute to 2008. We retain finite positive heights in centimetres. The zero exclusion is an analysis choice. We do not infer death from a missing or zero height. Our derived data summarize counts, means and variances by origin and block for the eligibility and forecast calculations. The results concern trees with recorded heights and do not estimate survival.

## California common wheat

Nicholas George and Mark Lundy (2019). [Data for *Quantifying genotype × environment effects in long-term common wheat yield trials from an agroecologically diverse production region*](https://doi.org/10.5061/dryad.bf8rt6b). [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The University of California, Davis Small Grains Program conducted the trials. See the [Crop Science article](https://doi.org/10.2135/cropsci2019.01.0010).

**Citation correction.** The plan linked the number 4976503 as a Zenodo DOI. It is the [Zenodo download record](https://zenodo.org/records/4976503), which lists the Dryad DOI above. The file, study and planned analysis are unchanged.

The file notes for `George_et_al_2019.csv` define `YIELD` as grain yield in kg/ha. The notes describe growing seasons spanning 2004–2018. The 14 `YEAR` labels run from 2005 through 2018. We use those labels directly. The file has 211 distinct `Entry_Number` values and nine `LOCATION` labels, including separate YOLO-1 and YOLO-2. The design used four replications. We retain the planned blocks 1–3 for comparisons.

## French soybean

Nathan Baschenis, Enguerrand Burel, Laurent Escalier, Loïc Prieur, Eve-Anna Sanner and Ambrogio Costanzo (2025). [*Soybean (Glycine max) variety trials under organic management from 2003 to 2022*, version 1](https://doi.org/10.5281/zenodo.16615108). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). CREABIO conducted the trials at La Hourre in southwestern France. ITAB compiled the archive for OrganicYieldsUP. See the [data dictionary, version 1](https://doi.org/10.5281/zenodo.15276083).

We join `harvest_tbl.fk_spatial_design_id` to `spatial_design_tbl.pk_spatial_design_id`. The harvest table supplies `year` and `yield_biomass`, which the embedded `table_schema_oyup_tbl` defines as marketable yield in t/ha. The design table supplies `fk_variety_id`, `block` and `fk_treatment_id`. The dry and irrigated settings share one site. The archive describes three replications, but some panels in 2011–2017 contain block 4. We use blocks 1–3 as planned.

Both crop extracts retain the original yield scale, select the fields needed for the comparison and apply the [eligibility rules](DESIGN.md). Squared errors have different units across crops. The report evaluates each crop separately.

## Original file checks

Each downloaded file matched the MD5 checksum in its Zenodo record. The SHA-256 values below identify the complete inputs before filtering. The links download the original files.

| File | SHA-256 |
|---|---|
| [Fsylvatica.csv](https://zenodo.org/api/records/1240931/files/Fsylvatica.csv/content) | `a844d995740cf3e7a40bbb9d37df8ccffd4ef59fd39bb8685dd8b0421508bb42` |
| [George_et_al_2019.csv](https://zenodo.org/api/records/4976503/files/George_et_al_2019.csv/content) | `d1ea0cfe9ef60b00eb874570c9a579a90eaee544cdfaa13fc15820afc3153d70` |
| [ITAB_Soybean-2003_2022_zenodo_2025_06_19.sqlite](https://zenodo.org/api/records/16615108/files/ITAB_Soybean-2003_2022_zenodo_2025_06_19.sqlite/content) | `0a725c90442a880ac26401429934cd326195c6a85c881ad44a758afce373f6d4` |
