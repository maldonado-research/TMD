# Harperocallis flava across three collection years

Amber G. Gardner and Héctor E. Pérez (2025). [Habitat, seasonal temperature and collection year drive variable germination responses in the endangered plant *Harperocallis flava*](https://doi.org/10.1093/conphys/coaf079). *Conservation Physiology* 13(1), coaf079. [Table 1 and footnotes](https://pmc.ncbi.nlm.nih.gov/articles/PMC12638294/#TB1). © The Authors 2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The authors ask readers to request individual data. This extract uses the openly published aggregate table.

## Derivation and interpretation

The [CSV](rates.csv) retains the sample size (`n`) and final germination percentage (`germ_pct`) from each row of Table 1. We split the seed lot code into the site label and collection year and filled down the printed temperature pair (`setting`, °C). AB is the bog, FT the forest ecotone and RS the roadside. The same three sites were represented in all three collections. Each is the sole representative of its habitat. The labels identify neither individual parents nor genotypes. The publication reports no seed mass for these cells.

The 36 site-by-year-by-setting summaries cover 3,758 seeds, with four boxes per cell. The authors selected intact seeds and excluded damaged, visibly infected or unfilled material. Collections came from late September in 2019 and early October in 2018 and 2020. Storage lasted 3–13 days. The authors checked germination daily for 35 days and counted any embryonic tissue emerging from the seed coat. Site, habitat, seed quality and maternal conditions cannot be separated. Collection year also identifies the year of assessment. Differences between years could reflect the assessment itself.

Use the published **final percentages**. The paper's separate germination rate column means the reciprocal of median time. Its post-germination viability assessment changed after 2018. The authors describe censoring for losses, contamination and seeds still ungerminated in the time-to-event analysis. The table does not provide event histories or exact final counts. Even if the percentages were simple frequencies rounded to whole percentages, 85 and 86 of the 103 AB19 seeds at 25/15 both round to 83%. Allowing ±0.5 percentage points of rounding would address only numerical resolution. This is distinct from sampling uncertainty or censoring bias.

## Audit

Run `python3 -B extract.py` here to compare the derived file against [NCBI EFetch XML](https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=12638294), version PMC12638294.1, retrieved 14 December 2026. Python's standard library suffices. Use `--xml PATH` for a downloaded copy or `--write` to regenerate the CSV. A separate comparison with the rendered HTML table agreed on all 36 rows. The CSV SHA-256 is `57c5ca43895625a120deab7b88be6576f00450e58fc29f9f604a7a338297b9a3`.
