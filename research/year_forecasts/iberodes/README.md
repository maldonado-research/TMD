# Seven collections of a coastal dune plant

Julia Sánchez Vilas, Josefina G. Campoy, Mariana Fiuza and Rubén Retuerto (2026). [Intraspecific variability in seed mass, germination, and seedling growth in the narrow endemic *Iberodes littoralis* subsp. *gallaecica*](https://doi.org/10.1093/aobpla/plag017). *AoB PLANTS*, plag017. [Open article](https://pmc.ncbi.nlm.nih.gov/articles/PMC13093906/).

The authors' [Figshare dataset, version 2](https://doi.org/10.6084/m9.figshare.31820011.v2), dated 10 April 2026, supplies the [workbook](https://ndownloader.figshare.com/files/62971528) and the [data dictionary](https://ndownloader.figshare.com/files/62971525). The [public landing page](https://figshare.com/articles/dataset/Intraspecific_variability_in_seed_mass_germination_and_seedling_growth_in_the_narrow_endemic/31820011) specifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected columns, renamed them and sorted the rows by seed identifier. The CSV retains this licence. Retrieval date was 14 December 2026.

## What the observations represent

The authors collected from at least 25 individuals per population and year and drew 80 seeds from each of five populations in seven collection years. Each of the 40 greenhouse trays included two seeds from each of the 35 combinations. There were 20 trays per substrate. Each parity group and each half of the numbered trays contains ten of each substrate. All 2,800 seeds had individual mass records, including those that failed to emerge.

| Collection | 2010 | 2013 | 2016 | 2017 | 2018 | 2020 | 2021 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Recorded germinations out of 400 | 0 | 3 | 97 | 86 | 147 | 188 | 212 |

All collections were assessed together in 2022 after dry storage at room temperature. The earlier collections were older at assessment. A comparison ordered by harvest can ask how well results on one collection transfer to another. These observations alone cannot separate storage duration from collection year or show that an earlier result was available before a later harvest. Parent identities are unavailable. Different trays share populations, collections and a greenhouse.

## Reading the [derived table](seeds.csv)

| CSV | GerminationClima sheet | Interpretation |
|---|---|---|
| seed | Sem | Unique identifier, with gaps |
| source | pop | 1 Baldaio, 2 Doniños, 3 Ponteceso, 4 Trece, 5 Xuño |
| year | year | Harvest year |
| soil | soil | 1 dune sand, 2 mixed substrate |
| tray | tray | Tray number from 1 to 40 |
| mass_mg | SeedMass_mg | Seed mass in mg, rendered to two decimals after checking that numerical changes were below 10⁻¹² mg |
| status | Status | 1 if cotyledons became visible above the substrate, 0 otherwise |
| days | Days | First positive observation day or 76 for no recorded emergence |

The 40 observation columns span days 10 to 75. All 112,000 indicators agree with the recorded event times. The first positive day was 10 and the last was 58. Day 76 is a marker for no observed event. Recorded ties and intervals between observations limit what can be inferred about the actual order of appearances.

The six fields for identity, cohort, assignment and mass agree in *GerminationOriginal* and *GerminationClima* for every seed. We use *GerminationClima* for outcomes. The *FinalMass* sheet omits seeds and would condition the sample on a later measurement. We use numerical substrate labels because the article and data dictionary describe a mixture including compost while a workbook annotation refers to peat. The paper's seed mass results report Doniños at 2.38 mg and Ponteceso at 2.73 mg. The corresponding arithmetic means in the workbook are 2.82534 mg and 2.71891 mg across 560 seeds each. We retain the workbook values and source labels as deposited.

## Reproduction

Run `python3 -B extract.py` here with Python's standard library and network access. Alternatively pass `--xlsx PATH` to use a downloaded copy of `IberodesGerminationData_AoBPlants.xlsx`. Add `--write` to regenerate the CSV. The script checks workbook SHA-256, seed identity, tray composition, observation histories and event totals before comparing the resulting bytes.

* Workbook MD5 as reported by Figshare and verified locally is `3c64fd7278d36bbab5b3d2ccbda54c62`. SHA-256 is `56d22710caaed5be92852189d134bf8b96bab6eaf6fe09f42e51a080bf3126e8`.
* The data dictionary MD5 matched Figshare at `0be956b281f378e4b976245e85b52c1d`.
* The derived CSV SHA-256 is `a62b7a4f01c27ae1ecef26ee5333a08a37d26bad235a10612b55621bffb316bb`.
