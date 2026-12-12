# An additional cross-study check

This exploratory comparison is specified after the first two panels were examined and before scoring transfer. It must be reported regardless of direction. We have inspected the relevant column definitions, condition labels, source support and roster counts. The source studies and aggregate survival patterns are known.

A fixed rule will carry measurements of 245 shared Arabidopsis accessions in four European single-plant conditions (Madrid and Tübingen, two conditions each) into a separate California experiment. The endpoint in California is share of recorded silique output, conditional on each treatment's total. The offset is the number of study records for each accession in that California treatment. These units differ from the Swedish field experiment. The four European conditions supply predictors only. The California outcomes supply no coefficients, tuning choices or weights.

In each European condition write n for an accession's recorded starts, s for survivors and Y for estimated seed production. Let m be total seed production divided by total survivors over the 245 accessions in that condition. Use the following positive, smoothed indices.

* Adult output per survivor is (Y + m)/(s + 1).
* Survival is (s + 1)/(n + 2).
* Their product is (Y + m)/(n + 2).

Multiply each index by the California starting counts, normalize over accessions separately for each European source condition, then average the four predicted distributions equally. Compare the product with the adult index, and each rule with starting counts alone. Use equal treatment weights for mean log and Brier gains and show each treatment. Report single-source and source-site checks. Report the half-weight mixture of each forecast with starting share as a sensitivity check. No outcome-based selection among forecasts.

We also examine whether the product moves predictions in a useful direction even when it harms calibration. For distributions p and q from the adult and product rules, compute the directional derivative of average log score at p toward q. Concavity makes a nonpositive derivative a certificate that no common convex mixture in this direction can improve log score. Any interior optimum found using the test responses is descriptive only. Treat the 14 treatments as related conditions of one experiment. Do not claim independent population replication or equivalence of the outcome units.
