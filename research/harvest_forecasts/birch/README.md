# Silver birch seed crops and emergence

Solé-Medina, A., K. Heer, L. Opgenoorth, P. Kaldewey, D. Danusevicius, E. Notivol, J. J. Robledo-Arnuncio and J. A. Ramírez-Valiente (2020). *Genetic variation in early fitness traits across European populations of silver birch (Betula pendula).* [Data on Zenodo](https://doi.org/10.5281/zenodo.3865211) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Article](https://doi.org/10.1093/aobpla/plaa019) · [Open methods and results](https://pmc.ncbi.nlm.nih.gov/articles/PMC7320878/). We grouped the workbook observations by seed lot, garden and block and added harvest labels from the paper.

## Coverage and provenance

[Table 1 and the methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC7320878/#T1) describe 12 source populations. DE2 was absent from the garden design. Only DE1 in Germany and ES2 in Spain had seed collected in both 2016 and 2017. All crops went into the field in spring 2018. Different harvests here are different collections from a population. The data cannot establish that the same mothers contributed across years. Storage duration and harvest year vary together. The article already reports strong crop differences in DE1 and no significant ES2 difference. Both years are part of a single study.

The sheet **Emergence&Survival** has 510 experimental units in two gardens, Germany and Spain. The Lithuanian garden had no emergence and is absent from the sheet. Of the 510 units, 330 were used in [the earlier family-level analysis](https://github.com/maldonado-research/TMD/tree/501367f66ff006eeffb15475827947039adf056a/research/region_forecasts/birch). The remaining 180 pooled units include 36 observations of the second harvest from DE1 and ES2. The new table retains all 510 units in 78 means across 13 seed lots, two gardens and three blocks.

- `population` gives the source code and `lot` preserves the original workbook label. `harvest` gives 2016 for DE1, ES2 and LT2 and 2017 for DE1.17 and ES2.17. We leave other years unspecified because those lots have no corresponding second crop in the experiment.
- `sampling` distinguishes separate maternal families in DE1, ES2 and LT2 from pooled lots. In 2016 each of these three populations had one unit per mother in every garden block, with 15, 20 and 20 mothers respectively. Each pooled lot has three units per block. The methods describe ES2.17 as pooled even though the family column contains 17. The field design changed between crop years.
- `units` is the number of experimental units averaged, each a grid of 16 cells. `source_rows` gives the 1-based worksheet row numbers, including the header as row 1. `weight_raw` is the mean of the recorded **SeedWeight (g-3)** numbers on the archived scale. The same lot mass repeats in each pooled unit. For the family samples, each maternal mean counts equally. The weights include empty seeds. Variation in the proportion of empty seeds could contribute to the association with emergence.
- `emergence_pct` is the unweighted mean of the recorded emergence percentages across units in a block. Averaging the three blocks weights every unit equally within a lot and garden. The authors adjusted sowing effort using population-level chamber germination. The workbook gives no actual sowing counts per unit. Percentages cannot establish how many seedlings a source contributed or how many seeds were at risk.

Germany's DE1 means for 2016 and 2017 round to the article's 3.25% and 0.01%. In Spain the 2016 DE1 unweighted mean across 45 workbook units is 0.81190%, while the article's Results give 0.95%. We retain the worksheet values. The 2017 DE1 rate in Spain was zero. Only one of nine pooled ES2.17 units in Spain recorded emergence. Removing the block with that unit leaves no 2017 emergence for this pair of populations in Spain and thus no defined composition.

## Rebuild

Use Python 3 with openpyxl (checked with Python 3.12.14 and openpyxl 3.1.5), from this directory.

```sh
python3 -B extract_lots.py --output rebuilt.csv
cmp lots.csv rebuilt.csv
```

The extractor verifies the workbook SHA-256 before reading it. Use `--input` followed by the original workbook path to avoid downloading again.
