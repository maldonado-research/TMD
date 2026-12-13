# Does seedling emergence follow the population or the harvest?

**Mutation by Natural Dominance · Research report and methods supplement 0.19.0 · Ricardo Maldonado · 13 December 2026 Pacific**

**A record from the same harvest predicted the mix of seedlings better in all five comparisons.** For eight cork oak origins and six scarlet monkeyflower populations, we predicted the later harvest from seeds assessed elsewhere in the same study. An earlier harvest of the same populations was a poorer guide. Adjusting the earlier prediction in proportion to each source's change in seed mass made it worse in all five cases.

The result is specific to predicting **relative** rates. It gives limited support to the idea that a source's apparent advantage can depend on the particular batch observed. It cannot distinguish seed age, storage, maternal conditions, observation practices and genetic change. All the plants came from existing sources. These data cannot establish how mutations arise or whether genetic dominance caused the differences.

![In three oak settings and two monkeyflower tray groups the same harvest outperforms even the best blend of earlier rates and equal shares. For rockcress the range of scores for a first appearance includes both signs.](harvests.png)

## Two tests specified before scoring

[Version 0.18.0](https://doi.org/10.5281/zenodo.25135974) asked whether seed mass adds information when the same lots have already been observed elsewhere. A natural follow-up is whether those records carry over to a different harvest. We used two published datasets with the same source populations in two collection years. The [analysis plan](https://github.com/maldonado-research/TMD/blob/f0081b83212887df30d2a63a2875b4a556fce9e8/research/harvest_forecasts/DESIGN.md) and [source caveats and extra checks](https://github.com/maldonado-research/TMD/blob/c2d45e93bfc1d8342e38288710e23889125a39b7/research/harvest_forecasts/AUDIT.md) were recorded before scoring. The underlying articles, sample structure, some records and aggregate outcomes were already known. This was a retrospective test.

Consider sowing equal numbers from each population. What fraction of all germinations or emergences would come from each one? We divided each observed source rate by the sum of source rates to define that target. We held out one temperature setting in oak or one set of trays in monkeyflower. We computed the source rates on the remaining settings separately by harvest and normalized them the same way. Each forecast gave half its weight to those normalized rates and half to equal shares. For the mass adjustment, we multiplied the older forecast for each population by its later mean mass divided by its earlier mean mass, then normalized again.

| Later harvest, gain in log score | Same vs earlier harvest | Same vs equal | Earlier vs equal | Mass adjustment vs earlier |
|---|---:|---:|---:|---:|
| Cork oak, 2022 | +0.04866 | +0.00801 | −0.04065 | −0.00518 |
| Scarlet monkeyflower, 2017 | +0.01101 | +0.00354 | −0.00747 | −0.00336 |

Positive means the first forecast gave greater geometric mean probability to the observed mix. A gain of 0.04866 nats corresponds to about 5% higher geometric mean assigned probability. It does not imply 5% more seedlings. The gain over equal shares is much smaller. Scores are averaged equally over held-out settings within each study. Both the log score and the Brier score, which measures squared probability error, favored the same harvest and disfavored the mass correction on average in both studies. The first prediction passed the specified two-study sign check. The second failed.

[All comparisons](summary.csv) · [Individual settings](folds.csv) · [Source rates and predictions](predictions.csv) · [Undefined targets](undefined.csv)

## Could a different weight on the older harvest close the gap?

**Even with the answer in hand, no mixture of earlier-harvest rates and equal shares matched the fixed same-harvest forecast in any of these five comparisons.** In this exploratory check, the older forecast gets its own best weight for each held-out setting. The later forecast keeps the original 50% weight. This gives the older forecast an advantage that would be unavailable before observing the answers.

| Held-out setting | Fixed same harvest vs equal | Best earlier vs equal | Best weight on earlier rates | Remaining gap |
|---|---:|---:|---:|---:|
| Oak, 15°C day | +0.00826 | +0.00511 | 14.12% | +0.00315 |
| Oak, 20°C day | +0.00699 | +0.00206 | 6.64% | +0.00494 |
| Oak, 25°C day | +0.00878 | +0.00458 | 13.01% | +0.00420 |
| Monkeyflower, even trays | +0.00375 | 0 | 0% | +0.00375 |
| Monkeyflower, odd trays | +0.00332 | 0 | 0% | +0.00332 |

The [mathematical notes](MATH.md) derive a bound over **all** weights from zero to one. With one common weight per study, the best earlier-harvest share was 10.37% in oak and zero in monkeyflower. Adding the older rates to an already optimized blend of same-harvest rates and equal shares did not improve either full-panel mean. The latter conclusion is fragile. Omitting FUE, LAL or TUS individually in oak or S2 in monkeyflower gave a positive slope toward the older rates. The simpler five-case finding survived every single-population omission.

These are bounds for a stated forecast family on the observed records. They are not confidence intervals, estimates of optimal future weights or tests of every possible model. The five comparisons reuse observations, and there are only two collection years in each dataset. No significance test treats the settings or individual seeds as independent replications.

[Per-setting bounds](setting_limits.csv) · [Common weights and slope checks](mixtures.csv) · [Mass adjustment curves](curves.csv)

## What changed between harvests?

### Cork oak

[Benito Garzón et al. (2026)](https://doi.org/10.1186/s13595-026-01368-0) released [OptGERM](https://doi.org/10.5281/zenodo.22043408). We matched eight origins by code, name and location. The archived flags show 257 germinations among 628 records in the 2021 collection and 801 among 961 in 2022. The three temperature settings are at one facility. The older records repeat maternal mean mass, while most later measurements are individual. We counted the overlapping original studies only once.

In the six shared European origins, storage spanned 83–107 days in the earlier collection and 2–22 days in the later one. Of the recorded successes, 145 in 2021 and 85 in 2022 carry the sowing date. Such events cannot show a response to subsequent chamber conditions. The published 2022 percentages also differ from pooled archive flags. We analyze the flags and document these discrepancies in the [source audit](oak/README.md).

* Removing sowing-day successes from both numerator and denominator left a same-harvest advantage of +0.03371 nats. Removing the two Tunisian origins instead left +0.01256.
* Using only mass records from the reference settings still gave a loss of 0.00597 for the mass adjustment. The result depends on which sources and forecasts enter. Removing FER or LAL separately changed the sign, as did putting 90% of the initial forecast on historical rates. At 90% the adjusted forecast still lost to equal shares.
* A partial correction, raising the mass ratio to a power near 0.42, would have gained 0.00662 over the older forecast in hindsight. This would still fall below equal shares. After excluding sowing-day successes **no positive power** improved that comparison.
* Switching the direction to predict 2021 gave a same-harvest advantage of +0.17224 and a mass adjustment gain of +0.04770. That reversal for mass is a reason to report the direction of transfer.

### Scarlet monkeyflower

[Vtipil and Sheth (2020)](https://doi.org/10.1002/ece3.7011) collected seed families at six populations in 2010 and 2017 and assessed both collections in one greenhouse in 2018. We reconstructed 4,313 emergences from 5,295 nominal seeds in 1,765 family pots. Odd and even tray numbers partition the pots. These are two groups in a shared study, with 53 of 56 trays containing a single population. We cannot separate population from all tray effects.

Only 350 families had seed mass records. **Every weighed family had at least one emergence.** None of the 156 families with no emergence had a weight. This threatens any forecast that uses the mean weight of families selected from the very pots it aims to predict. Using mass only from reference trays for both years made the correction lose 0.00558 nats. Splitting trays into halves instead of odd and even and using only reference mass gave a loss of 0.00525. This second split raised the minimum number of weighed families per reference cell from one to seven. In both checks the initial slope was negative, ruling out a benefit from any positive power of the mass ratio on this path.

How much could unmeasured mass matter? In an exploratory sensitivity test we allowed the unweighed families' mean mass to differ from the weighed families' mean separately in each population and year. At a common allowance of about **1.35%**, a favorable arrangement could bring the main correction to a tie. If only the families with zero emergences differed and the other unweighed families matched the measured mean, the threshold rose to **10.71%**. The data do not establish either arrangement. These thresholds concern the effect of missing measurements on a particular forecast. They cannot measure the actual bias.

[Data and linkage](monkeyflower/README.md) · [Missing-mass limits](selection.csv) · [Derivation](MATH.md)

## Two smaller comparisons

**Silver birch.** [Solé-Medina et al. (2020)](https://doi.org/10.1093/aobpla/plaa019) included only two origins in both harvests. Across Germany and Spain, the same harvest gained +0.83958 over the earlier one. The proportional mass adjustment gained +0.47520 but still lost 0.09190 to equal shares. One block accounts for all observed emergence of the later harvest in Spain. Omitting it leaves no composition to score there. The archive lacks exact sowing denominators and switches from separate families to pooled lots. This example shows why a large gain over a weak comparison can mislead. [Source notes](birch/README.md)

**Rockcress.** In [Wadgymar et al. (2018)](https://doi.org/10.1086/700097) each of 15 family labels has a different mother in each of six field environments. For a given maternal garden we compared two mothers of each family raised under different snow treatments. We predicted the mix of families in each offspring garden from the two other offspring gardens. Here the distinction is between mothers of a shared family label. A source label need not identify an identical genotype.

Across 18 comparisons, the same mother's record beat the other mother's record every time for 2016 germination, gaining +0.11753 on average. The sibling mass ratio helped in 16 cases, gaining +0.04753. For the 2017 live outcome, one group had no survivors. The corresponding gains across the other 17 groups were +0.08985 and +0.05644. For the exploratory comparison using greenhouse parental-generation controls as the alternative, the same-mother gains were +0.12614 and +0.10570. Those controls also differ in production environment and potentially seed age. Mass was measured on siblings after field planting. [Batch and generation linkage](rockcress/README.md)

### Did the best forecast for all germinations also predict who came first?

From 8,414 field records we formed groups by offspring garden, block and maternal setting. We used the explicit germination flag before looking at dates. Some failures carry a placeholder date that also occurs for a real germination. Of 576 groups, 92 had no germination. In the remaining 484, there were 287 ties on the earliest known date and 12 undated germinations in 11 groups. Combining these possibilities left **289 groups with multiple possible first families**.

| Gain over the other mother's forecast | All germinations | Equal chance among possible first seeds | Lowest first score | Highest first score |
|---|---:|---:|---:|---:|
| Same mother | +0.13443 | +0.14337 | −0.05721 | +0.35056 |
| Other mother adjusted by mass ratio | +0.05856 | +0.06326 | −0.08732 | +0.22314 |

This table accounts for the number of starts per family within each block. It gives each informative block equal weight within its maternal setting and offspring garden, then gives those 18 combinations equal weight. That differs from the earlier site comparison. A single admissible choice of first family in every group makes both gains negative at once (−0.04415 and −0.06237). The positive averages under equal chances reflect one assumption about unresolved order. **The records do not determine which forecast was better for first appearances.** Even an exact first recorded appearance would not identify a mutation's time of origin.

[Block results and joint choice](blocks.csv) · [Empty groups](empty.csv) · [Cell averages](cells.csv) · [First appearance limits](first_summary.csv)

## Implications and next test

For Mutation by Natural Dominance, the practical distinction is between an advantage of a source that persists across harvests, a difference shared by members of a batch, and the order in which events become observable. Treating any one of these as a direct measure of the others would overstate the evidence. The two studies favor using records from the same harvest when available. They do not show that a mass change explains why the source shares shifted.

A more discriminating test would use an archive with **at least three harvests** per population, seed mass measured across families regardless of later outcome, and comparable storage and observation schedules. Estimate the weighting of past records using only earlier collections. Then compare it with equal shares and a same-harvest forecast in the untouched final collection, reporting the information required for each. Separate a first-appearance claim from an endpoint claim whenever the date resolution permits. Recent work on [seed age in resurrection studies](https://doi.org/10.1002/ece3.73101) and a [2026 synthesis](https://doi.org/10.1002/ajb2.70214) provides context for controlling age and storage. Neither supplies a correction for these data.

## Reproduction

[Study plan](DESIGN.md) · [Source amendments](AUDIT.md) · [Methods, proofs and file guide](MATH.md)

Run from the repository root or an extracted release archive with a POSIX shell, Python and NumPy. Tested with Python 3.12.14 and NumPy 2.3.5.

~~~sh
sh research/harvest_forecasts/replay.sh
~~~

The replay checks seven source digests, recomputes the tables and verifies the main identities. To regenerate tables, run forecast.py, limits.py and first.py in that order with the option `--write` from the study directory. Run `python3 -B draw.py` there with Matplotlib 3.10.8 to regenerate the figure. The four source notes document optional re-extraction. In rockcress, run extract_dates.py after extract_batches.py from the rockcress directory.

The optimized mixtures, the simultaneous choice of first families, the number of blocks needed to reverse a gain and the missing-mass bounds are exploratory. The sources were identified through targeted review. Original software is under MIT and original documentation under CC BY 4.0. Source data retain their respective licenses. AI assisted with literature review, data extraction, analysis, programming, verification and drafting. Separate implementations checked the arithmetic. This report has not undergone independent peer review.
