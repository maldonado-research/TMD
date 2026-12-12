# How selection changes the mix of individuals we observe

**Mutation by Natural Dominance · Research report and methods supplement 0.16.0 · Ricardo Maldonado · 11 December 2026 Pacific**

Which measurement helps us anticipate the next stage of a population’s history? [The previous report](https://doi.org/10.5281/zenodo.24429958) asked how well parental measurements predict inheritance. This study follows the question into survival and reproduction using published field observations.

Two studies of *Arabidopsis thaliana* give a reason to distinguish the number of changes in a lineage from the traits expressed at a particular stage.

* **United States.** In 20 lines matched by published numbers, a forecast based on private substitution count per accessible base increased mean squared error for fruit production by **11.7% in Michigan and 11.3% in Virginia** relative to using the other lines’ mean. The match assumes continuity of the published identifiers.
* **Sweden.** In 184 different accessions, spring representation aligned more closely by rank with laboratory seed size than with an adult fecundity estimate in **28 of 32 comparisons**. Allowing arbitrary ranks for missing trait values on the full 198-accession roster gives exactly **27 or 28**. All four clear exceptions occur at one site.

The studies have different designs and populations. The Swedish analysis is descriptive. It does not test a seed-size forecast on the US lines. Both analyses are exploratory and neither identifies a process that generates mutations.

## A comparison across life stages

![Eight garden fecundity scores and one seed size score at each of four Swedish sites. All eight adult estimates score below seed size at three sites.](sweden/ranks.png)

[Brachi et al. (2026)](https://doi.org/10.7554/eLife.107477.3) began with equal seed numbers per accession. They reported unexpectedly strong field representation of beach accessions despite low fecundity in common gardens. Our calculation uses two draws from the same list. The first follows a site's recorded spring frequencies. The second samples the starting list uniformly. The score is the chance that the first has the higher trait value, with half credit for ties.

At site NA the seed-size score is **72.4%**. The highest of eight adult fecundity scores is **50.9%**. At SR the corresponding numbers are **51.9% and 55.1%**. Four sites paired with eight garden estimates give 32 dependent comparisons. Deleting the most abundant accession per site leaves 26 favoring lab seed size. The 27–28 bound instead keeps all published frequencies fixed and varies missing trait ranks alone. [Source tables, mathematical bounds and robustness checks](sweden/README.md)

Adult fecundity was estimated from images of mature stems, excluding plants without a usable stem. The spring sample also reflects earlier stages, dormancy, competition and possible native plants. An adult measure can describe the plants that reached maturity accurately while omitting the stage that determined who reached it.

## Two tests with held-out outcomes

![Prediction errors increase on average in both Arabidopsis sites. Historical retention improves the peppered moth forecast in four of six years.](selection_stages.png)

In panel A each line’s bar is its reduction in squared error divided by the **total** baseline squared error at that site, times 100. The bars sum to the percentage reduction at the site. Panel B shows separate annual differences on a different scale.

### Can we use mutation counts to predict fruit production?

We linked the [0.14.0 substitution benchmark](https://doi.org/10.5281/zenodo.24427842) from [Weng et al.](https://doi.org/10.1534/genetics.118.301721) to [Roles et al.](https://doi.org/10.1111/evo.12913) field means. There were 46 matching line numbers overall and 20 of the 48 lines in the intended subset. Those 20 account for 402 private single-nucleotide substitutions. Each forecast uses 19 lines for training and one for testing, separately at each site. The outcome includes zero fruit from seeds that failed to germinate or plants that failed to flower.

| Site | Observed outcomes | Mean-only squared error | Linear model squared error | Lines improved |
|---|---:|---:|---:|---:|
| Michigan | 2,792 / 2,800 | 0.12238 | 0.13664 | 10 / 20 |
| Virginia | 2,800 / 2,800 | 118.81962 | 132.25062 | 8 / 20 |

Squared errors are averages across lines in squared fruits per seed with known outcome. The direction held on the larger 46-line roster. Removing line 114 flipped the result in Michigan. No single deletion flipped Virginia. Both conclusions can change under some two-label swaps. The individual Dryad table required authentication. The journal's published raw means, sample sizes and integer constraints uniquely determine the aggregate line totals under the stated rounding. The studies document shared material without independently establishing every match. [Field reconstruction and limitations](arabidopsis/README.md)

**A sharp check on missing harvests.** Eight Michigan flowering plants in these lines went missing before harvest. If each produced between zero and 54 fruits, the count-based model still loses for every allocation. At a cap of 55, assigning 55 fruits to each of four specific plants and zero to the others can reverse the sign. With only a total budget, 89 fruits on one specific plant suffice and no allocation of 88 suffices. These are separate hypothetical constraints. We derived the bounds from the quadratic form of the held-out error difference and verified both by refitting the models with exact arithmetic. [Proof and attaining allocations](harvest/README.md)

### Does differential retention help forecast another year?

Using peppered moth observations from [Cook et al.](https://doi.org/10.1098/rsbl.2011.1136), we forecast the fraction of melanics among moths still present four hours after sunrise. Adjusting the release mix using retention measured in the other five years reduced mean Brier loss by **0.00002957**, about 0.05%. Using earlier years only gave a gain of 0.00001179.

The pooled retention difference and the prediction gain have different sensitivity. It takes 28 hypothetical melanic absence-to-presence changes to erase the pooled deficit. Five such changes concentrated in 2003 can erase the average forecast gain after refitting. This calculation tests a possible recording discrepancy. It does not estimate how often a disappearance was mistaken for predation. [All six years and conditional association test](moths/README.md)

## Three ways the word “dominant” can mislead

| Question | What the observations support |
|---|---|
| Which finches survived most often? | In the [2016 medium ground finch table](finches/README.md), SS had the highest recorded survival fraction (14/19), but LS contributed the most survivors (17/37). The published small-beak-associated marker shift from 70/142 copies to 45/74 crossed half. Our exact test keeping both copies in each bird gives a two-sided tail of 0.00669 under exchangeable survival labels. Unknown inclusion rates and differing published survival margins limit extrapolation. |
| Which wildflower color contributed disproportionately to the seed crop? | Over seven productive years, the estimated share of seeds produced by blue mothers exceeded their flowering share by 3.13 percentage points with equal year weights. Weighting by annual seed output gave −0.77 points. Both signs persist after deleting any year. [Maternal color and weighting](linanthus/README.md) |
| Which genetic measure predicted fox outcomes? | In 28 selected [Arctic foxes](foxes/README.md), adding a homozygous predicted loss-of-function proportion to heterozygosity reduced squared error for lifetime cub counts by 5.94% but worsened first-year survival error by 5.35%. Two influential animals could each erase the cub-count gain. Counts assign zero to 14 presumed pre-reproductive deaths. Family holdouts were unavailable. |

## What this changes for the hypothesis

Here natural dominance means the propensity to contribute to a **specified heritable outcome in a specified context**. Mendelian dominance describes a heterozygote's phenotype. A majority of observed individuals, a high conditional survival rate and a large share of descendants are different quantities.

For two categories with starting share $q$ and relative retention $r$, the final share $p$ satisfies

$$
\frac{p}{1-p}=\frac{q}{1-q}r.
$$

Crossing half requires $r>(1-q)/q$. If the two categories differ in observation probability, their relative detection also multiplies the odds. This familiar identity reconstructs an outcome once its components are known. Its predictive value depends on measuring those components independently of the outcome being predicted. The moth test asks whether an estimate from other years travels. The plant test asks whether the number of private substitutions alone is useful. Neither result establishes a mutation mechanism or a universal selection law.

**A testable next hypothesis** is that a measurement taken before adult reproduction adds predictive information about later lineage representation beyond adult fecundity and starting share. The strongest challenge is an independent population with the same families followed through establishment, adult reproduction and the next census. Fix the prediction rule before reading that census, hold out whole sites and families, and compare the same outcome with and without the early measurement. Consistently equal or higher prediction error would count against that extension. In Sweden, site SR already argues against a universal ranking of the two traits.

Two other 2026 studies inform that choice. [Shaw et al.](https://doi.org/10.1093/evlett/qrag013) separated differences between years from changes across generations in wild plants. [Tan et al.](https://doi.org/10.1111/eva.70252) found that genome-wide homozygosity outperformed a realized-load measure in predicting reproductive success in hihi. They motivate the environmental and genetic comparisons here. Their observations are separate from our scored datasets.

## Analysis history and reproduction

[Design recorded before the comparative scores](https://github.com/maldonado-research/TMD/blob/88a0d08d887ca1de650cecd8e114795490d228d2/research/selection_stages/DESIGN.md) · [Local copy](DESIGN.md). This is a retrospective reanalysis of known findings. The design specified the finch and moth analyses and a conditional plant test. The US plant result assumes the lineage match described above. The Swedish, wildflower and fox comparisons, label swaps, deletions, and missing-data bounds are exploratory. The literature review was targeted. No biological validation or mathematical priority is claimed.

From the root of the repository or the extracted ZIP, use Python 3.10 or later and a POSIX shell. The numeric replay needs only the Python standard library and the included tables.

```sh
sh research/selection_stages/replay.sh
```

To regenerate the two figures separately, run `python3 research/selection_stages/draw.py` and `python3 research/selection_stages/sweden/draw_ranks.py` with Matplotlib (tested with 3.10.8). Source notes in the linked directories document transcription, hashes, attribution, alternative calculations and any additional software for checking original downloads. The archive includes derived tables and the licensed Swedish source files. Original sources retain their terms. AI assisted with literature retrieval, analysis, software, verification and drafting. The work has not undergone independent peer review.
