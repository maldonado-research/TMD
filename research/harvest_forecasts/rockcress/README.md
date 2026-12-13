# Rockcress seed batches and greenhouse controls

S. M. Wadgymar, R. M. Mactavish and J. T. Anderson (2018). *Transgenerational and within-generation plasticity in response to climate change: Insights from a manipulative field experiment across an elevational gradient.* [Article](https://doi.org/10.1086/700097) · [Methods and Figure 1](https://www.journals.uchicago.edu/doi/full/10.1086/700097#fg1) · [Dryad archive](https://doi.org/10.5061/dryad.nf45q26) · [Zenodo mirror](https://zenodo.org/records/4945767) · [CC0](https://creativecommons.org/publicdomain/zero/1.0/).

The [2019 correction](https://doi.org/10.1086/701856) concerns the grayscale bars in Figure 2. The authors report that the data points were unaffected.

## What the controls measure

The authors followed maternal families of the predominantly self-pollinating perennial *Boechera stricta*. Figure 1 distinguishes two sets of seeds.

- Greenhouse-produced seeds of the parental generation served as controls. In the archive these have maternal garden GH and treatment S1. The associated mother identifier is a family code.
- Plants from the same family labels produced offspring seeds in six field environments. Each family contributed one mother in each of three gardens under each of two snow treatments. The authors collected these offspring seeds in July–September 2014.

In October 2015 the authors planted both sets together at three field gardens. Field germination was recorded in 2016 with follow-up through 2017. Separate seeds were weighed before a growth chamber experiment in January 2016. The two samples link at the seed batch level. The weighed seeds were distinct from the seeds followed in the field. The mass measurement occurred after field planting, so its use as a predictive covariate is retrospective.

Comparing a greenhouse batch with field-produced offspring from the same family changes parental environment, generation and potentially seed age together. This does not isolate inheritance or the effects of changing seed mass. Both generations share the same field assessment season. One maternal family represents each of 16 selected source populations, and the published study favored families well represented across the field environments. The batch records do not provide independent replicates of generations or populations.

## Linking the archived records

The new tables retain the 15-family roster from [TMD 0.18.0](https://github.com/maldonado-research/TMD/tree/501367f66ff006eeffb15475827947039adf056a/research/region_forecasts/rockcress) and restore the greenhouse controls for those families. The field-produced batches coincide with the earlier tables. Predictions on the new controls use a separate group within the same source study.

1. Read the 10,493 field records in `ME_field_Dryad.csv` and 2,642 sibling measurements in `ME_GC_Dryad.csv`. Both files contain 112 batch identifiers. Match exactly on population, family or genotype code, mother identifier, maternal garden and maternal treatment. The field file's `Maternal_family` corresponds to `Maternal_Genotype` in the mass file. Garden names are translated to site codes.
2. Exclude GV183 as a whole. Its six field mother identifiers disagree between the two tables. Keeping the remaining 15 family labels leaves 105 batches, each observed at all three offspring sites.
3. Keep mass measurements only when `Seed_ID` equals `Mom_ID` followed by an underscore and `Individual`. Two greenhouse records in GV089 and 82 field-produced sibling records fail this rule. Of the 2,397 retained weights, 353 represent greenhouse batches and 2,044 field batches. All retained seed identifiers are unique. Use their recorded mass values regardless of subsequent sibling outcomes.
4. In `batches.csv`, exclude every field row sharing its offspring garden, block, column and row with any other field record. Among matched families 12 rows are affected, including two greenhouse rows. Keep all matched rows in the sensitivity table `retained.csv`. Both files pool offspring snow treatments within each garden.

| Production environment | Field starts | Germinated in 2016 | Alive through 2017 |
|---|---:|---:|---:|
| Greenhouse controls | 1,387 | 243 | 76 |
| Six field environments | 8,414 | 1,527 | 565 |
| Total, repeated grid positions excluded | 9,801 | 1,770 | 641 |

Each row is a seed batch in one offspring garden. The batch-level `n_siblings` and `sibling_mass_mean_raw` values repeat at all three gardens. Within a row `n_field` counts field seeds, `n_germinated_2016` counts recorded germinations and `n_alive_2017` counts plants alive through 2017. The 2017 endpoint relative to all starts combines germination and survival. G denotes Gothic, PM Peanut Mine and NP North Pole Basin. The maternal treatment codes c and r denote ambient snow and snow removal.

## Rebuild

From this directory, with Python 3 and the standard library, run the following commands.

```sh
python3 -B extract_batches.py --output-dir rebuilt
cmp batches.csv rebuilt/batches.csv
cmp retained.csv rebuilt/retained.csv
```

Use `--input-dir` followed by a directory containing both original CSVs to avoid downloading again. The extractor checks each original file's SHA-256. See also the source metadata in `README_for_ME_field_Dryad.txt` in the Zenodo mirror.
