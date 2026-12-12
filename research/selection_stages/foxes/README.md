# Arctic fox survival and lifetime cub counts

**Exploratory, retrospective analysis of a selected sample.** Do aggregate mutation measures help estimate reproductive output for a fox omitted from the fit? In the 28 focal foxes, a higher proportion of homozygous predicted loss-of-function (LoF) genotypes was associated with fewer cubs. Including that proportion reduced mean squared error by 15.16% relative to the training mean. Its advantage beyond genome-wide heterozygosity was smaller and sensitive to individual foxes.

## What changed with the endpoint

Each percentage is the reduction in pooled leave-one-animal-out mean squared error (MSE). The first three model columns compare single predictors with the mean of the training animals. The last two compare a two-predictor model with heterozygosity (H) alone. A negative value means larger errors. Syn denotes the homozygous synonymous proportion.

| Quantity estimated | Animals | LoF vs mean | Syn vs mean | H vs mean | Add LoF to H | Add Syn to H |
|---|---:|---:|---:|---:|---:|---:|
| Cub count from tagging, focal | 28 | +15.16% | +8.65% | +7.46% | +5.94% | −3.14% |
| First-year survival, focal | 28 | +3.72% | +11.51% | +18.44% | −5.35% | −6.97% |
| Cub count among focal survivors | 14 | +26.34% | +0.77% | −12.28% | +27.51% | −32.61% |
| Cub count among both groups' measured adults | 18 | +23.33% | unavailable | −15.06% | +28.00% | unavailable |

For the 28 focal animals, LoF alone reduced root mean squared error from 6.95 to 6.41 cubs. The H-only model gave 6.69 and H plus LoF gave 6.49. The synonymous comparison also improved upon the mean. General homozygosity, ancestry, environment or shared family background could account for some of the signal. Adding LoF to H worsened survival predictions in every deletion check.

### Influence of one animal

Each check removed one animal, then rebuilt every remaining fold including the baseline. The ranges describe sensitivity to these deletions. They carry no confidence level.

| Quantity | LoF vs mean, min to max | Positive deletions | Adding LoF to H, min to max | Positive deletions |
|---|---:|---:|---:|---:|
| Cub count from tagging | +3.55% to +23.33% | 28/28 | −1.93% to +13.12% | 26/28 |
| First-year survival | −1.58% to +10.84% | 26/28 | −7.13% to −1.78% | 0/28 |
| Focal adult cub count | −0.58% to +38.85% | 13/14 | −6.74% to +38.37% | 13/14 |
| Pooled adult cub count | −0.15% to +34.43% | 17/18 | −2.91% to +36.33% | 17/18 |

Removing F11, a nine-year-old with 20 cubs, reversed the LoF advantage over the mean in both adult sets. Among the 28, removing either F11 or F04 (26 cubs) reversed the advantage of adding LoF to H. The 18 adults include all 14 focal adults. Their scores provide a sensitivity check on the same study.

## Who enters the analysis

The investigators chose 37 foxes to cover ancestry and variation in fitness. Figure 1 includes 35 with known rodent abundance phase at birth. Of these, 21 survived the first year. The authors could confidently assign lifetime reproductive success (LRS) and average litter size to 18. The larger demographic sample in Figure 2 lacks these paired genetic measures.

| Group | Sampled | In survival panels | Survived first year | With adult LRS | Recorded zero LRS |
|---|---:|---:|---:|---:|---:|
| Focal | 30 | 28 | 14 | 14 | 3 |
| Secondary | 7 | 7 | 7 | 4 | 0 |

- The focal group has both survival outcomes, an adult count for every included survivor and the synonymous comparison. Those properties motivated its selection for the joint analysis.
- The **derived count from tagging** assigns zero to the 14 recorded first-year nonsurvivors. This assumes they died before reproducing, based on sexual maturity at about one year. The remaining 14 counts come directly from adult LRS, including three observed zeros. The resulting 28 values contain 17 zeros and sum to 111 parent–cub records. Two focal foxes absent from the survival panels stay out. No recorded LRS value was overwritten.
- The secondary group has no observed first-year failures in this sample. Three surviving adults have no confidently assigned LRS in the workbook and remain missing. The other four were all female and aged two. The 18 observed adult counts sum to 124. Summing across parents may count a cub twice.
- LRS measures estimated lifetime cub production. Survival came from sightings and parentage. The authors inferred death after at least three years without a sighting. Age and reproductive opportunity vary across adults, and follow-up completeness cannot be independently checked here. Adult-only models condition on first-year survival. They combine subsequent survival, breeding opportunities and litter production.

## Scope and design

The source records aggregate genetic measures and outcomes in the **same foxes**. They do not establish which variants were transmitted, or what became of individual offspring. The data do not support a causal estimate or a direct test of a mechanism connecting inheritance to reproductive success.

The available panels supply no family key for the genomic cohort. Related animals can appear in different folds. The sample was selected in part for fitness variation and the published association informed this reanalysis. All comparisons are exploratory. These results cannot quantify out-of-family performance or population-wide prediction error.

Models use ordinary least squares with an intercept on raw counts, or a linear probability model on survival. Forecasts are floored at zero and survival forecasts capped at one. Each prediction uses only the remaining animals for fitting. The reference mean and H baseline use the same folds. Gain equals one minus model MSE divided by baseline MSE. Survival MSE is the Brier score. The original study used different models, including sex and rodent phase. These simple comparisons do not adjust for those factors, age, ancestry or family structure. No model was selected by optimizing the test errors.

## Data source and transformations

Derived from Malin Hasselgren, Nicolas Dussex, Johanna von Seth, Anders Angerbjörn, Love Dalén and Karin Norén, [*Strongly deleterious mutations influence reproductive output and longevity in an endangered population*](https://doi.org/10.1038/s41467-024-52741-4), *Nature Communications* **15**, 8378 (2024). [Source Data workbook](https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-024-52741-4/MediaObjects/41467_2024_52741_MOESM4_ESM.xlsx), figures 1 and S2, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The linked [Dryad README](https://doi.org/10.5061/dryad.7wm37pw2r) supplies a variable guide. All numeric data here come from the publisher workbook. The authors did not perform this cross-validation.

The export removes population names, assigns local row labels, joins plot panels and retains missing values as blank cells. It omits the demographic tables and contains no sequence or den records. Source workbook SHA-256 is `ec1ceb562cb1cfe122b14bc0be3f030300294d7c230a2ca156c8687f17220c54`.

- Figure 1 panels d/h/l report survival, b/f/j age, a/e/i LRS and c/g/k average litter size. Within each trio, the extractor checks matching plot index, outcome, sex, phase, ancestry and group. It pairs LoF, missense and H by that ordering. It links across trios using exact, unique LoF and missense values, then verifies H and metadata. Labels such as “Data 1” restart between outcomes.
- Figure S2 panels a/b/c report synonymous, missense and LoF proportions against H in 30 focal animals. Row order and H match within the trio. The linked measures agree with Figure 1 for the 28 focal foxes there. These checks support the row alignment but cannot verify the original animal IDs. Two pairs share the displayed H value (1.41 or 1.81). Testing all four placements of Syn within those pairs leaves all comparison signs unchanged. Syn vs mean for the 28 counts ranges from +8.65% to +8.95%.
- `het_kb` is heterozygotes per kilobase. Each `*_hom` measure divides homozygous genotypes in that class by all scored LoF, missense and synonymous genotypes for that animal. They are proportions. The missense measure supports the join. `survival` is one for first-year survival and zero for failure. `age` is years of life, `lrs` is cubs and `litter_size` is the reported average. Sex, ancestry and phase labels follow the source. Blank cells indicate that a value was unavailable in the linked panels.

## Reproduce offline

From this directory, run with Python 3.10 or newer. No extra packages or network connection are needed.

```sh
python -B analyze_fox.py
python -B -m unittest -v test_fox
```

The first command verifies `fox.csv` and recomputes all four output tables in memory. The tests independently solve each held-out fit with exact rational arithmetic and check denominators and sensitivity. Use `python -B analyze_fox.py --write` to regenerate the outputs.

| File | Contents |
|---|---|
| `fox.csv` | 37 anonymous linked rows, with original missing outcomes preserved |
| `summary.csv` | 18 comparisons, mean squared, root mean squared and mean absolute errors, gain fractions and deletion ranges |
| `folds.csv` | 492 held-out observations and forecasts, before and after clipping |
| `deletions.csv` | 404 recomputed comparisons after animal deletions |
| `syn_ties.csv` | 24 checks of the two tied H pairs, where 1 means swap the two Syn values |

To check the optional extraction, save the linked workbook as `source.xlsx` and run the following commands. The extractor accepts only the pinned source checksum.

```sh
python -B extract_fox.py source.xlsx rebuilt.csv
python -c "from pathlib import Path as P; assert P('fox.csv').read_text() == P('rebuilt.csv').read_text()"
```
