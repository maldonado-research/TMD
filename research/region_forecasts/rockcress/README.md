# Boechera stricta sibling weights and field fates

Wadgymar, S. M., R. M. Mactavish and J. T. Anderson (2018). *Transgenerational and within-generation plasticity in response to climate change: Insights from a manipulative field experiment across an elevational gradient.* [Dryad data](https://doi.org/10.5061/dryad.nf45q26), [Zenodo mirror](https://zenodo.org/records/4945767), [CC0](https://creativecommons.org/publicdomain/zero/1.0/). [Study](https://doi.org/10.1086/700097). See the [methods and Figure 1](https://www.journals.uchicago.edu/doi/full/10.1086/700097) and the archive's README_for_ME_field_Dryad.txt.

The authors drew one maternal family per population, then raised sibling mothers from each family in six field environments and a greenhouse control. The two offspring samples shared maternal lineages. Individual seeds in one sample were weighed. Seeds sown in the field were unweighed. The linkage here uses the pre-planting sibling mean as an indirect maternal trait. It cannot identify an individual seed's mass, a causal effect of seed mass, or variation across multiple genotypes within a source population. Each genotype × maternal environment has a single mother, so maternal environment and individual effects can covary with mass.

## Reproduction

Run `python extract_boechera.py` with the Python 3 standard library. For the sensitivity retaining repeated grid positions, run `python extract_boechera.py --retain-repeats --output-dir retained`. Either command accepts `--input-dir 4945767` for local copies of the original two CSVs. The extractor checks both archived SHA-256 hashes.

## Linkage and exclusions

1. The archive contains 10,493 field records and 2,642 sibling weights. These counts are each one lower than the corresponding design totals in the article. Keep observed rows only. Exclude the greenhouse maternal controls, leaving 9,012 field records and 2,267 sibling weights from six maternal field environments.
2. Require an exact match across population, maternal family or genotype code, mother ID, maternal garden and maternal treatment. Translate garden names to the archive's field codes. The six maternal IDs for GV183 differ between files. Excluding those unmatched mothers leaves 8,424 field rows and 2,126 sibling rows.
3. Retain weights only when Seed_ID equals Mom_ID followed by an underscore and Individual. Of the remaining records, 76 conflict on the mother prefix and six on the individual suffix. The 2,044 retained unique seeds supply 12–26 measured siblings per mother. Take the arithmetic mean of Seed_mass on its archived numeric scale, without filtering on any later sibling phenotype or germination flag.
4. Remove both sides of any repeated field garden × block × column × row coordinate. Ten rows at five such positions occur in the matched set. This leaves 8,414 field records, 1,527 recorded germinations in 2016 and 565 plants alive at the 2017 census. The sensitivity keeps all 8,424 matched records.
5. The 15 retained genotypes each have six distinct mothers. All 90 mothers appear at every offspring site. Of 540 possible mother × site × treatment cells, 539 appear. PM119 has one North Pole record under snow removal and none under control. No missing cells are converted to zero.

## Outputs

Only the site totals for the two versions are bundled here. The extractor regenerates all four tables below.

- `boechera_siblings.csv` gives the individual sibling weights and original CSV row numbers.
- `boechera_field.csv` gives each field seed, original CSV row number, grid position, maternal sibling mean and count, and binary outcomes. Survival is missing for seeds that did not germinate.
- `boechera_cells.csv` gives raw counts by mother, offspring garden and treatment. G is Gothic, PM is Peanut Mine and NP is North Pole Basin. Treatments c and r indicate ambient snow and snow removal, respectively.
- `boechera_sites.csv` sums counts over offspring treatments. The 270 rows represent 90 mothers in three gardens. For germination per field seed use n_germinated_2016 over n_field. For survival conditional on germination use n_alive_2017 over n_germinated_2016 only where the denominator is positive. For establishment through 2017 per field seed use n_alive_2017 over n_field.
