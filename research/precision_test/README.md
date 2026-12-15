# Does matching seed origin still help in a different field block?

**Mutation by Natural Dominance · Research report and methods supplement 0.21.0 · Ricardo Maldonado · 15 December 2026 UTC**

A forester wants to predict the height of trees grown from seed of a known origin. Is it better to use another height measurement from that origin, or to average two measurements from different origins? In 18 European beech trials, **the match won 17 times within a field block and seven times when the target was in a different block**. Each measurement averaged three records. Both comparisons drew their inputs from the same block.

**The primary forecast failed.** A rule based on earlier measurements picked the better option 16 times out of 18 within the test block. Always choosing the match did better. The more promising finding is that the relative advantage of matching fell in every trial when the target moved to another block. This gives a measurable limit on how far an apparent source advantage carries.

![The advantage of matching origin fell across blocks in all 18 trials. It changed sign in ten trials. As the number of records in a measurement increased from one to six, the match won seven to eighteen times within a block and one to eight times between blocks.](forecast.png)

[Plan before extraction](https://github.com/maldonado-research/TMD/blob/b3430c05fc4226da07ad1e5e3a1cf5d8e59ecdba/research/precision_test/DESIGN.md) · [Predictions before the main scoring pass](https://github.com/maldonado-research/TMD/blob/f04aed73bc70707514b96af7cefe4cd99db5ee87/research/precision_test/PREDICTIONS.md) · [Math and proof](MATH.md) · [Sources and terms](SOURCES.md)

## What the test separated

[Version 0.20.0](https://doi.org/10.5281/zenodo.25215980) showed that a local seed record could beat one observation from another source, yet lose to the mean of two. A formula computed on the same records describes that comparison exactly. Here we tested whether a choice made from **earlier records in a separate block** could predict which option would win. These new archives extend the question to height and yield. They do not replicate the earlier germination endpoint.

A field block is a subdivision of a trial in which the origins are represented. In a given block, trees from one origin can share growing conditions. Matching the origin within a block can therefore also match a plot. Changing the target block preserves the origin label while changing the plot.

We used [BeechCOSTe52](https://doi.org/10.5281/zenodo.1240931). We required at least ten origins in a trial, each with 18 or more recorded heights in each of three groups. Block 1 supplied the earlier records. Block 2 supplied later inputs and separate target records. Block 3 supplied a second set of targets in the same later year. We chose the latest eligible test year and earliest compatible reference year. All records in a measurement were distinct, and no forecast included its target.

Of 38 trials, 18 qualified. Their 534 trial–origin groups supplied 23,022 early records and 39,568 later records. We used the recorded row IDs. Those IDs do not guarantee distinct biological individuals. Selection depends on having observed heights in the required blocks, so the test cannot estimate effects on survival. The roster was known at prediction time.

## How the predictions fared

A **match** uses one measurement from the target origin. A **pair** averages two measurements from two other origins. The **choice rule** picks one of these options from the reference data. Equal and learned **blends** each combine one match with one other origin. **Two matches** averages two separate measurements from the target origin. A pair, blend or two matches uses twice the number of input records as a single match.

We averaged squared errors over every allowed selection of origins and records, with equal weight for origins. For each trial, we divided these errors by the error from one randomly chosen other origin. The table gives each trial equal weight. **Lower is better.** A score of 1 is the single outside benchmark. These are expected errors over possible selections, not guarantees for individual plots.

| Beech at three records per measurement | Match | Pair | Choice rule | Equal blend | Learned blend | Two matches |
|---|---:|---:|---:|---:|---:|---:|
| Within block 2, primary | 0.5390 | 0.7500 | 0.5507 | 0.5195 | 0.4698 | **0.4043** |
| From block 2 to block 3 | 0.8309 | 0.7857 | 0.8253 | **0.7012** | 0.7088 | 0.7149 |
| Within block 3, sensitivity | 0.5022 | 0.7500 | 0.5214 | 0.5011 | 0.4379 | **0.3766** |
| From block 3 to block 2 | 0.8309 | 0.7656 | 0.8211 | **0.6810** | 0.6962 | 0.7174 |

**Why 16 right answers were insufficient.** The choice rule selected a match in 17 trials. Its one departure from always matching, BU2025, raised squared error from 2,233 to 3,105 cm². In BU2002 both the rule and always matching missed a small advantage for the pair. The choice rule's overall error was **2.17% higher** than always matching. Omitting BU2025 makes it tie. At one or two records, the rule also lost to the better fixed option. At four through six it always matched and tied that benchmark.

**What changed across blocks.** At three records, the match beat the outside pair in 383 of 534 trial–origin groups within block 2 and 259 across to block 3. At trial level the average advantage, measured in units of the single outside error, fell from +0.2110 to −0.0452. It fell in all 18 trials on this standardized scale. In raw squared centimetres it fell in 17, with BU2012 the exception. Reversing the blocks gave 17 within-block wins and six across blocks. These overlapping comparisons are sensitivity checks.

**Equal input counts.** The learned blend reduced standardized error by 9.56% against the equal blend within block 2, winning all 18 comparisons. Two matches did better still. Across to block 3 the learned blend raised error by 1.09% over equal weighting. A weight learned within a plot can give the matching label too much influence when predicting a different plot.

[All 38 trials](data/trials.csv) · [Frozen decisions](predictions.csv) · [Standardized comparisons with omissions](summary.csv) · [Raw panel errors](scores.csv) · [Individual origins](origins.csv)

## When averaging cannot rescue the match

Let **C** be the reduction in squared error from replacing a single outside measurement with a match. Let **P** be the average squared distance between the two outside inputs. Averaging the two outsiders saves exactly **P/4**. One match wins only when **C > P/4**.

For a target in another block, C is twice the sample covariance of origin means between blocks. It does not increase when each measurement includes more records from the same cells. The distance between inputs has the form P = A + B/r, where r is the number of records averaged. Thus a match wins exactly when

$$
r(4C-A)>B.
$$

Here A measures dispersion among input origin means after a sampling correction, and B is twice the mean within-origin sample variance. [Derivation and worked example](MATH.md)

In four trials from block 2 to 3, **C was positive yet 4C was at most A**. Matching helped against a single outsider, but no feasible amount of averaging in these records could beat the outside pair. Two other trials had nonpositive C. Two more required more records than were available. The remaining ten had a winning measurement size somewhere in the feasible range, including two first wins at seven and eight records. This check was specified after the reference predictions and before the main scoring pass. It describes a limit in these data.

[Thresholds for both directions](thresholds.csv) · [Decision record](PREDICTIONS.md)

## Did the weighting rule work in different crops?

We used [California wheat](https://doi.org/10.5061/dryad.bf8rt6b) and [French soybean](https://doi.org/10.5281/zenodo.16615108). In each setting we estimated how much a variety label helped **across blocks** using eligible seasons through 2015. We then froze that weight. In later seasons we predicted a plot from another block in the same season. The crop trials test a weight learned across years. They do not forecast yield before any current-year measurements exist.

Each comparison includes at least five entries recorded in all three blocks. We averaged over the six ordered input–target block pairs before dividing by the single outside loss. The reference tables have 82 wheat and 15 soybean panels. Wheat includes 11 reference panels from DELTA with no later eligible test. Test years cover 2016–2018 for wheat and 2016–2022 for soybean.

| Crop | Later panels | Match or choice rule | Outside pair | Equal blend | Learned blend | Learned vs equal |
|---|---:|---:|---:|---:|---:|---:|
| Wheat | 20 | 0.4907 | 0.7671 | 0.5125 | 0.4511 | 11.97% lower, 17 wins |
| Soybean | 14 | 0.7045 | 0.8215 | 0.6738 | 0.6437 | 4.46% lower, 11 wins |

The binary rule always matched. Matching beat the outside pair in 17 of 20 wheat panels and 10 of 14 soybean panels. Within panels it helped 582 of 755 wheat entries and 100 of 165 soybean entries, counting each appearance in a panel. The learned blend's gain over equal weighting remained positive after dropping any single panel in either crop. The soybean settings are two water regimes at one site.

[Panel eligibility](data/panels.csv) · [Reference statistics](training.csv) · [Wheat citation correction and source notes](SOURCES.md)

## Follow-up checks after seeing the outcomes

**Did we need a weight for each setting?** The following alternatives were added after the planned tests. One uses a 75% weight on the match. Another averages the frozen weights across settings, counting each setting once. This common weight uses reference values and the set of settings with test panels. The final column uses test outcomes to find the best common weight and is only a hindsight benchmark.

| Standardized error | Separate weights | 75% match | Common weight | Best common in hindsight |
|---|---:|---:|---:|---:|
| Beech within block 2, three records | 0.46982 | 0.46676 | 0.46645 | 0.46638 |
| Beech from 2 to 3, three records | 0.70885 | 0.71248 | 0.70980 | 0.69284 |
| Wheat | 0.45111 | 0.44338 | 0.44419 | 0.44288 |
| Soybean | 0.64373 | 0.64453 | 0.64375 | 0.64321 |

The simple 75% weight beat separate weights in the main beech comparison and in wheat. In soybean the common and separate weights were nearly tied. These checks weaken the case for tailoring weights by setting. Giving each crop setting equal weight preserved the gains over a 50:50 blend. Predicting a fourth wheat block using 742 entries across 20 panels gave errors of 0.49710 for equal weights, 0.44106 for the learned blend and 0.43220 for a 75% weight. This additional target shares entries and years with the main test.

**What does the difference between blocks measure?** Averaging the raw loss differences in both directions yields the variance across origins of the change in block means, minus a sampling correction. It was positive in all 18 trials and unchanged across measurement sizes, as the algebra requires for a fixed roster. It cannot distinguish growing conditions from selective recording or other causes. Restricting to 15 trials with complete unique tree keys within retained groups kept the main conclusions. BU1922 had missing tree numbers and BU2008 and BU2020 had repeated keys.

[Follow-up plan](FOLLOWUP.md) · [Weights and sensitivity](weights.csv) · [By setting](sites.csv) · [Fourth block](fourth.csv) · [Block differences](gaps.csv) · [Tree identifiers](data/keys.csv)

## Implications for Mutation by Natural Dominance

An apparent advantage of a source label can partly reflect where the observations were made. Before treating a label as a portable predictor, compare it across separate settings at equal observation counts and against simple fixed weights. The cross-block test still uses the same site and year. Agreement over larger distances or later years is a further question. These are recorded phenotypes of existing plant material. The data cannot identify mutation origins, genetic dominance or heritability.

Recent work gives reasons to keep the endpoint and setting explicit. [A 2026 study of European beech at two sites](https://doi.org/10.1016/j.tfp.2026.101214) reports trait-dependent site effects. [Csilléry et al.](https://doi.org/10.1111/nph.71627), previously considered in [0.18.0](https://github.com/maldonado-research/TMD/tree/main/research/region_forecasts), found limited predictability from controlled conditions for beech germination. [Gogna et al.](https://doi.org/10.1186/s13059-025-03914-x) studied environment-specific wheat prediction with much richer information. None of these papers tests the rule here.

The next question is whether weights estimated **across** earlier blocks improve forecasts across completely separate trial sites, compared with both 50% and 75% fixed weights. The [2026 Nordic trial compilation](https://doi.org/10.1038/s41597-026-07801-3) covering 1970–2024 is a candidate pending access and block-level coverage checks. A new test should reserve entire sites and seasons before scoring, and report failures if the simple weights prevail.

## Reproduction and limits

The [original plan](DESIGN.md) and the [frozen decisions](PREDICTIONS.md) were pushed in sequence before the main comparisons. A parallel calculation from the original files was underway before the decision commit. That calculation shared only design and coverage information until after the main scores were computed. This was a retrospective test using public data. No independent custodian blinded the analysis. Site, year, block and origin observations overlap. We make no independence-based significance claims. No independent peer review has occurred.

From the repository root or extracted archive, run

~~~sh
sh research/precision_test/replay.sh
~~~

This checks source-table hashes, recreates the decisions and all score tables in memory, and tests the equations by direct enumeration. Tested with CPython 3.12.14 using the standard library. Byte comparisons assume matching floating-point behavior. A separate implementation agreed on all 14,503 rows of the predictions, training, scores, origins, summary and threshold tables to numerical tolerance. This is computational verification only.

For optional extraction, place the three [original downloads](SOURCES.md) under their listed names in a separate directory. From this study directory, substitute paths for RAW and OUT, with OUT a new directory separate from the shipped data.

~~~sh
python3 -B extract.py RAW OUT OUT
python3 -B extra_extract.py RAW OUT
diff -r data OUT
~~~

The analysis scripts predict.py, score.py and followup.py accept `--write` to regenerate their CSVs, in that order. Run `python3 -B draw.py` with Matplotlib 3.10.8 for the figure. In the tables, `r` counts records per measurement, `2to3` predicts block 3 from block 2, `all6` averages the crop directions, and `match_wins` counts origins where one match beats two outsiders. In weights.csv, `unique` restricts the beech trials, `by_site` weights crop settings equally and `optimum` uses hindsight.

Original code is under MIT and original documentation under CC BY 4.0. Source data retain the [terms and credits](SOURCES.md) of their creators. AI assisted with source review, calculations, programming, checks and drafting.
