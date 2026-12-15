# Can a forecast survive a change of sites, years and varieties?

15 December 2026 UTC. Plan recorded before reading response values or calculating forecasts. The data are already public. We have seen descriptions and coverage by year, location, variety and repetition. The split and minimum counts were chosen with that information. This is a retrospective validation, with no independent custodian. It follows [0.21.0](https://doi.org/10.5281/zenodo.25217994), where a simpler weight beat some fitted weights.

## Data and separation

Use [Levy Häner and colleagues, Swiss winter wheat](https://doi.org/10.5281/zenodo.22106438), yield and grain protein tables only. Use numeric code suffixes for parity, and harvest years as recorded. Plot repetition labels need not be shared physical blocks. Retain finite nonnegative measurements. Require exactly one valid value in each yield repetition 1, 2 and 3, or one protein value per cell for protein. Keep the endpoints separate.

Fit a single yield weight on site-years from **odd** locations in 1990–2010, each with at least five complete varieties. No later data or even-site outcomes enter the fit. Test in 2016–2023 at **even** locations using only varieties absent through 2010 anywhere in either archive. The gap 2011–2015 does not enter the fit. Within each test year and endpoint take the intersection of complete varieties over every site represented in that year's source table. Require at least five new varieties, three odd sites and one even site. New means absent during training. Some entries recur across test years.

Before the main scoring pass record the training statistics, actual forecast weights, predicted winner probabilities and predictions for individual varieties. Reserve later even-site repetitions 2 and 3 and all later even-site protein values for scoring. Repetition 1 at the target is an input for the within-site comparison only. Odd sites in test seasons supply contemporaneous data for the between-site comparisons. These tests cannot establish performance before harvest.

## Primary test A · How much weight should a match receive?

Carry forward the 0.21.0 across-repetition rule. For a training panel, compute the ratio h of the mean sample covariance of two different repetition vectors across varieties to the mean sample variance of a repetition vector. Average over directions before taking the ratio. Skip zero denominators. Average h equally over eligible panels, add one, divide by two and clip to [0,1]. This gives a single weight w for all test site-years.

For each target variety, combine its first yield record with the first record of a uniformly chosen different variety from that site and year. Score the weighted average against repetitions 2 and 3 separately, then average. Average over every possible choice, giving each target variety equal weight. Divide each panel's squared error by the corresponding error from using the other variety alone. Report zero denominators and exclude them from normalized results. Compare the learned w with 0.50, 0.75 and 1.00. **Success requires strictly lower average standardized loss than both 0.50 and 0.75.** Count wins, report raw errors and the error for the unblended match. A secondary benchmark uses all training years through 2010 in [0.21.0 California wheat](https://github.com/maldonado-research/TMD/tree/53c670e2ac2e3be0d38a4b126e3823304e23f8b4/research/precision_test/data) with equal eligible panel weighting and the same formula, as a frozen cross-country check.

## Primary test B · Which variety leads elsewhere?

No measurements from the target location enter the between-site forecasts. Compare two ways to allocate three records **per variety** from the odd sites in the same season.

- **One site** uses all three repetitions at one uniformly chosen odd site.
- **Three sites** draws three distinct odd sites uniformly and one repetition uniformly per selected site. Use the same selected repetition for all varieties at that site. Use all possible selections. Average the three measurements and predict the highest yielding variety.

Split first-place credit equally across ties in the predicted values. Score against the mean of repetitions 2 and 3 at the held-out site. The loss is the yield of the actual leader minus the yield of the predicted leader, averaged over choices. A tie for highest target yield earns full hit credit for any tied leader. **Success requires lower mean yield loss with three sites than with one.** Report hit rates, wins and the loss from a uniform random choice. Also score choosing by the full average of all odd-site measurements, at greater cost. Comparisons use raw yield units. This is an audit of a forecasting claim, not advice for selecting or growing varieties.

For a second trait, compare one odd site against the mean of three distinct odd sites on protein percentage. Only one record per entry is available. Report loss in percentage points. This comparison has unequal input counts. No result on protein supersedes the yield result.

## A check on what can be learned without test outcomes

For the two equal-cost yield strategies, the expected vector of forecasts is identical because each plot gets the same marginal weight. Their **difference in expected squared error therefore does not depend on the target vector**. Compute the difference in input dispersion before scoring, then verify it for both absolute and within-site centered yield on the held-out panels. Report how often the rule selecting the smaller dispersion would also choose the smaller average leader loss by year. The latter is an empirical question. We predict agreement in a majority of the eligible test years. Do not count the squared-error identity as evidence of biological prediction.

## Reporting

Give each held-out site-year equal weight. Show each year's results, changes upon removing one site or one season, and distinguish between losses of a single selection and of a forecast averaged over all selections. Treat repeated sites, years, labels and forecasts as dependent. No significance test based on counting the site-years as independent trials. Show the two primary outcomes separately, including failures. Label any further checks after outcome access exploratory. No inference here about mechanisms of mutation, genetic dominance or heritable advantage.
