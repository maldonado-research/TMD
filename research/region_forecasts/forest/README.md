# European fir and beech pilot trials

`field.csv` contains 204 garden × seed-source aggregates for 2022. The underlying 7,986 spot visits cover 1,020 seeding spots and 10,200 nominally sown seeds. Six provenances recur across 17 gardens for each of two species. The source traits and chamber counts repeat across gardens. There are 12 distinct seed lots for those comparisons. Garden coordinates and individual visit records are omitted.

## Sources and reuse

Katalin Csilléry, Justine Charlet de Sauvage, Madleina Caduff, Johannes Alt, Marjorie Bison, Mert Çelik, Nicole Ponta and Daniel Wegmann. [Provenance and environment jointly shape early regeneration in fir and beech](https://doi.org/10.1111/nph.71627). *New Phytologist*, online 16 October 2026. See Tables 1–2, Materials and Methods, and the first Results subsection for the sources, study design, germination inference and storage concerns.

The article is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Its Data Availability statement points to the [MyGardenOfTrees pilot repository](https://github.com/kcsillery/MyGardenOfTrees_PilotTrials/tree/53eed03dc61243f3c9ac35c585a41534ec3e46de). That revision has no explicit repository license. The article license alone does not establish permission to redistribute the separate source archive. This package contains a new extraction script and selected factual summaries. It does not include the source files or grant rights over them. Cite the authors and check terms before further distribution.

The extractor reads the following [data files](https://github.com/kcsillery/MyGardenOfTrees_PilotTrials/tree/53eed03dc61243f3c9ac35c585a41534ec3e46de/data).

| File | Use |
| --- | --- |
| `dat2022.RData` | Authors’ processed spot visits, inferred new emergence, cumulative counts and live seedlings |
| `dat.RData` | Independent file check of 2022 live counts and subsequent annual observation coverage |
| `seed_provenance_details.csv` | Source locations and repository seed traits |
| `climate_chamber_pheno_stages_seeds.csv` | Tray-level counts derived from individual seed stages |

The [establishment protocol](https://github.com/kcsillery/MyGardenOfTrees_PilotTrials/blob/53eed03dc61243f3c9ac35c585a41534ec3e46de/docs/Methods_S1.pdf) and [authors’ analysis scripts](https://github.com/kcsillery/MyGardenOfTrees_PilotTrials/tree/53eed03dc61243f3c9ac35c585a41534ec3e46de/scripts) provide additional context. The aggregates are a reanalysis. They do not reconstruct the paper’s latent germination rates or peak-conditioned survival models.

## Rebuild

Python 3.12 was used with pandas 2.2.3, pyreadr 0.5.9, NumPy 2.3.5 and narwhals 2.31.0. From this directory run the following in a separate Python environment.

```sh
python -m pip install pandas==2.2.3 pyreadr==0.5.9 numpy==2.3.5 narwhals==2.31.0
python extract_field.py --output rebuilt.csv
cmp field.csv rebuilt.csv
```

The script fetches four files to temporary storage and verifies their SHA-256 digests before parsing. Use `--source-dir /path/to/MyGardenOfTrees_PilotTrials/data` for a local checkout of revision `53eed03dc61243f3c9ac35c585a41534ec3e46de`. Without `--output`, it writes `field.csv` beside the script. The reference file SHA-256 is `38f218eb520da02dd244db9e9ae676809547816b990d20a1039886cd047664c0`.

## Roster and seed traits

- `garden_id` retains 1, 3–8, 11–14, 16, 17, 20, and 22–24. Garden 21 has blocks at two elevations within each species. Excluding it retains five spots per provenance at a common location within each species. Garden 13 has two separate locations, one per species. Treat its two species as occupying different sites.
- `species` gives the binomial. `provenance` identifies the seed origin. The panel retains *Abies alba* and *Fagus sylvatica* provenances with Table 1 seed weights, both chamber treatments and five spots per garden. These are population samples with possible maternal and storage effects. The experiment does not identify individual genotypes or measure generational change.
- `source_lat`, `source_lon` and `source_elev_m` describe the seed origin in degrees north, degrees east and metres. The analyst-defined `region` splits each species into three sources west of 14° E and three at or east of that meridian. This is a geographic grouping only.
- `seed_weight_repo` and `moisture_repo` preserve the repository’s `Seed_weight_g` and `Moisture_content_percent`. Their values differ from Table 1. The CSV does not specify the number of seeds represented by the weight. Keep these values on their own scale, separate from the paper’s grams per 100 seeds. A constant rescaling does not reconcile the sources.

## Field endpoints

- `n_sown` uses the published design of 10 seeds per spot × five spots. Eight visits in six cells report a `Total_individuals` value between 7 and 11 that differs from 10. Each spot has at least one visit with 10. `nonstandard_visits` counts discrepancies without changing the design denominator.
- `germinated_2022` sums `New_germination` across spots and all 2022 visits. The extractor verifies agreement with maximum `germ.cum` for every cell. The authors inferred new emergence by matching phenological stages across visits. Seedlings could emerge and die between visits. These counts are estimates of observed emergence.
- `germinated_june` restricts visits through June 30, the cutoff described for the paper’s mixed model. `germinated_oct` ends October 31, the stated end of stage matching. All spots have at least one visit by June 30. Three events in the source file occur after October 31.
- `alive_2022` sums the live counts (`Numind`) at the last 2022 visit **to each spot**. It measures observed live seedlings at variable follow-up. It cannot identify individual survival, later recruitment or a common end-of-season status. Live counts and dates match between both RData files for the selected 2022 records.
- `first_2022` and `first_max_2022` bound the first observation dates among each cell’s five spots. `visits_min_2022` and `visits_max_2022` bound visit counts per spot. `last_min_YEAR` and `last_max_YEAR` bound the last visit dates among observed spots. In 2022 those dates span May 27 to November 15. Monitoring ranges from 2 to 14 visits per spot. In garden 24 some spots stop in May while others continue into August.
- `spots_YEAR` counts distinct spots observed at least once that year. The same last-visit rule gives `alive_2023` and `alive_2024` only when all five spots were observed. Blank counts indicate incomplete or missing follow-up. There are 96 complete cells in 2023 and 54 in 2024. Garden 12 lacks one beech block in 2024. The source’s two 2025 follow-ups are outside the study’s three seasons and omitted.

## Chamber endpoints

`chamber_dry` and `chamber_moist` count positive stages among 100 seeds per tray at day 71, the final common visual visit in the first 72 days (`chamber_days`). Their sum is `chamber_germinated`, with `chamber_n` equal to 200. The separate `chamber_final_germinated` includes the terminal radicle check (`absolut`) after `chamber_final_days` of 72 or 104. Each seed lot belongs to only one `chamber_cycle`. Cycle 2 followed additional cold storage.

The authors flagged FS_CH1 and FS_RO1 for zero chamber emergence and FS_IT1 for very low chamber emergence. Possible storage effects limit biological interpretation. All three remain in this field panel, including their zero cells. Comparisons of chamber traits with field performance should account for the shared seed lots, cycle differences and these exclusions from the paper’s chamber analyses.
