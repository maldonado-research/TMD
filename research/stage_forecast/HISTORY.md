# Do seed measurements add information once other spring samples are available?

This is a follow-up chosen **after** the site forecast, regional partition and simple historical benchmark were scored. The other three Swedish samples pooled with half a count per line scored +0.24717 nats relative to equal shares. That exceeded the mean for any of the trait forecasts examined. Can adding laboratory seed size improve on information about how the same lines fared at other sites?

For each target site, exclude all of its counts from all fitting steps. Define a score for each line as the log of the sum of its counts at available reference sites plus 0.5 inside the log. To train, use each of the three remaining sites in turn as the outcome and construct its score from the *other two*. Standardize separately within each roster. Use the original penalty and equal site weights. At the test site, use all three training sites as the reference. Keep the same 184 lines. Compare five fixed alternatives.

1. The simple smoothed historical benchmark already scored.
2. A fitted coefficient on the historical score alone.
3. History and the adult index.
4. History and laboratory seed size.
5. All three.

The comparison of interest is 5 versus 3, then 4 versus 2 and all against 1. Report all four sites for both scoring rules. Also show penalties 0.01 and 1. We expect the seed advantage to be smaller after accounting for previous observations of the same lines. This test cannot establish how a new lineage would perform.
