# Does picking the winner more often mean smaller losses?

**Mutation by Natural Dominance · Ricardo Maldonado · Report and methods supplement 0.22.0 · 15 December 2026 UTC**

[Mathematics](MATH.md) · [Data and credits](SOURCES.md) · [Original plan](DESIGN.md) · [Forecasts](FORECASTS.md) · [Iowa follow-up](IOWA.md) · [Previous report](https://doi.org/10.5281/zenodo.25217994)

**No, a forecast can pick the winner less often and still miss by less on average.** In Iowa oat trials, spreading three observations across three sites reduced the mean gap to first place by 15.5% with same-season records. It increased the gap by 10.7% with records from the previous season. Exact winner rates moved in the opposite direction in both comparisons. The mean results survived each single-year and single-target-site omission. The hit-rate directions were less stable.

TMD asks which candidate will lead under a stated set of conditions. This report tests one part of that question using archived field measurements. It separates the identity of the leader, the size of a miss and the time at which information becomes available. The observed leader here is a variety with the highest recorded target mean. These trials do not measure the origin, transmission or establishment of mutations. They cannot establish genetic dominance, a mechanism for mutation or a new law of evolution.

## One choice, two ways to score it

Suppose we have three yield observations per variety from sites other than the one we want to predict. We can take three repetitions from one site or one repetition from each of three sites. For each possible draw, predict the variety with the highest average. At the target site, compare against the mean of repetitions 2 and 3. A **hit** means the selected variety shares first place. The **gap** is how far its recorded target mean falls below first place, with zero for a hit. Smaller gaps are better.

| Target and inputs | Site-years | Hits, one → three sites | Mean gap, one → three sites | Change in mean gap |
|---|---:|---:|---:|---:|
| Swiss wheat, same season · primary B | 30 | 58.33% → 60.90% | 4.657 → 3.891 dt/ha | −16.45% |
| Iowa oats, same season · follow-up | 11 | 15.15% → 13.47% | 10.483 → 8.857 | −15.51% |
| Iowa oats, previous season · follow-up | Same 11 | 9.09% → 11.78% | 12.708 → 14.063 | +10.66% |

Rows average over every permitted choice and then equally over target site-years. Predicted ties split credit equally. Each selected site uses one common repetition number across entries in the three-site rule. Percent changes use unrounded means. The Iowa source omits the yield unit. No absolute gap is pooled across archives. These differences describe forecasts and imply no change in production.

![In Swiss wheat the three-site rule matches or exceeds the one-site rule for every allowed gap in the planned sample. Both Iowa curves cross zero, and their average effects switch with the season.](transfer.png)

**An exploratory check across all margins.** At zero tolerance the chart compares exact hits. Move right to count near misses as successes. The area above zero minus the area below zero, divided by 100, gives the reduction in mean gap. In Swiss wheat, three sites did better at 190 of 196 distinct margins and tied at six. This implies a smaller or equal sample average for **every nondecreasing penalty based only on the gap**. The ordering disappears without 2017. In Iowa the curves cross, so two observers using different tolerances can reasonably prefer different forecasts. [Derivation](MATH.md) · [All thresholds](tolerance.csv) · [Swiss omissions](tolerance_omissions.csv)

## What transferred in Switzerland?

The [2026 Swiss data release](https://doi.org/10.5281/zenodo.22106438) includes 34 harvest seasons. We used earlier odd-numbered sites for fitting. We evaluated at five even-numbered sites in 2016–2020 and 2023. We excluded all 46 codes seen through 2010 in either Swiss source table. The six planned yield seasons include 37 distinct remaining codes, 53 appearances across years and 265 site-year entries. Complete coverage was required within each season. Site numbers have no assigned geographic meaning.

### A · The advantage of a learned weight was small

For this separate task we used the first repetition **at the target site**. We blended a variety's own observation with that of a randomly selected different variety. We evaluated every ordered pair against the two remaining repetitions separately. In each panel we divided mean squared error by the error using only the other variety. No denominator was zero. Earlier data supplied fixed weights of 81.73% on the matching variety from 87 Swiss panels and 85.95% from 43 Californian panels.

| Evaluation set | Panels | 50% match | 75% match | 100% match | Swiss weight | California weight |
|---|---:|---:|---:|---:|---:|---:|
| Swiss wheat, planned | 30 | 0.51387 | 0.43715 | 0.47131 | **0.43543** | 0.43846 |
| Swiss wheat, additional years only | 9 | 0.64295 | **0.62754** | 0.72087 | 0.64196 | 0.65503 |
| Swiss wheat, combined | 39 | 0.54366 | **0.48108** | 0.52890 | 0.48310 | 0.48844 |
| Luxembourg wheat | 12 | 0.56728 | **0.51446** | 0.57067 | 0.51887 | 0.52566 |
| Luxembourg barley | 12 | 0.57602 | **0.51863** | 0.56431 | 0.52079 | 0.52595 |
| Luxembourg oats | 12 | 0.68154 | **0.67234** | 0.76318 | 0.68696 | 0.69981 |

**Primary A passed narrowly.** The Swiss weight beat a 50% blend by 15.26% and a 75% blend by 0.39%, winning 24 and 19 of 30 panels respectively. Leaving out 2016, 2019, 2020 or site L12 individually reversed the comparison with 75%. The [external prediction](EXTERNAL.md) failed. In 2019–2024 Luxembourg trials the Swiss weight beat 50% in two of three crops and 75% in none. The fixed 75% rule had lower average error than every other listed rule in each of these crops.

**Repetition check after scoring.** In 2016 at L4 every one of the 14 complete codes has the same recorded yield in all three repetitions. That includes the seven evaluated codes. A pure match therefore has zero error there. Omitting this panel leaves the Swiss and 75% errors at 0.44930 and 0.45006, with the Swiss advantage more than halved. The three-site advantage in B remains 0.780 dt/ha. The archive does not explain the equality. [Check](repetition_check.csv) · [Raw and scaled errors](plot_errors.csv) · [Summaries and omissions](plot_summary.csv)

### B · The result depends on 2017

No measurements from the target site entered the leader forecast. Three sites reduced the average gap by **0.766 dt/ha**, with 17 wins, five ties and eight losses over one site. This met the primary criterion. A uniformly random entry gave a gap of 13.267 dt/ha and 13.64% hits. Using all nine or twelve available source records per variety gave 2.795 dt/ha and 66.67% hits, at greater cost.

| Planned year | Mean gap reduction in dt/ha | Sites improved out of five |
|---|---:|---:|
| 2016 | +0.187 | 3 |
| 2017 | +4.970 | 5 |
| 2018 | −1.207 | 2 |
| 2019 | +0.456 | 4 |
| 2020 | 0.000 | 0, all tied |
| 2023 | +0.189 | 3 |

Without 2017 the mean reduction becomes **−0.075 dt/ha** and hits fall from 58.00% to 57.07%. Each other single-year or single-site omission preserves the mean advantage. When we remove only the empty sites in 2021 and 2022, the nine additional panels show a reduction of 1.141 dt/ha. Combining all 39 gives 0.853 dt/ha and preserves a positive reduction under each single omission. This is the separate [missing-site sensitivity](COVERAGE.md). Those additional panels reverse A's comparison with 75% in the combined sample.

The three-site rule reduced squared error for all six planned years, a consequence of its smaller dispersion around the same average forecast. We knew this before examining the target outcomes. Its strict agreement with the ordering by mean leader gap was four of six for both raw and centered values, meeting the majority prediction. In 2018 the leader forecast got worse. In 2020 the two rules gave identical winner probabilities. [Annual results](annual.csv) · [Dispersion](dispersion.csv) · [Panel errors](leader_errors.csv) · [Summaries and omissions](leader_summary.csv)

For Swiss grain protein the mean gap fell from 0.646 to 0.448 percentage points and hits rose from 34.86% to 41.67% in 30 planned panels. Three sites supply three records versus one here. The higher observation count limits what can be attributed to site coverage.

## What changed in Iowa?

After the first results we chose an [Iowa oat archive](IOWA.md) with enough recurring entries for a second comparison. Both seasons use the very same candidate list for each target. There were 308 panel entries across 11 target site-years in 1998–2003. The source had already removed five low-yielding entries. We used only unambiguous identifiers and complete observations. A lagged forecast assumes that the evaluation roster is known.

Of the three follow-up predictions, two held. Three sites reduced the same-season gap in six of 11 panels and lowered its mean. With the previous season, three sites reduced the gap in only four panels and **increased** its mean. The same-season three-site forecast also beat the previous-season three-site forecast by 5.206 archive units on average. These three mean directions persisted when each year or each target site was removed in turn. The two exact-hit comparisons changed direction under some omissions.

Why did hits and losses disagree? With current observations, the mean gap **conditional on a miss** fell from 12.355 to 10.236. With older observations it rose from 13.979 to 15.942. In both cases the change in miss size outweighed the change in miss frequency. [Predictions](iowa_forecasts.csv) · [Deficits](iowa_deficits.csv) · [Panel results](iowa_scores.csv) · [Omissions](iowa_summary.csv) · [Exploratory decomposition](misses.csv)

## What to test next

For TMD, specify the forecast date, candidate set, definition of a win and penalty for a miss before looking at outcomes. A useful next test would have a separate custodian reserve whole future seasons, including which entries reappear. Test whether the same-season advantage over last year's information persists and whether the pooled Swiss ordering across margins replicates. A crossing would count against that stronger ordering even when the average improves.

The comparison is retrospective. We selected archives using documentation and overlap, used target availability to set eligibility and enumerated draws from existing records. Same-season forecasts require measurements that may only be available at harvest. Sites, seasons, labels and predictions recur, and neighboring Iowa comparisons share observations. We present deletion checks as sensitivity analyses and make no claim of statistical significance. [Friedli and colleagues (2026)](https://doi.org/10.1007/s13253-026-00749-2) study prediction and uncertainty using this Swiss archive. The shared data prevent counting that work as independent confirmation.

## Reproducibility and chronology

The public Git history records [the original plan](https://github.com/maldonado-research/TMD/commit/944b09eb082a07b16df2d56d55c43d845ad44b28), [external checks](https://github.com/maldonado-research/TMD/commit/977ee516e6344b8c22892125be58b632d104e48f), [coverage decision](https://github.com/maldonado-research/TMD/commit/3b1b4388761432ca4c0b749db1188ffdc8b8da6c) and [Swiss and Luxembourg forecasts](https://github.com/maldonado-research/TMD/commit/5aeb98c610adce1f6d6927e592497cab0b5e9456) before their scoring. The subsequent [Iowa plan](https://github.com/maldonado-research/TMD/commit/fff084977193aa851e39667bd4f7dda5eb80f528) and [Iowa forecasts](https://github.com/maldonado-research/TMD/commit/6c96ddebc0fc4d94fd0065547304d19a528d4e57) preceded scoring Iowa. All data were public. There was no external blinding.

From this directory, run `sh replay.sh`. The numerical replay uses the Python standard library and sha256sum. We tested CPython 3.12.14. It checks the inputs and frozen files, recalculates predictions and results and compares CSV bytes. Different Python versions may differ in floating point formatting or the implementation of covariance. Run `python3 -B draw.py` to regenerate the optional chart with Matplotlib 3.10.8.

To rebuild inputs from the [linked sources](SOURCES.md), put the six files named in [raw.sha256](raw.sha256) and the pinned edwards.oats.txt in a directory called raw. Use a new empty output directory. The extractor checks the original hashes. The offline Iowa replay begins with the archived forecasts and deficits. The source command below checks both against the original table.

```sh
python3 -B extract.py raw rebuilt rebuilt
diff -r data rebuilt
python3 -B iowa.py source raw/edwards.oats.txt
sh replay.sh
```

AI assisted with archive searches, analysis, independent computational cross-checks, programming and writing. This report has not undergone independent peer review. Original code is under MIT and original documentation under CC BY 4.0. See [credits and terms](SOURCES.md) for all outside sources.
