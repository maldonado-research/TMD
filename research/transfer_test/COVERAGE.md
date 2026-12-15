# Missing-location sensitivity and a leader diagnostic

After parsing the input records and availability, before forecasting or scoring, we found that four site-by-trait tables have identifiers but no complete observations. The [original intersection rule](DESIGN.md) therefore excludes yield in 2021 (L12) and 2022 (L1), and protein in 2017 (L9) and 2022 (L1). Keep these exclusions in every primary result.

As a separate sensitivity analysis, apply the same rules to these years after removing only site codes with zero complete entries for the endpoint that year. Keep these additional panels distinct. Report them alone and combined with the planned panels, using equal weight per site-year. No refitting. Use the same choice of plot labels at each donor for all varieties. Within each trait, score the agreement of the dispersion and leader diagnostics at the year level.

Also record, before opening test responses, the total variation distance between the two distributions over predicted leaders. It bounds the extent to which the strategies can differ in average leader loss as a fraction of the test range. Report where a lower squared error does and does not translate into lower leader loss. Use normalized tie-aware probabilities over the enumerated selections. This is a bound, not another primary test.
