# What does a spring field sample tell us about seed size and adult fecundity?

**At all four sites, average seed-size rank was higher in the spring sample than at the start.** This relationship was stronger than the corresponding relationship with adult fecundity in 28 of 32 comparisons. The four exceptions were all at one site, SR. These comparisons reuse accessions and sites. Counting them as 32 independent trials would overstate the evidence.

[**Brachi et al. (2026)**](https://doi.org/10.7554/eLife.107477.3) already reported that Swedish beach accessions had low fecundity in common gardens, large seeds and high representation after a full life cycle. We ask a narrower question across individual accessions and quantify how missing values could change the answer. This exploratory comparison was motivated by the published findings.

![Seed size ranks above all eight adult estimates in NA, NB and ST, and four of eight in SR.](ranks.png)

## Two draws from the same roster

The study started with equal seed numbers from 200 natural inbred lines called accessions. In the spring 2013 sample after the second winter, the authors estimated relative representation from the frequencies of assigned accessions. They also estimated fecundity in eight separate common-garden site-years. Only NA and SR were locations in both designs.

Draw one accession according to its observed spring frequency and one independently, uniformly from the starting roster. How often is the trait larger for the spring draw? Give half credit to equal values, including the same accession drawn twice. A score of 50% means no average shift in rank. For each comparison both draws use the same roster. Accessions absent in spring remain eligible for the uniform draw.

| Selection site | Spring counts retained out of assigned sample | Lab seed size | Eight adult scores, range | Seed score higher |
|---|---:|---:|---:|---:|
| NA | 164 / 171 | 72.42% | 36.55–50.91% | 8 / 8 |
| NB | 192 / 199 | 57.09% | 43.01–53.47% | 8 / 8 |
| SR | 197 / 208 | 51.90% | 43.49–55.07% | 4 / 8 |
| ST | 134 / 137 | 68.33% | 37.41–54.48% | 8 / 8 |

The rows use the **184 accessions** with all eight adult estimates and a laboratory seed measurement. The source removed two potential native outliers, Bar 1 (9332) and Vår2-6 (7517), from the frequency file. Among the remaining 198, twelve lack at least one adult estimate and two more lack the lab measurement. The spring counts come from multiplying each published frequency by the sample size stated in the paper. All 792 values are within one millionth of an integer. The script checks the sums and normalizes frequencies on each retained set.

The adult values are the authors’ fitted accession effects (BLUPs) on log-transformed mature stem image area, their fecundity proxy. They excluded plants with no stem or only fragments. The spring sample reflects earlier survival, possible dormancy, recruitment, competition, sampling and reproduction. Native plants indistinguishable from the experimental material may remain, especially at ST. Differences in geography, relatedness, trait measurement and the years of observation also matter. A rank difference cannot isolate an effect of seed size or the timing of selection.

## Exactly 27 or 28 comparisons favor laboratory seed size on all 198 accessions

For a roster of size $n$, write $w_i$ for the observed spring count and $W$ for the sum of counts. Pairing the two possible orders of each distinct pair gives

$$
U(x)=\frac12 + \frac{\sum_{i<j}(w_i-w_j)\,\mathrm{sign}(x_i-x_j)}{2nW}.
$$

Each pair involving a missing trait contributes between $-|w_i-w_j|$ and $+|w_i-w_j|$ to the numerator of the second term. Summing these bounds gives an interval for each trait score. Any laboratory lower bound above the adult upper bound establishes a comparison for *every* assignment. Reversing the test establishes the opposite ordering. This allows mutually incompatible pairwise orders and therefore can be conservative.

* Laboratory seed size must rank higher in **27** comparisons. Adult fecundity must rank higher in **four**, all at SR, for its two local and both SU garden estimates.
* The remaining comparison pairs spring SR with the NA 2011 garden. Filling each trait’s missing entries with its own observed minimum yields 52.29% for seed size and 52.50% for the garden estimate. Filling with observed maxima gives 51.29% and 50.99%, respectively. Both overall counts are attainable. This establishes a sharp bound on the count even though individual intervals can be conservative.

The calculation fixes the 198 identities, the recorded frequencies and the observed fitted trait values. Missing ranks are allowed to vary without refitting the original models. Some adult effects could be undefined if there were no measured plants. The bounds describe hypothetical completions. They do not include uncertainty in sampling or in the authors’ fitted values.

## What changes under other comparisons?

Removing the single most frequent retained accession separately at each site gives 26 of 32. Comparing each spring draw to an accession drawn uniformly from its own broad northern, central or southern source region gives 32 of 32. These regions leave substantial population structure unresolved. In the 181 accessions also measured for field seed size, the field measurement scores higher than the adult estimate in 32 comparisons and the laboratory measurement in 28. The field and lab measurements share accessions, and the comparison is exploratory. [All site and trait scores](results.json)

## Sources and checks

[Benjamin Brachi and colleagues, *Life-history trade-offs explain local adaptation in Arabidopsis thaliana*, eLife, version of record 10 November 2026](https://elifesciences.org/articles/107477) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). These public source tables are included with abbreviated filenames. The seed-size measurements in the lab column originate with [Clauw et al.](https://doi.org/10.1101/2022.02.15.480488).

| File | Source | Use |
|---|---|---|
| [fig1.csv](fig1.csv) | [Figure 1 data 1](https://cdn.elifesciences.org/articles/107477/elife-107477-fig1-data1-v1.csv) | Accession identifiers and region |
| [fig9.csv](fig9.csv) | [Figure 9 data 1](https://cdn.elifesciences.org/articles/107477/elife-107477-fig9-data1-v1.csv) | Eight estimates per accession where reported |
| [fig13.csv](fig13.csv) | [Figure 13 data 1](https://cdn.elifesciences.org/articles/107477/elife-107477-fig13-data1-v1.csv) | Four site frequencies. Only line endings changed to LF |
| [fig15.csv](fig15.csv) | [Figure 15 data 1](https://cdn.elifesciences.org/articles/107477/elife-107477-fig15-data1-v1.csv) | Lab and field seed measurements |

Run `python3 -B rank.py` for JSON and `python3 -B check.py` to check all 36 common-roster scores using sorted midranks and the printed frequencies directly. [rank.py](rank.py) pins the SHA-256 digests after line-ending normalization. The original Figure 13 file has SHA-256 `ab8d459858d02d8882878aa53c727364169529bc5e408ee65b7bebb8dfb81edd`. Use `python3 -B draw_ranks.py` with Matplotlib to redraw the figure.
