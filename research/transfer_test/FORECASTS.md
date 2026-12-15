# Forecasts before opening the responses

[Plan](DESIGN.md) · [External checks](EXTERNAL.md) · [Coverage decision](COVERAGE.md)

The data split used availability, including the missingness of target records. The extractor wrote inputs and reserved outcomes to separate locations. At this point the fitting and forecast script has only read the input files. No target values or score calculations have been inspected. A separate checking script is being prepared for use after the forecasts are frozen. All source data are public.

- From 87 earlier Swiss panels the matching weight is **81.7288%**. The California reference gives **85.9483%** from 43 panels. These stay fixed across the Swiss and Luxembourg tests. [Panel calculations](training.csv) · [Weights](weights.csv) · [11,390 combinations, including secondary checks](blends.csv)
- The primary Swiss roster includes six harvest years, five sites per year and 53 variety appearances summed over years. Some varieties recur. Each appearance has counterpart measurements at every evaluation site. The 2021 and 2022 yield comparisons are secondary under the [coverage rule](COVERAGE.md).
- In the six primary yield years the three-site draw has lower raw and centered dispersion than the one-site draw. The algebra therefore favors three sites on average squared error against **any fixed target** under the stated selection schemes. In the extra 2022 comparison the centered ordering reverses.
- For 2020 yield, the one-site and three-site draws allocate exactly the same probability to every candidate leader. There can be no difference in their expected leader loss or hit rate regardless of the held-out measurements. The same is true for 2018 protein. Other years remain open empirical comparisons. Keep these ties in the scoring. [Frozen probability vectors](leaders.csv) · [Dispersion and total variation](dispersion.csv)

The word “forecast” denotes an estimate from a specified subset of an existing archive. We do not claim real-time availability at harvest or complete blinding by an external party.
