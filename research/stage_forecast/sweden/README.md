# Swedish field sample and trait data

The study started with equal seed numbers from 200 natural inbred lines called accessions. In the spring 2013 sample after the second winter, the authors estimated relative representation from the frequencies of assigned accessions. They also estimated fecundity in eight separate common-garden site-years. Only NA and SR were locations in both designs.

Our forecasts use the **184 accessions** with all eight adult estimates and a laboratory seed measurement. The source removed two potential native outliers, Bar 1 (9332) and Vår2-6 (7517), from the frequency file. Among the remaining 198, twelve lack at least one adult estimate and two more lack the lab measurement. The spring counts come from multiplying each published frequency by the sample size stated in the paper. All 792 values are within one millionth of an integer. The script checks the sums and normalizes frequencies on each retained set.

The adult values are the authors’ fitted accession effects (BLUPs) on log-transformed mature stem image area, their fecundity proxy. They excluded plants with no stem or only fragments. The spring sample reflects earlier survival, possible dormancy, recruitment, competition, sampling and reproduction. Native plants indistinguishable from the experimental material may remain, especially at ST. Differences in geography, relatedness, trait measurement and the years of observation also matter. A forecast gain cannot isolate an effect of seed size or the timing of selection.

Of 715 assigned samples, we retained 164 of 171 at NA, 192 of 199 at NB, 197 of 208 at SR and 134 of 137 at ST. We excluded spring observations from lines without complete predictors. In the results, NA is a site code. When using pandas, read the score tables with `keep_default_na=False`. In the original measurement tables `NA` can also mark missing observations.

## Sources and checks

[Benjamin Brachi and colleagues, *Life-history trade-offs explain local adaptation in Arabidopsis thaliana*, eLife, version of record 10 November 2026](https://elifesciences.org/articles/107477) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). These public source tables are included with abbreviated filenames. The seed-size measurements in the lab column originate with [Clauw et al.](https://doi.org/10.1101/2022.02.15.480488).

| File | Source | Use |
|---|---|---|
| [fig1.csv](fig1.csv) | [Figure 1 data 1](https://cdn.elifesciences.org/articles/107477/elife-107477-fig1-data1-v1.csv) | Accession identifiers and region |
| [fig9.csv](fig9.csv) | [Figure 9 data 1](https://cdn.elifesciences.org/articles/107477/elife-107477-fig9-data1-v1.csv) | Eight estimates per accession where reported |
| [fig13.csv](fig13.csv) | [Figure 13 data 1](https://cdn.elifesciences.org/articles/107477/elife-107477-fig13-data1-v1.csv) | Four site frequencies. Only line endings changed to LF |
| [fig15.csv](fig15.csv) | [Figure 15 data 1](https://cdn.elifesciences.org/articles/107477/elife-107477-fig15-data1-v1.csv) | Lab and field seed measurements |

[Input checksums](../inputs.sha256) cover the four files as bundled. The Figure 13 CSV originally had SHA-256 `ab8d459858d02d8882878aa53c727364169529bc5e408ee65b7bebb8dfb81edd` before line ending normalization.
