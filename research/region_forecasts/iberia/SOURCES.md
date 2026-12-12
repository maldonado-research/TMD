# Iberian Arabidopsis field records

## What the files represent

Two archived studies share population codes and coordinates for 48 of the 50 populations in the field workbook. All 48 code matches have absolute differences below 0.00134° longitude and 0.00123° latitude. The extraction requires unique codes and a difference of at most 0.01° on each axis. PIZ and VIN have no matching code in the seed-weight archive. Neither study provides a crosswalk establishing that the same individual parent or seed batch was used in both. The linkage is at the population-code level.

- Manzano-Piedras, Marcer, Alonso-Blanco and Picó. [Dryad seed-weight data](https://doi.org/10.5061/dryad.6nv8d), [Zenodo mirror](https://zenodo.org/records/4961483), CC0. The [2014 paper](https://doi.org/10.1371/journal.pone.0087836) describes the field experiment and a separate seed-weight assay using three batches of 60 filled seeds per accession. The workbook gives mean seed weight in units of 10⁻⁵ g. Multiplication by ten gives micrograms per seed. These values describe an accession average.
- Expósito-Alonso, Brennan, Alonso-Blanco and Picó. [Dryad field data](https://doi.org/10.5061/dryad.pj6769r), [Zenodo mirror](https://zenodo.org/records/5006422), CC0. See the [2018 paper](https://doi.org/10.1111/evo.13508), Evolution 72, 1570–1586, and the [numbered manuscript](https://www.academia.edu/52099646/Spatio_temporal_variation_in_fitness_responses_to_contrasting_environments_in_Arabidopsis_thaliana). The archive README defines the columns in the field sheet.

The two studies overlap in time and place. The 2014 paper reports sowing on October 6, 2010 in Grazalema. The 2018 manuscript gives an October 1–5 window for all October plantings. Experiment 1 shares the season and garden with the earlier study. Its observed block means for rosettes coincide with the earlier archive for 45 of the 48 matched codes, and adult means agree for 42 of 48 within standard numerical tolerance. Treat this experiment as possible reuse. The field archive identifies sowing month and growing season. It gives no exact date for each row.

## Reading the tables

- `cases.csv` contains the 48 codes and population names. Longitude and latitude refer to the 2018 source populations. Fields prefixed with `source_` give the corresponding coordinates in the earlier archive.
- `blocks.csv` retains all 3,456 matched worksheet rows, including blank slots. A row is a block entry for one code and experiment. GRA is Grazalema and SNE is Sierra Nevada. Rosettes is the maximum vegetative rosette count per pot. Adults is the number of reproductive individuals. Fruits is mean fruit production per individual. Seeds retains the archive's estimated seed measure as given. Flowering time is in days. Empty cells remain empty.
- `experiments.csv` gives 432 population-by-experiment summaries. `gardens.csv` pools across the six GRA and three SNE experiments into 96 population-by-garden summaries. Each `_n` counts observed cells for its own trait. Each `_sum` sums those cells, retaining a blank when there are none. The fruits sum adds block means. It cannot be interpreted as the total number of fruits. The `n_blocks` field counts worksheet rows and includes structural blanks.

## Observation and replication

Manuscript lines 143–152 describe seed stocks and regeneration in 2010 and 2012. Lines 153–176 describe locations and sowing windows. Lines 177–183 and Table 1 identify two exceptions. The authors excluded the SNE 2011 experiment (7) from their analyses after only seven of 6,671 recorded rosettes reached reproduction across the full panel. They report that SNE 2013 (9) had fewer replicates and 42 accessions completing the life cycle. The worksheet has 44 codes with adult values in experiment 9, including 42 of the 48 matched codes. Both experiments remain visible in these tables.

Lines 184–202 describe eight replicates per accession in 2010 and 2011 and six in 2012 and 2013. Sixty seeds were sown per pot. Recruitment was measured as maximum rosettes per pot divided by 60. Of eight worksheet rows per code and experiment, blocks 7 and 8 in experiments 3, 4, 5, 6, 8 and 9 are uniformly empty. This leaves 2,880 nominal slots across the 48 codes after removing 576 structural blanks. The nominal limits are 40 per code at GRA and 20 at SNE. For experiment 9 the archive has observations across all six block labels, with two to six recorded rosette counts per code. The six slots are an upper bound. The manuscript reports 2,900 pots across all 50 accessions, whereas the nominal block limits allow 3,000 slots.

| Experiment | Garden | Sowing | Nominal slots per code | Recorded rosette counts | Recorded adult counts |
|---|---|---|---:|---:|---:|
| 1 | GRA | October 2010 | 8 | 375 | 316 |
| 2 | GRA | October 2011 | 8 | 361 | 304 |
| 3 | GRA | October 2012 | 6 | 282 | 250 |
| 4 | GRA | October 2013 | 6 | 268 | 209 |
| 5 | GRA | December 2012 | 6 | 284 | 273 |
| 6 | GRA | December 2013 | 6 | 287 | 241 |
| 7 | SNE | October 2011 | 8 | 376 | 3 |
| 8 | SNE | October 2012 | 6 | 283 | 242 |
| 9 | SNE | October 2013 | 6 | 191 | 77 |

Across the 48 codes, rosettes are recorded for 2,707 blocks. Adults, fruits and seeds each appear for the same 1,915 blocks. Nine rows have adults despite missing rosettes. Five more have flowering times despite missing rosettes. In 149 rows adult counts exceed the recorded maximum rosette count. Block 8 of experiment 1 has no adult counts for any accession, despite 48 rosette counts among the matches.

Manuscript lines 212–225 describe reproductive losses and exclusions. The paper gives no general rule equating a blank to zero. For all 50 codes, the worksheet has 77,180 rosettes versus 77,173 reported in the manuscript. The 34,205 adult total agrees. Calculating mean recruitment from the available rosette observations reproduces eight of nine rounded Table 1 means. Experiment 7 rounds to 0.29 compared with 0.28 in the paper. Counting all unused nominal slots as zero reproduces only one of nine. A summary based on observed pots uses `rosettes_sum / (60 * rosettes_n)`. It describes pots with observations, and missing outcomes can affect the result.

## Reproduction

Run `python3 extract_iberia.py raw rebuilt --download` with Python 3.10 or newer and pandas, xlrd and openpyxl installed. The script verifies both source workbooks against the SHA-256 hashes in the script. It reads only the source-coordinate, seed-weight and field-phenotype tables. The four derived CSV files contain no marker measurements. The original sources are dedicated to the public domain under [CC0](https://creativecommons.org/publicdomain/zero/1.0/).
