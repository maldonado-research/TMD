# Scarlet monkeyflower across two collections

Emma E. Vtipil and Seema N. Sheth, *A resurrection study reveals limited evolution of phenology in response to recent climate change across the geographic range of the scarlet monkeyflower*, Ecology and Evolution 10 (2020), 14165–14177. [Article](https://doi.org/10.1002/ece3.7011) · [Open methods and Appendix A](https://pmc.ncbi.nlm.nih.gov/articles/PMC7771151/) · [Dryad data](https://doi.org/10.5061/dryad.bvq83bk72) · [Zenodo mirror](https://zenodo.org/records/4450771) · [Data dedication, CC0](https://creativecommons.org/publicdomain/zero/1.0/)

## What is repeated

In fall 2010 and 2017 the authors collected seed families from the same six wild populations of *Mimulus cardinalis*, with two populations in each of three regions. Each family corresponds to one maternal plant in one collection. The repeated label across collections is the **population**. No archive key establishes which mothers are related across years. Both collections were assessed in the same greenhouse in May 2018. Thus collection year also changes storage duration and maternal context. Comparing the two years cannot isolate genetic change or test performance at an independent field destination.

Each pot represented one family. The authors recorded visible cotyledon emergence during the first four weeks. They later thinned seedlings to one per pot. The separate phenology file describes those plants, so its germination-time entries should not be used to count initial emergence.

## Derivation of families.csv

- Join the original `Trays_May2018.csv` to `Germination_toothpick_codes.csv` using randomized tray number and cell position. All 1,765 original positions match one to one. Each family has a unique `Plant_ID` in `Trays_May2018.csv` and `cardinalis_resurrection_phenology_data.csv`. Population, region, year and original ID components agree for all links.
- `family` retains the original Plant_ID. Population prefixes N, C and S indicate northern edge, center and southern edge. The year is the collection cohort. The tray and cell columns give the **initial** randomized tray (1–56) and cell ID. The phenology file uses positions after plants were spread out and cannot substitute for the initial tray map. All trays span both years. Fifty-three trays contain one population and three contain two. The manuscript describes three benches. The archived `old_bench` field retained as `bench` has only labels 2 and 3, and can differ within the same initial tray. It is unsuitable as a reliable initial assignment.
- `seeds` gives the design count of three per family. Following the authors' `02_germination_success_analysis.R`, `germinated` counts nonblank T1, T2 and T3 markers. The source README identifies T4 as occasional accidental fourth seedlings. All 46 T4 records have T1–T3 filled and are flagged in `fourth`, excluded from the nominal counts. The totals reproduce all 12 population-by-cohort rows of [Table A1](https://pmc.ncbi.nlm.nih.gov/articles/PMC7771151/table/ece37011-tbl-0002/), including 5,295 nominal seeds, 4,313 emergences and 1,609 families with at least one emergence.
- `number_weighed`, `mass_ug` and `mean_mass_ug` give the number weighed, combined mass and mean mass per seed in micrograms for 350 families, 28–30 per population and collection. The measured batches covered 7,043 seeds, 14–23 per family. Each published mean agrees with mass divided by number to within 0.000000005 micrograms. The means describe maternal families. No measurement identifies the mass of a particular seed that germinated. Blank fields preserve unmeasured values.
- **Mass coverage depends on observed outcomes.** All 350 families with recorded mass had at least one emergence and a recorded germination time. None of the 156 families with zero emergence had recorded mass. The file alone cannot establish the reason. A comparison restricted to weighed families conditions on successful emergence. A population mean of the observed masses may also be unrepresentative. If the same families contribute to a mean used as a predictor and to the outcome being predicted, the selection of measured families can leak outcome information. Use disjoint records when possible and distinguish between-family and between-population predictions.

Two recent sources provide methodological context. [Ravoth et al. (2026)](https://doi.org/10.1002/ece3.73101) examined age-related biases in a different species, *Brassica rapa*. [Pennington et al. (2026)](https://doi.org/10.1002/ajb2.70214) reviewed 61 plant resurrection studies and meta-analyzed 46. Neither supplies a correction factor for this panel.

## Rebuild

Run the following from this directory using Python 3 and the standard library.

```sh
python3 extract_monkeyflower.py --output rebuilt.csv
cmp families.csv rebuilt.csv
```

For offline extraction, add `--input cardinalis_phenology_Ecol_and_Evol.zip` to the Python command. The extractor checks the ZIP against SHA-256 `31bcddd033d8f0dbe86b211e1579710a1358c0546d350b6b0e9039f7f4709fb9`. The derived table has SHA-256 `7444ff1b10deb4ad08b719af4976c6da60994ce99444d16979a26488595edc67`.
