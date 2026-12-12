# Can private mutation counts predict fruit production in the field?

**The average squared prediction error increased at both sites under the published line-number match.** For each of 20 Arabidopsis lines we predicted mean fruit production using the other 19 lines at that site. A linear model with the number of private single-nucleotide mutations per accessible base made larger mean squared errors than the training lines’ average. This comparison concerns a line’s combined reproductive performance. It cannot identify the effect of one mutation, its transmission to offspring or its establishment in a population.

| Lines | Site | Outcomes observed / planted | Training mean MSE | Linear model MSE | Gain | Lines improved |
|---|---|---:|---:|---:|---:|---:|
| Primary | Michigan | 2,792 / 2,800 | 0.12238 | 0.13664 | −0.01427 | 10 / 20 |
| Primary | Virginia | 2,800 / 2,800 | 118.81962 | 132.25062 | −13.43100 | 8 / 20 |
| All matched | Michigan | 6,427 / 6,440 | 0.12596 | 0.13271 | −0.00674 | 23 / 46 |
| All matched | Virginia | 6,440 / 6,440 | 124.91731 | 125.56143 | −0.64413 | 30 / 46 |
| Stricter, exploratory | Michigan | 2,513 / 2,520 | 0.12446 | 0.13492 | −0.01046 | 11 / 18 |
| Stricter, exploratory | Virginia | 2,520 / 2,520 | 104.83245 | 126.40806 | −21.57561 | 7 / 18 |

Gain equals the training mean’s squared error minus the linear model’s squared error, averaged equally over held-out lines. Positive values favor the linear model. The unit is (fruits per starting seed with an observed outcome)². Compare forecasts within each site because fruit production differs sharply between sites. In the larger Virginia sample the linear model improved 30 predictions out of 46, yet the larger errors on other lines outweighed those improvements. [Design](../DESIGN.md) · [Every held-out prediction](forecasts.tsv) · [Results and line rosters](results.json)

## Linking the two studies

[Roles et al. (2016), Methods and Table 1](https://jeffreykconner.com/wp-content/uploads/2021/01/evo.12913.pdf) report a random subset of 50 generation-25 mutation-accumulation lines from the Shaw Columbia collection. [Weng et al. (2019), Materials and Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC6366913/) describe the same founder, source laboratory and generation-25 material at Maryland. They explicitly cite the Roles field assays as measurements on these lines. [Kreutzmann et al. (2022)](https://doi.org/10.1007/s10682-022-10210-8) describe the original propagation numbers. Their [workbook, ST1](https://static-content.springer.com/esm/art%3A10.1007%2Fs10682-022-10210-8/MediaObjects/10682_2022_10210_MOESM1_ESM.xlsx) associates Shaw numbers with Weng counts and separate Rutter field ranks for 24 selected lines. Fourteen of those numbers occur in Roles Table S5. That workbook supports the naming scheme only. Its total mutation counts differ from our private substitution counts and neither its counts nor its ranks enter the analysis.

We matched the original integer identifiers in Roles Table S5 to the Weng roster, excluding six ancestor labels prefixed with P. Each source has unique line labels. Of 50 field lines, **46** appear among the 107 sequenced lines. The four without Weng records are 12, 87, 93 and 95. The two studies describe corresponding lineages. The analysis assumes the numbered lines retained their identities across assays. The field seeds were propagated descendants. The article and supplement describe different generation offsets from storage, so we use generation 25 only as a lineage label. We cannot independently verify every cross-study identity or establish that every sequenced variant was present in each field descendant. The design called for a verified crosswalk. Treat these same-number analyses as conditional and exploratory. “Primary” names the intended subset.

As a check, the two site means for each of lines 49, 59, 69 and 119 agree at the printed precision with the eight seed-trial values in [Rutter et al. (2012), Table 1](https://jeffreykconner.com/wp-content/uploads/2021/01/RutterEvol-2012.pdf). That paper shows no seed-trial value for line 29 and gives a different sowing year from Roles. Roles mentions five previously reported lines. We use only the Roles outcomes and count no earlier report as an independent replication.

The [0.14.0 plant benchmark](https://doi.org/10.5281/zenodo.24427842) used the 48 lines marked with an asterisk in Weng Table S1. Twenty appear in Roles. The stricter check removes lines 43 and 69 from these twenty because a separate shared-event table names them in ancestral records. The common founder, additional shared mutations in the larger set and incomplete carrier labels limit independence. The three samples overlap.

## What counts as a reproductive outcome?

Roles et al. planted 140 seeds per line per site, distributed across five sublines. Their total fitness variable is germination × survival to flowering × fruit count. Failure to germinate or to survive contributes zero. A plant that flowered but went missing before harvest has an unknown fruit count. In Michigan 14 of 7,000 mutation-accumulation plants had that outcome. In Virginia all 7,000 outcomes were recorded. The article also reports one missing Michigan ancestor, outside the analysis. These counts measure fruits, with no subsequent measurements of viable offspring or allele frequencies.

The [Dryad record](https://doi.org/10.5061/dryad.5rg73) required authentication for the full individual file. The journal [supplement, sections 2, 3 and 5.8, Tables S1 and S5](https://academic.oup.com/evolut/article-abstract/70/5/1039/6851755#supplementary-data) supplies the design, variable definitions and raw line means needed here. We reconstructed only aggregate totals and denominators. We did not use the limited public preview for scoring.

For a printed mean of $m/1000$, an observed count $n$ and an integer fruit total $T$, rounding requires $2|1000T-mn| \le n$. Because $n$ is at most 140, at most one total works for a given denominator. For each Michigan line we tried denominators from 140 down to 126, allowing all 14 missing plants to occur in one line. The **largest compatible denominators sum to exactly 6,986**, the published total. Lowering any one of them would violate that total. Thus the denominators and fruit totals are unique under the reported design and rounding.

- Lines 38 and 40 each have 138 observed Michigan outcomes.
- Lines 5, 12, 14, 20, 34, 58, 69, 74, 112 and 117 each have 139.
- Every other Michigan line and every Virginia line has 140.

[Derived field counts](field_counts.tsv) sum to 4,311 fruits in Michigan and 280,973 in Virginia. Dividing by 6,986 and 7,000 reproduces the published total-fitness means of 0.62 and 40.14. Dividing the same totals by 620 and 1,606 flowering plants with fruit records reproduces the conditional means of 6.95 and 174.95. The extractor compares every PDF value to its TeX source. It also checks that each printed standard error permits an integer sum of squares of the same parity as its fruit total.

## Forecasts and missing harvests

For each line we sum the six private single-nucleotide mutation counts in [line_counts.tsv](line_counts.tsv) and divide by accessible sites. The model scales this ratio to 100 million sites for numerical convenience. It uses an intercept and this single predictor. For every held-out line both the regression and the reference mean use only the other lines from the same cohort and site. The target is observed fruits divided by the number of starting seeds with known outcomes. The folds share training lines and the two sites share line identities. These results describe prediction in the observed sample.

The Michigan estimate excludes missing harvests. In an exploratory sensitivity check we assigned every missing flowering plant the same hypothetical count, refit all folds, and used the full denominator of 140. Seven fruits approximates the recorded Michigan conditional mean, 14 doubles that rounded value, and 100 tests a much larger assignment.

| Fruits assigned per missing plant | Primary gain | All matched gain | Stricter gain |
|---:|---:|---:|---:|
| 0 | −0.01422 | −0.00683 | −0.01053 |
| 7 | −0.01560 | −0.00582 | −0.01081 |
| 14 | −0.01703 | −0.00485 | −0.01119 |
| 100 | −0.03800 | +0.00400 | −0.02356 |

The primary result retains its direction in these four scenarios. The larger matched sample changes direction at the highest assignment. Real lost plants may differ in fruit production, so these common assignments provide scenarios only.

See the [unequal harvest allocations and line-matching checks](../harvest/README.md) for the exact per-plant threshold, total-budget threshold and the influence of a single line.

## Reproduction and sources

Run from this directory with Python 3.10 or later. The offline checks use the standard library. The independent calculation uses 60-digit arithmetic and the deleted-residual identity for ordinary least squares.

```sh
python3 -B score_field.py | diff - results.json
python3 -B score_field.py --forecasts | diff - forecasts.tsv
python3 -B check_field.py
```

For a source-level check, download the journal's **evo12913-sup-0001-SupMat** ZIP from [Supplementary data](https://academic.oup.com/evolut/article-abstract/70/5/1039/6851755#supplementary-data). The extractor uses Poppler's `pdftotext` and verifies all three hashes before parsing. The archive contains the original supplement by Angela J. Roles, Matthew T. Rutter, Ian Dworkin, Charles B. Fenster and Jeffrey K. Conner. [Article DOI](https://doi.org/10.1111/evo.12913)

```sh
python3 -B extract_field.py /path/to/evo12913-sup-0001-supmat.zip | diff - field_counts.tsv
```

| Source | SHA-256 |
|---|---|
| Journal ZIP, 107,372 bytes | `d4f5871c8e8181b0a8b8233143f872e416a0df8253f96482fe33b3508146e3ba` |
| evo12913-sup-0001-tableS1-S5.pdf | `e0665df24c95eb44b37b496ac7440df5992596c581f1df7d5c1e40690fc2f3e6` |
| evo12913-sup-0002-tableS1-S5.tex | `377917519c311cab24874cd9e4586bd83a621997858d50eb6d2ef8c8e8594961` |
| Prior plant line_counts.tsv | `4b3ddd65aee80114aec18d95cbd49d0df35b4e1326c1e76a3b215463395ea218` |

The bundled Weng counts are byte-identical to the [pinned plant benchmark table and extraction code](https://github.com/maldonado-research/TMD/tree/7777309b1d84f374b82a879886f8b5559f572946/research/first_window/plant). The earlier extraction excluded one rejected call and retained three inconclusive calls across the full roster. It groups complementary substitutions, excludes shared calls and indels, and preserves the study’s coverage and subset flags. The original [Weng et al. supplement](https://doi.org/10.25386/genetics.6456065) by Mao-Lun Weng, Claude Becker, Julia Hildebrandt, Manuela Neumann, Matthew T. Rutter, Ruth G. Shaw, Detlef Weigel and Charles B. Fenster is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
