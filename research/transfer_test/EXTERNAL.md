# Additional test and scoring conventions

Recorded after the Swiss plan and before extracting any outcomes. The two Swiss primary tests stand. We learned about three additional archives during the design search. We inspected their documentation, identity keys, replication and coverage. The following checks are secondary. They cannot rescue a failed primary result.

## Transfer without refitting

Apply both weights from test A unchanged to the 2019–2024 [spring wheat](https://doi.org/10.5281/zenodo.15297136), [barley](https://doi.org/10.5281/zenodo.15297303) and [oats](https://doi.org/10.5281/zenodo.15297404) archives in Luxembourg. Use harvest year and the recorded site key. Use site town for sensitivity when omitting locations. Join harvest and spatial design by spatial design ID. Group entries by variety within file, site and year only. Require one finite nonnegative marketable yield (yield_biomass) per block 1, 2, 3 and at least five complete varieties at the site. As in Switzerland, input 1 and reserve 2 and 3. Report each crop separately. Expect the Swiss weight to beat 50% in all three and 75% in at least two. Site, year and entry code systems differ from the Swiss archive. The same genetic material could appear in more than one country.

## Conventions for Switzerland

Apply the common roster to both tests within yield. For the United States weight, take the raw California yield columns already extracted in 0.21.0 (three complete blocks), through 2010, giving each eligible site-year one vote. This reference file has been analyzed before. Neither weight uses any Luxembourg values.

In test B use the precision of the source decimal strings for ranking, retaining exact ties. The gap in mean squared errors uses all varieties equally and the mean of the two target repetitions for yield. Compute differences for raw levels and for vectors centered by subtracting each vector's own mean over varieties. The primary agreement diagnostic compares the raw dispersion ordering with the ordering by mean leader loss across the even sites for a year. Count strict agreement only. Report the centered diagnostic separately. Include the mean of all available odd sites for protein too. Only the three-record yield comparison is equal cost.

As a scale-free check on first-place forecasts, report how often a random selection gets first place under the observed tie pattern. Record the whole probability vector over varieties without reading the test outcomes. A predicted probability is the fraction of source selections picking an entry, with fractional credit for ties. It is not a calibrated probability that the entry truly leads.
