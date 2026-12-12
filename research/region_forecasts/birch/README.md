# Silver birch field emergence

Solé-Medina, A., K. Heer, L. Opgenoorth, P. Kaldewey, D. Danusevicius, E. Notivol, J. J. Robledo-Arnuncio and J. A. Ramírez-Valiente (2020). *Genetic variation in early fitness traits across European populations of silver birch (Betula pendula).* [Dataset](https://doi.org/10.5281/zenodo.3865211), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Article](https://doi.org/10.1093/aobpla/plaa019), [open methods and results](https://pmc.ncbi.nlm.nih.gov/articles/PMC7320878/).

Run `python extract_birch.py` with Python 3 and openpyxl. To use a local original, pass `--input "3865211/Data_Solé-Medina et al AoBPlants.xlsx"`. The extractor checks the SHA-256 of the archived workbook before reading it.

The derived file `birch_field.csv` selects 330 of 510 rows from the sheet **Emergence&Survival**. Column names have been standardized, source worksheet row numbers added and missing survival kept blank. The field experiment retained maternal identity for only the 2016 lots from ES2 in Spain (20 mothers), DE1 in Germany (15) and LT2 in Lithuania (20). The other lots were pooled. A family entry of 17 in the ES2.17 lot does not qualify it as an additional mother. The key `family_id` combines population and original family text. Codes 7 and M7 are distinct.

Each mother occurs once per block in each of two field gardens, with three blocks per garden. One row represents a randomized unit of 16 cells. The measurements span spring to November 2018. The third garden in Lithuania had no emergence and has no rows in the sheet. Spain had no final survivors and has no archived survival percentages. The extractor leaves those entries missing.

- `seed_weight_raw` preserves the workbook's **SeedWeight (g-3)** scale, with no conversion. It is a family mean measured from a seed lot containing both filled and empty seeds. A heavier lot can reflect a greater fraction of filled seeds. Each family has one measurement repeated across its six units.
- `emergence_pct` and `survival_pct` preserve the archived percentages. The latter is conditional on emergence. Counts and sowing denominators for each unit are absent. The paper describes adjusted sowing quantities using population germination estimates. Do not back-calculate binomial counts.
- `garden`, `block`, `column` and `row` retain the field design. The script checks the complete 55 × 2 × 3 crossing.
