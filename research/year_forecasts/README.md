# When does a local seed record improve a forecast?

**Mutation by Natural Dominance · Research report and methods supplement 0.20.0 · Ricardo Maldonado · 14 December 2026 Pacific**

A new seed assessment arrives from a forest district. Would a result from the same district help predict it? In Polish European beech, **one local record beat one random record from another district in 11 of 12 comparisons** within the same year and assessment method. Averaging records from two other districts beat the single local record in all 12. When both forecasts used two records, including a local record helped in 11 of 12.

This change in ranking has a mathematical explanation. Averaging reduces squared error. Its benefit can exceed the advantage of matching the source. A separate archive of a coastal dune plant lets us ask when more precise measurements reverse that ranking. The answer varied by harvest and substrate.

![One outside record usually lost to one local record in Poland. The mean of two outside records won in all twelve comparisons. In Iberodes, five rows switch from an outside pair to a local measurement as precision increases.](years.png)

## What carried over from earlier harvests?

[Version 0.19.0](https://doi.org/10.5281/zenodo.25163958) compared two harvests at a time. Here a source needs **at least two earlier harvests** before we forecast a later one. We asked two different questions. Which sources account for the largest **shares** under equal starting numbers? How accurately can we predict the **percentage** in another record? A poor share forecast can still give a useful estimate of a typical percentage.

[Fuchs et al. (2026)](https://doi.org/10.1016/j.foreco.2026.124344) examined seed mass, purity and viability across Poland. Their [October 2026 data release](https://doi.org/10.6084/m9.figshare.32346645.v1) allows us to test prediction across years. We recovered 5,405 fresh assessments in 353 districts, with mass reported for each. We kept germination, embryo staining and cutting assessments of filled seeds separate. The [source audit](poland/README.md) reconciles the 5,381 records in their temporal analysis. That subset excludes records lacking climate coverage. Both selections are included here.

For each method and harvest year we used districts with two or more earlier harvests assessed by the same method. We required at least ten eligible districts. We averaged records within years and then years within each district. Normalizing these averages to sum to one gives a forecast of relative rates. As in 0.19.0, we gave it half the weight and divided the rest equally among districts. The mass adjustment multiplied each share by the ratio of current to historical mean seed mass and renormalized. This second forecast needs current measurements. The calendar order concerns the year of collection. The archives do not always establish when results became available.

| Method and final eligible harvest | Districts | History vs equal | Latest alone at half weight vs equal | Learned history vs equal | Mass adjustment vs history |
|---|---:|---:|---:|---:|---:|
| Germination, 2015 | 67 | −0.00023 | −0.00151 | 0 | −0.00664 |
| Staining, 2024 | 11 | −0.00053 | −0.01966 | −0.00006 | −0.00063 |
| Cutting, 2022 | 32 | −0.00168 | −0.00132 | 0 | −0.00307 |

Positive log gains in nats favor the first forecast. The historical weight learned using only earlier eligible comparisons was zero for germination and cutting and 0.093 for staining in these final years. A zero weight reproduces equal shares. Many of the differences are small.

Across all **18 method-year comparisons**, the fixed historical forecast beat equal shares once, in staining in 2023. The proportional mass adjustment worsened all 18 predictions. Both log score and squared share error agree on those counts. The mass result persisted when we omitted eight records with spreadsheet repairs. Dropping one district at a time in the small 2024 staining comparison changed the mass result in three of eleven omissions.

Two exploratory checks narrow the interpretation.

- Districts can have different years in their histories. Restricting each comparison to the most widely shared pair of earlier years gave history five wins in 18. On those same reduced rosters, retaining all available years gave two wins. The proportional mass adjustment still lost every time.
- A smaller mass adjustment could improve on the historical forecast in 12 cases when we chose its strength after observing the answers. Even the best power between zero and one beat equal shares in only three cases. The full proportional rule fails here, but the results leave room for smaller effects.

[Eligibility by year](coverage.csv) · [Forecast scores](shares.csv) · [Source-level predictions](predictions.csv) · [Omissions](omissions.csv) · [Calendar and mass sensitivity](sensitivity.csv)

## What does one fresh observation add?

This test needs two or more fresh records for a district under one method in one year. One serves as a pilot observation and a different one is the target. We averaged over every possible ordering of the two roles. Each qualifying district gets the same weight. **2,030 records yielded 12,696 ordered pairs in 513 district–year–method groups** and 12 comparisons with at least ten eligible districts. The same record can occur in many pairs. The archive has no unique lot identifiers to establish independence or actual observation order.

| Last eligible comparison | Districts | Earlier mean squared error | Gain using pilot alone | Gain using half pilot | Weight learned from earlier years | Gain at that weight |
|---|---:|---:|---:|---:|---:|---:|
| Germination, 2015 | 33 | 137.24 | −33.38 | +17.62 | 43.5% | +19.21 |
| Staining, 2022 | 78 | 80.18 | −57.53 | −8.72 | 43.7% | −5.41 |
| Cutting, 2019 | 13 | 95.58 | +11.37 | +29.58 | 50% default | +29.58 |

The baseline predicts the historical mean percentage for that district. Gains are reductions in mean squared error, in **squared percentage points**. The two main final comparisons disagree even though their fitted weights were nearly identical. Staining in 2024 qualified for the share question but only two eligible districts had repeat observations, so its final paired test was 2022. Cutting had only one eligible paired comparison.

The pilot alone improved on history in four of 12 comparisons. The half-and-half forecast and the fitted rule each improved nine times, counting defaults. The most recent earlier annual mean alone lost to the historical mean in every comparison. Using the pilot's mass to adjust history improved only one comparison. Using the target's own mass instead made that adjustment look better in ten comparisons but still beat unadjusted history in only one. The [derivation](MATH.md) shows exactly how a within-district covariance contributes to this difference.

[Individual districts](districts.csv) · [Pair averages](pairs.csv) · [One versus two pilots on the same roster](triples.csv)

### How much of the benefit is local?

Compare one local pilot with a randomly chosen pilot from another district in the same year and method. The local option won 11 times, losing in germination in 2014. When updating each target district's history by half the pilot's departure from its own history, matching districts won all 12 times. The average of one pilot from **every other district** beat the fitted local update in all 12 comparisons, at a much higher information cost.

The following record-count comparison is exploratory. Call the mean squared error of one outside record **D** and that of one local record **E**. Each outside district is sampled uniformly without replacement. The mean of two outside records has error exactly **3D/4**. With two inputs, replacing one outsider with a local record saves exactly **(D − E)/2**. This explains how the two-outside average can win and local information can still be useful.

For example, in germination in 2015 the errors were 194.13 for a single outsider, 170.62 for one local record, 145.59 for two outsiders and 133.84 for a local record plus an outsider. All forecasts exclude the target. These are averages over possible selections, not guarantees about a specific pair.

**A lower average error did not mean a win for most districts.** Two outside records beat one local on average in all 12 comparisons, but in just 237 of the 513 individual district–year–method groups. Their gains tended to be larger than their losses. They won ten comparisons under mean absolute error. Seven of 513 single-district omissions reversed the squared-error ranking. Giving target districts weight proportional to their record counts preserved all 12 aggregate wins. When at least three local records were available, two local inputs beat two outside inputs in 11 of the 12 restricted comparisons. The smallest such subset had seven districts.

[District controls](controls.csv) · [Error by input count](budget.csv) · [Alternative losses](loss.csv) · [Breakdown by district](loss_by_district.csv) · [Weighting](weighting.csv) · [Omissions](omit_district.csv)

## When can more precise local measurements reverse the result?

[Sánchez Vilas et al. (2026)](https://doi.org/10.1093/aobpla/plag017) recorded 2,800 individually weighed *Iberodes* seeds from five populations in seven collections. Every tray represented all five populations and every year. This gives a rare check on how averaging affects a comparison. Unlike the monkeyflower records in 0.19.0, the [workbook](https://doi.org/10.6084/m9.figshare.31820011.v2) includes mass for seeds that never emerged. All collections were assessed together in 2022, so seed age and collection year are confounded. See the [source audit](iberodes/README.md) for a discrepancy between published and archived mass summaries.

Here local means the same population. A measurement averages that population's recorded emergence on **r** trays. The inputs and target use disjoint trays. We draw populations and trays uniformly under these restrictions. For each harvest and substrate, first calculate E and D from single trays. The local forecast beats an average of two outside populations when

$$
3r(D-E)>E.
$$

Increasing r reduces variation within a population. The contrast D − E stays constant under this averaging scheme. The [proof](MATH.md) applies to the balanced records with disjoint tray assignments. The two outside inputs together require twice as many observations as one local input.

**Five of 14 harvest and substrate combinations switched to the local forecast** within the feasible range of one to six trays per measurement. In sand, the first local wins in 2017, 2018 and 2021 occurred at two, four and five trays respectively. In the mixed substrate, 2016 and 2018 switched at three and five trays. Sand in 2016 already favored local at one tray. Neither substrate had an emergence in 2010, yielding ties throughout. Calculating the threshold from a panel describes that panel exactly. It does not test a decision made before seeing the outcomes.

### Does the rule travel to different trays?

We used one half of each year's trays in each substrate to choose the forecast and evaluated it on the other half. Odd and even tray numbers define the halves. We swapped the roles once. The [holdout plan](HOLDOUT.md) was recorded after seeing full-panel results and earlier share comparisons. This is an exploratory check on reused data.

| Trays per measurement | Always one local | Always two outside | Choice from other half | One local plus one outside | Two local |
|---:|---:|---:|---:|---:|---:|
| 1 | 1,894.91 | 1,563.37 | 1,578.07 | 1,468.58 | 1,421.18 |
| 2 | 947.45 | 852.78 | 828.59 | 757.99 | 710.59 |
| 3 | 631.64 | 615.91 | 574.25 | 521.12 | 473.73 |

Lower mean squared error is better. Each row averages 24 directions across six harvests and two substrates, omitting 2010's all-zero ties. Compare across columns within a row. The precision of the target changes between rows. The choice rule needs an additional set of reference trays. The last two columns are follow-up comparisons that always use two inputs.

The rule lowered error by 2.84% and 6.77% at two and three trays compared with the better fixed option in the first two columns. At one tray it raised error by 0.94%. **Every positive gain over always using two outsiders came from sand in 2016 or 2017.** At two trays the gain was negative when only even-numbered trays were held out. With access to two local measurements, simply averaging those had the lowest mean error at all three sizes.

[Thresholds](precision.csv) · [All tray comparisons](tray_scores.csv) · [Disjoint halves](holdout.csv)

## What the other harvests tell us

| Additional series | Result for relative rates | Limitation |
|---|---|---|
| [Croatian beech](croatia/README.md), four complete stands in four harvests | History lost to equal shares in both later years. Adjusting for mass helped in both and beat equal shares. The result persisted on three stands sharing the final laboratory. | These are viability assessments. Three stands changed laboratories in the final year. |
| [Croatian winter wheat](wheat/README.md), 50 cultivars in five harvests | History lost in 2016 and 2017 and won in 2018. The final gain of 0.00090 nats persisted after each cultivar omission. | All harvests were assessed in 2019. The older material had longer storage. |
| [Harperocallis](gardner/README.md), three sites over three years | History lost in 2020 by 0.00480 nats. Using the same year's other settings beat the historical counterpart in three of four settings by log score and two by squared share error. | Each habitat is represented by one site. Published percentages are rounded. |
| [Iberodes](iberodes/README.md), five populations in seven harvests | History beat equal shares in four of five years, losing in 2021. Mass helped in four, losing in 2018. | Only three emergences occurred across the first two collections. Earlier results were unavailable at the time of later harvests. |

For Iberodes the same harvest beat history in seven of ten substrate comparisons and six of ten odd/even splits by log score. Both use only reference-side observations for the inputs. Omitting 2016, the first test after very sparse history, reduced the average gain from 0.07526 to 0.01114 nats across substrates and from 0.05825 to 0.00163 across tray splits. These groups reuse the same archive. [Transfer scores](transfer.csv)

## Implications for Mutation by Natural Dominance

A useful source label and a useful forecast are different claims. A local label may carry information, while a more stable estimate from several other sources predicts better. The results support comparing source advantages at the **same observation count, precision and stage**. They do not establish that the source differences are heritable. These records track existing plant material. No test here observes the appearance of a mutation or establishes genetic dominance as a cause.

The next test should reserve a separate archive with repeated, uniquely identified lots, comparable storage and aligned methods. Use early years alone to choose a local weight, then compare equal numbers of observations from local and outside sources in an untouched final harvest. Report both the average loss and the fraction of sources helped. In these data they lead to different interpretations.

## Record of analysis and reproduction

The [original plan](https://github.com/maldonado-research/TMD/blob/2851aa042f5b02e6ea6bf74fc666804126e57a15/research/year_forecasts/DESIGN.md) preceded forecast scoring. [District and transfer controls](https://github.com/maldonado-research/TMD/blob/ee49389e037503cad4962dc7b8cbc3ee31fc2998/research/year_forecasts/CONTROLS.md) were recorded before those comparisons were run. An independent calculation of the original pair scores was already underway. The input-count identity, additional loss measures, matched calendars and smaller mass adjustments are exploratory. The [tray prediction](https://github.com/maldonado-research/TMD/blob/b73cabcb038bf102239a3477da7afb7a4582f68f/research/year_forecasts/PRECISION.md) and [holdout rule](https://github.com/maldonado-research/TMD/blob/18f5b3e79cea81f9eb929c5835ea45ff7af910c9/research/year_forecasts/HOLDOUT.md) were recorded in sequence before their respective calculations. These are retrospective analyses of known sources found through targeted searches. There is no inference based on treating repeated panels as independent trials.

Run the following from the repository root or the extracted archive. The replay needs a POSIX shell, Python and NumPy. It checks source hashes, recreates the results in memory and tests the identities. Source directories document optional extraction. Tested with Python 3.12.14 and NumPy 2.3.5.

~~~sh
sh research/year_forecasts/replay.sh
~~~

To regenerate tables, run shares.py, pairs.py, sensitivity.py, absolute.py, precision.py and holdout.py with the option `--write` in this directory. Run draw.py with Matplotlib 3.10.8 for the figure. [Methods and file guide](MATH.md)

Original code is under MIT and original documentation under CC BY 4.0. Each source directory credits the authors and records its terms. AI assisted with review, extraction, calculations, programming, checks and drafting. Separate implementations checked the main comparisons, including the tray results. This report has not undergone independent peer review.
