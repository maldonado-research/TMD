# Which flower color contributed more seeds per plant?

Blue-flowered *Linanthus parryae* plants averaged more seeds per plant in four of seven productive years at Pearblossom, California. White-flowered plants had the higher mean in the three years that together accounted for an estimated **92.9% of seed production**. This exploratory calculation asks how the maternal contribution changes when the question shifts from a typical productive year to the whole seed crop.

| Weight given to each year | Blue share of flowering plants | Estimated share of seeds from blue mothers | Within-year difference, averaged |
| --- | ---: | ---: | ---: |
| Equal | 12.69% | 15.82% | +3.13 percentage points |
| Proportional to estimated seed production | 11.76% | 11.00% | −0.77 percentage points |

The same weights apply to both columns within a row. In the second row the plant share gives the baseline expected for that crop if the two colors had equal seed production per plant within each year. Blue mothers remained a minority of the estimated crop in every year. The sign change concerns their representation relative to the starting share.

In 1993, blue mothers produced an estimated 22.30% of seeds from 10.4% of plants. That year contributed only 0.16% of the crop. In 1995, their share fell from 11.6% of plants to 10.51% of seeds, in a year accounting for 47.72% of output. Omitting any one year preserves both directions. The equal-year difference ranges from +1.67 to +3.97 points across the seven omissions, and the output-weighted difference ranges from −1.04 to −0.47 points.

## Source and transcription

Michael Turelli, Douglas W. Schemske and Paulette Bierzychudek (2001), [*Stable two-allele polymorphisms maintained by fluctuating fitnesses and seed banks*](https://doi.org/10.1111/j.0014-3820.2001.tb00651.x), *Evolution* 55, 1283–1298. See [Table 1 on page 1293](https://www.zoology.ubc.ca/let/pdfs/Turelli_et_al_2001.pdf#page=11), especially notes 1–5, and the description on pages 1291–1292. The authors credit [Schemske and Bierzychudek (2001)](https://doi.org/10.1111/j.0014-3820.2001.tb00650.x) for the field observations at Pearblossom site 1.

[table1.csv](table1.csv) contains the seven annual rows with nonzero seed set, dated 1988, 1989, 1991, 1992, 1993, 1995 and 1998. These are published aggregates. The 56 transcribed fields were checked against the PDF text. Its SHA-256 digest is `2e8e4ba2820eaaa87b9604832a95bbe3377c547d813aa927d6ddfd9e6cad2c6a`. The CSV uses the year, the two mean seed counts per plant, percentage of blue plants and plant density. Three extra columns preserve the authors’ printed overall mean, blue-to-white ratio and relative annual output for checks.

The authors counted plants on three 50 m × 1 m transects. Those transects supplied most of the plants for the seed measurements. The calculation assumes the color-specific means represent plants on the transects. It uses only years with a reported crop. The source’s “% blue seed” column estimates inheritance under a Hardy–Weinberg assumption and is excluded.

## Calculation and checks

Write `p` for the blue fraction of plants, `b` and `w` for the mean seeds per blue and white plant, and `d` for the census count labeled plant density. The estimated mean seeds per plant is `m = p b + (1 − p) w`. The estimated fraction of seeds produced by blue mothers is `q = p b / m`. A year's estimated seed output is `d m`. Average `100 (q − p)` with equal weights and again with weights proportional to `d m`.

Turelli and colleagues already reported that the mean blue-to-white ratio of seed production changes from 1.34 to 0.92 under this weighting. The replay reproduces both rounded ratios. It adds a comparison of maternal shares, omissions and sensitivity to rounding. Replacing reconstructed weights with the printed relative annual outputs changes the weighted difference by less than 0.001 percentage point.

The printed percentages and seed means have limited precision. Using them directly gives 295.69589 seeds per plant in 1991, compared with 295.71 in print, the largest discrepancy. For every row at least one integer split of the census is compatible with both the percentage and the printed mean at their stated precision. The analysis uses the printed percentages. Each reconstructed annual output divided by the mean output agrees with the source to three decimals.

Allowing ±0.05 percentage point in each plant percentage and ±0.005 seed in each color mean gives conservative enclosures of +3.000 to +3.267 points and −0.867 to −0.668 points, respectively. The replay bounds each share and each positive output separately, then bounds the weighted sum and its denominator. These intervals describe rounding alone. The table lacks the underlying plant-level variation needed to quantify sampling uncertainty.

A maternal flower color identifies which plants produced seeds. It leaves offspring genotype, paternal contribution, seed survival, dormancy and future recruitment unresolved. Blue flowers can occur in both heterozygotes and homozygotes. This example tests how annual weighting affects a descriptive comparison of existing forms. It provides no direct measurement of new mutations or their establishment.

## Offline replay

Run `python3 replay.py --check` in this directory to verify the input digest and compare all saved outputs, or `python3 replay.py` to regenerate them. Only the Python standard library is required. Arithmetic uses exact fractions until export. Extra digits support verification.

- [annual.csv](annual.csv) reports the within-year estimates and discrepancies from the printed checks.
- [summary.csv](summary.csv) reports the three weighting calculations. Rounding bounds apply to the first two.
- [omissions.csv](omissions.csv) recomputes both main quantities after removing each year in turn.
