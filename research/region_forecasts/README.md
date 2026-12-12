# Does seed weight predict which plant families emerge within a region?

**Mutation by Natural Dominance · Research report and methods supplement 0.18.0 · Ricardo Maldonado · 12 December 2026 Pacific**

**None of three tree species reproduced both parts of the Swedish pattern in the primary test.** In the Swedish *Arabidopsis* study, seed size improved predictions of which lines would be common within a region of origin while making the predicted regional shares worse. In silver birch and European beech, seed weight improved both predictions on average. In silver fir, both became worse. The beech result depends on how we average the gardens.

These data tell us which existing sources contribute to a later sample. They cannot show whether some mutations arise more frequently, whether genetic dominance matters or what caused the differences among sources.

![Seed weight improves the two average scores for birch and beech and lowers both for fir. For the beech regional score only Sweden has a positive country average.](regions.png)

## What we tested

Imagine predicting the mix of seedlings in a new garden. A forecast can get the fraction from western Europe wrong yet correctly distinguish the more successful western seed lots from the less successful ones. We scored those two tasks separately, holding out all gardens in one destination country at a time. The same sources were observed in the training countries. No Swedish discovery observations entered these fits.

The [previous report](https://doi.org/10.5281/zenodo.25135424) highlighted adding seed size to an adult trait. Its [archived scores](https://github.com/maldonado-research/TMD/blob/bc33371b46e408db0031d30fa4b08aae6b44d227/research/stage_forecast/partition.csv) also show the same signs at **all four** Swedish sites for seed size alone against equal shares. This second comparison supplies the reference here. The original sample followed a full life cycle. The new endpoint is emergence, and the new trait is seed weight. This tests whether a pattern extends across settings and measurements.

| Source and target | Within regions | Regional shares | Overall | Brier gain |
|---|---:|---:|---:|---:|
| Swedish lines, earlier spring sample for context | +0.19312 | −0.07544 | +0.11768 | — |
| Silver birch, family emergence rates | +0.10510 | +0.12031 | +0.22541 | +0.00787 |
| Silver fir, 594 recorded emergences | −0.00709 | −0.00244 | −0.00953 | −0.00317 |
| European beech, 408 recorded emergences | +0.15063 | +0.00021 | +0.15084 | +0.04215 |

Positive means the new model predicted the observed mix more accurately. The first three numeric columns give natural log score gains in nats per unit of the observed mix. For example, the birch overall gain corresponds to a factor of about 1.25 in geometric mean assigned probability. It says nothing about a change in the number of seedlings. Brier gain measures the reduction in squared probability error. Rounding can affect the last digit.

The [tree design recorded before scoring](https://github.com/maldonado-research/TMD/blob/45f2d009a2ce23850e9c92e1dcb004497dc9784e/research/region_forecasts/DESIGN.md) required a positive within-region gain and a negative regional gain using unrounded averages. Each country counts equally. Each informative garden counts equally within its country. The strong prediction required both signs for all three species. It failed for all three, including with penalties of 0.01 and 1 instead of 0.1. This is a descriptive comparison. The small set of countries, shared seed sources and overlapping training data preclude counting individual seedlings as independent tests.

[Design](DESIGN.md) · [All model comparisons](summary.csv) · [Countries](countries.csv) · [Gardens](gardens.csv) · [Coverage](coverage.csv) · [Probabilities](predictions.csv)

## The beech result changes with the question

[Csilléry et al. (2026)](https://doi.org/10.1111/nph.71627) reported early regeneration at European field gardens. We used their 2022 records for six silver fir lots and six European beech lots across 17 gardens in eight countries. These are population samples pooled across mothers. For each species, three sources lie west of 14° E and three east. This balanced division was our choice. It has no special biological status.

For beech the regional forecast worsened in **16 of 17 gardens**. The single Swedish garden had one recorded beech emergence, and its regional gain was +0.01438. The mean of the seven other countries was −0.00181. If Sweden gets weight $w$ and the other countries share the remainder equally, the regional gain is $w(0.014379)+(1-w)(-0.001812)$. Its sign changes at **11.19%**. Equal country weighting gives Sweden 12.5%. The following averages reuse the same predictions except for the final row.

| Which beech observations get equal weight? | Within regions | Regional shares |
|---|---:|---:|
| Eight countries, primary | +0.15063 | +0.00021 |
| Seventeen gardens | +0.20454 | −0.00110 |
| 408 recorded emergences | +0.30973 | −0.00141 |
| Seven countries, omit Sweden during scoring | +0.22775 | −0.00181 |
| Seven countries, omit Sweden and refit every fold | +0.24395 | −0.00462 |

Only removing Sweden flipped the regional sign among the eight country refits. The primary result describes a typical country in this panel. A randomly selected recorded emergence gives much more influence to gardens with many seedlings. Keeping the original result visible matters because changing the target after seeing the data could produce an apparent confirmation.

The source measurements also matter. The repository weights differ from the article's Table 1 by more than a change of scale. Using the repository values gave beech gains of +0.21141 within and −0.00081 between regions. An exploratory restriction excluding three lots with possible storage problems gave +0.12335 and −0.05155. Across all ten balanced ways of dividing the six lots, four gave both anticipated signs for beech and none for fir. These divisions use the same predictions. They are dependent sensitivity checks.

At the last 2022 visit to each spot, 170 live beech seedlings remained in 12 gardens and 245 fir seedlings in 16. For beech the regional gain was already negative when scoring **emergence** on just the 12 gardens with a live count above zero (−0.00151). Switching to live composition with the same predictions gave −0.00175. Refitting for live composition gave −0.01216. Follow-up dates vary and gardens with zero total have no composition. These comparisons cannot isolate survival.

[Source notes](forest/README.md) · [Averages and endpoints](endpoints.csv) · [Country weights at a tie](thresholds.csv) · [Country refits](country_refits.csv) · [All balanced splits](partitions.csv)

## Which information does seed weight add?

**Birch.** [Solé-Medina et al. (2020)](https://doi.org/10.1093/aobpla/plaa019) recorded emergence percentages for 55 maternal families from three populations in Germany, Spain and Lithuania. We normalized family mean emergence rates for equal hypothetical sowing. The archive lacks the actual sowing counts. Spain had a within-population gain of +0.21590, Germany −0.00569. Lithuania's garden had no emergence. The mean within-population gain stayed positive after removing any one source population and refitting. Removing the Spanish source reversed the regional result to −0.00035. Centering weight within populations and keeping population shares at their starting values gave a gain of +0.11229, positive in both gardens. A lot with fewer empty seeds may also weigh more. [Source notes](birch/README.md)

**Fir and beech.** We compared predictions using location or the same lots' performance in other countries. Historical rates use only reference gardens, with the outer test country and each training target's own country excluded from its reference pool. The test asks about a new destination for known lots. Performance elsewhere can come from the same season.

| Change in within-region log score for emergence | Fir | Beech |
|---|---:|---:|
| Add weight to source latitude and longitude | −0.01249 | +0.03512 |
| Use fitted history alone versus equal shares | −0.02450 | +0.26884 |
| Add weight to fitted history | −0.00536 | −0.02148 |

Adding weight to history lost on average for both species, even when dropping any one destination from scoring. Removing each country from training as well gave one exception for fir, a gain of +0.00082 without Italy. History itself performed poorly in fir. For beech, history alone outperformed the weight model. The usefulness of a trait depends on what the forecaster already knows.

**Could a smaller adjustment help?** For these particular predictions, no positive fraction of the move from history toward history plus weight improved the mean within-region log score for emergence. The initial slopes were −0.00483 for fir and −0.02025 for beech. The [derivation](MATH.md) explains why checking a single slope covers a continuum of adjustments. This exploratory result applies to a specified way of blending forecasts. Other predictors or other settings could behave differently. [All slopes](curves.csv)

## Two further tests with different limits

**Rockcress.** [Wadgymar et al. (2018)](https://doi.org/10.1086/700097) weighed siblings of the seeds grown in the field. The linked sample covers 2,044 weighed siblings, 8,414 field seeds and 90 mothers. Each of 15 maternal labels has one mother in each of six environments. Holding out each of three offspring gardens in turn, we scored the shares of 1,527 germinations in 2016 and, separately, 565 plants alive in 2017, relative to the number of field seeds.

Adding sibling mean mass to maternal environment improved the germination forecast within labels at all three sites, by +0.03300 on average. Subtracting maternal label and environment means and adding the grand mean before fitting gave +0.03516. Adding mass to history gave only +0.00264, positive at two sites. Omitting Gothic from the scoring average gave −0.000037. The small mean gain persisted when retaining duplicate grid positions and when equalizing exposure. For the 2017 live outcome, adding mass to history gained +0.01285, positive at all three sites. One mother per label and environment leaves individual and environmental effects intertwined. This test compares mothers within a shared label, a different question from the regional tree comparison.

[Recorded plan](https://github.com/maldonado-research/TMD/blob/93050531f8dacf787bd6436ca27079d50d03b431/research/region_forecasts/SIBLINGS.md) · [Source notes](rockcress/README.md) · [Averages](sibling_summary.csv) · [Sites](sibling_sites.csv) · [Probabilities](sibling_predictions.csv)

**Iberian Arabidopsis.** We matched seed weights from [Manzano-Piedras et al. (2014)](https://doi.org/10.1371/journal.pone.0087836) to field records from [Expósito-Alonso et al. (2018)](https://doi.org/10.1111/evo.13508) for 48 of 50 source populations. Codes and coordinates agree within 0.01° on both axes. Seed lot and individual line identity remain unverified. We divided sources at the median latitude, trained on one facility and evaluated on the other. Six trials in Grazalema share half the overall weight, three trials in Sierra Nevada share the remainder.

| Weight versus equal shares | Within regions | Regional shares | Overall |
|---|---:|---:|---:|
| Recorded maximum rosette counts summed across pots, 74,294 | −0.000017 | −0.000155 | −0.000172 |
| Rosette rates per seed in observed pots, exploratory | +0.000156 | −0.000075 | +0.000082 |
| Recorded reproductive adult counts, 32,877 | −0.027574 | −0.000552 | −0.028126 |

**Correction to the [Iberian plan](https://github.com/maldonado-research/TMD/blob/df371577f72574bcc541aad53606f1157d7717b6/research/region_forecasts/IBERIA.md).** We mistook eight worksheet slots for eight planned replicates in every trial. The paper specifies six in 2012 and 2013, with further reductions in experiment 9. The first and third rows retain the planned comparison of recorded totals against equal shares. They describe the archive and can reflect observation effort. Nine rows have adults and no rosette record. In 149 others adult counts exceed the recorded rosette maximum. We keep the endpoints separate.

In the second row we refitted after dividing each source's rosette count by 60 times its number of observed pots in that trial. This asks about equal effort at the observed rates. **Both Swedish signs appeared with this denominator** under all five trial selections. Removing trials 1, 7 and 9 together also produced those signs on recorded rosette totals. Trial 1 may overlap the earlier study, the original authors excluded trial 7 after only seven reproductive adults, and trial 9 had reduced replication. The adult within-region gain stayed negative across all selections. A separate change in baseline, adding weight to source coordinates, gave +0.000447 within and −0.000016 between regions for recorded rosettes.

**How fragile are the signs?** Of 3,456 worksheet slots, 576 were structurally empty. Removing them leaves at most 173 blank slots for rosettes and 965 for adults. Holding forecasts fixed, allow up to 60 additional individuals per remaining blank. We asked for the smallest common limit on the fraction of each trial's completed total that could be additional. At **1/2461 (0.04063%)**, one allocation of 25 extra rosettes across nine trials changes the within-region gain to +0.00000098 while the regional gain stays negative. Below that cap no allowed allocation reverses the within-region loss. For adults the corresponding threshold is 9.40%. These are deliberately extreme possibilities. Some blank slots may never have been planted. No missing counts are estimated and there is no claim that 25 is the smallest aggregate number of additions.

[Source audit](iberia/SOURCES.md) · [Trials](iberian_trials.csv) · [Averages](iberian_summary.csv) · [Trial exclusions and rates](trial_exclusions.csv) · [Bounds and example allocations](MATH.md)

## Implications for Mutation by Natural Dominance

A trait that helps identify which sources become more common can lose predictive value once other observations of those same sources are available. This provides a way to test the persistence of differences already present. The evidence weighs against a universal rule that seed weight helps within regions and hurts between regions. The small positive beech regional score gives especially weak grounds for inferring the opposite rule.

A sharper follow-up asks whether **the benefit of seed weight depends on whether the same seed lot has already been observed elsewhere**. In a separate archive with multiple harvest years per source, compare equal shares, earlier performance, and earlier performance plus weight. Keep every observation of the target destination out of training. Distinguish forecasts using a record of the same lot from forecasts using only a different harvest of the same source. Require an improvement over the appropriate history baseline in an independent panel before claiming added predictive value. This would help separate information specific to one batch from information that carries across harvests. None of the current comparisons can establish the origin of mutations.

## Reproduction and scope

This is a targeted retrospective study. Publications, data coverage and some source summaries were known before scoring. We recorded the [tree](DESIGN.md), [rockcress](SIBLINGS.md) and [Iberian](IBERIA.md) comparisons sequentially, each before calculating its own scores. The latter two were chosen after earlier results were known. Country refits, alternative averaging, visit cutoffs, the storage subset, the endpoint decomposition, the interpolation analysis, observed-pot rates, trial exclusions and integer bounds are exploratory. The [mathematical notes](MATH.md) apply established identities and optimization methods. No priority claim is made.

Run from the Git repository root or the extracted archive with a POSIX shell, Python 3 and NumPy. Tested with Python 3.12.14 and NumPy 2.3.5.

~~~sh
sh research/region_forecasts/replay.sh
~~~

The replay verifies nine input hashes, recomputes the tables, checks the score identity, replaces held-out outcomes to check for leakage and verifies both sides of the integer thresholds. Each of the six scripts in the replay accepts the option `--write` to regenerate its own tables. Run them in order. To regenerate the figure run `python3 -B research/region_forecasts/draw.py` with Matplotlib (tested with 3.10.8). Optional source extraction instructions and attribution appear in the four source notes. The fir and beech archive contains derived factual summaries and a script to regenerate them from the authors' data. The project licenses its original software under MIT and its original documentation under CC BY 4.0. Other materials retain their source terms.

AI assisted with source review, analysis, programming, verification and writing. Separate numerical checks agreed with the model scores and missing-data bounds. The report has not undergone independent peer review.
