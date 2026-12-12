# Can early measurements predict which lineages contribute more later?

**Mutation by Natural Dominance · Research report and methods supplement 0.17.0 · Ricardo Maldonado · 12 December 2026 Pacific**

**Seed size in Sweden and past flowering in the US helped predict the composition of later field samples. The advantage depended on which plants and places we predicted.** In Sweden, seed size helped distinguish lines from the same region but made the predicted shares of the regions worse. In US partridge peas, earlier flowering rates helped predict how many of the pods came from each family of siblings. For their open-pollinated offspring, planting counts alone did better at every site than the combined model fitted to offspring at the other sites.

These data test what happens to lineages already present. A later excess can arise because more plants reached reproduction, even if each reproductive plant produced the same number of pods. The forecasts cannot establish a bias in how mutations arise, a genetic dominance effect or the cause of the associations.

![Site averages relative to starting shares and the opposing contributions of Swedish regional totals and within-region predictions. The tables below give the values.](forecasts.png)

## Two tests specified before scoring

The [previous report](https://doi.org/10.5281/zenodo.25115096) compared Swedish traits by rank. Here we ask how well each model predicts a whole distribution at a site excluded from fitting. An example of the target is the fraction of all pods coming from one family, conditional on the pod total. Each site gets equal weight. Positive gains mean that the forecast assigned higher probability on average on the log scale to what we observed. The unit is a nat per sampled plant or pod. A gain of 0.111 nats corresponds to a factor of about 1.117 in geometric mean assigned probability. It is not a change in the amount of reproduction.

| Test and target | Adult alone vs starts | Early alone vs starts | Both vs starts | Both vs adult | Sites favoring the addition |
|---|---:|---:|---:|---:|---:|
| Sweden, spring sample | +0.00362 | +0.11768 | +0.11460 | **+0.11098** | 3/4 |
| US, pods of later siblings | −0.03063 | +0.14803 | +0.13253 | **+0.16316** | 3/3 |
| Sweden, site and region excluded | −0.02835 | +0.01281 | −0.00003 | +0.02832 | 4/4 |
| US, training restricted to earlier years | −0.01452 | +0.10313 | +0.09119 | +0.10571 | 3/3 |
| US, offspring, exploratory | −0.01867 | −0.00940 | −0.01887 | −0.00020 | 1/3 |

In both primary comparisons the early measurement alone had a slightly higher mean score than the combination. The same ordering held under the Brier score, which evaluates squared probability errors. Adding the early measurement to adult output lowered mean Brier loss by 0.001961 in Sweden and 0.010015 in the US. Dropping any one test site from the average left a positive log gain over the adult model, ranging from +0.065 to +0.171 and +0.104 to +0.219 respectively. Changing the ridge penalty from 0.1 to either 0.01 or 1 also left these gains positive. Folds share training data. The sites, families and samples provide no basis here for treating thousands of individual observations as independent replications.

[Design](DESIGN.md) · [Site gains](gains.csv) · [Averages and omissions](summary.csv) · [Losses and coefficients](losses.csv) · [Predictions](predictions.csv)

## Sweden • Why did seed size hurt at one site?

[Brachi et al.](https://doi.org/10.7554/eLife.107477.3) reported that beach accessions had relatively large seeds and high representation after a full life cycle despite low common-garden fecundity. We used 184 *Arabidopsis thaliana* lines with complete measurements, accounting for 687 of 715 assigned plants in four spring samples. Equal seed numbers give equal starting shares. The adult index averages eight standardized estimates of mature stem area, a proxy for fecundity. The early measurement is laboratory seed size. The same lines occur across sites. Only their spring outcomes at the test site are held out. The auxiliary garden estimates include two locations shared with this study. This is a retrospective comparison across designs.

The combined model lost to adult output alone at SR. Separating each forecast into a share for each region of origin and a share for each line within that region revealed the same two opposing effects at all four sites.

| Site | Change for regional shares | Change within regions | Total change |
|---|---:|---:|---:|
| NA | −0.01048 | +0.26022 | +0.24974 |
| NB | −0.07715 | +0.10987 | +0.03272 |
| SR | −0.10950 | +0.03932 | −0.07017 |
| ST | −0.06767 | +0.29929 | +0.23163 |
| Mean | **−0.06620** | **+0.17717** | **+0.11098** |

This exploratory calculation uses the log score chain rule. Write $y_i$ for observed shares, $p_i$ for the combined forecast and $q_i$ for the adult forecast. A subscript $g$ denotes a regional sum. Factoring each line probability into two factors gives

$$
\sum_i y_i\log\frac{p_i}{q_i}
=\sum_g y_g\log\frac{p_g}{q_g}
+\sum_g\sum_{i\in g}y_i\log\frac{p_i/p_g}{q_i/q_g}.
$$

This suggests a forecast that fixes each region's share at its starting proportion and uses the model only to allocate probability within regions. Multiplying each $p_i$ by $a_g/p_g$, with $a_g$ the region's starting share, requires no test outcomes. The mean gain over equal shares rose from +0.11460 to **+0.18916**, positive at all four sites. The identity explains the increase exactly. We chose this rule after examining the errors, so it needs a new test. Applying the same constraint to a model already using latitude, longitude, adult output and seed size **reduced** its gain from +0.22560 to +0.21402. [Partition](partition.csv) · [Alternative forecasts](geography.csv)

**Withholding the source region is a different test.** We removed each region's lines from all training sites and evaluated the mix within that region at the held-out site. All 12 cells contributed data. The three regions contained 16, 50 and 118 lines. Scores use the observed regional sample sizes for weighting within each test site. The combined model gained +0.02832 nats over adult output but effectively tied equal shares (−0.000031) and had higher Brier loss than either. The adult model itself lost to equal shares at every site.

**What if other spring samples are available?** Simply pooling counts from the three other sites with half a count added per line scored +0.24717 against equal shares. We then recorded a [nested comparison](HISTORY.md). Training each historical predictor used only the two sites other than its training target and the outer test site. With history and adult output already available, adding seed size gained +0.01995 on average. The site gains were +0.11028, −0.03371, −0.07543 and +0.07868 in table order. The full model beat simple pooling by +0.03249 on the log scale but lost 0.000269 on the Brier scale. Historical counts carry information about these particular lines. A new line would have no such history. [History scores](history.csv) · [Seed increments](history_seed.csv) · [Swedish sources and limitations](sweden/README.md)

## US partridge peas • Does the signal persist into the next generation?

[Shaw et al.](https://doi.org/10.1093/evlett/qrag013) studied adaptation in three field populations of *Chamaecrista fasciculata*. Our target differs from theirs. Across 314 crosses, we grouped plants by site and pollen parent into 110 families. Different siblings were grown in each year. For each family at its own site we pooled 2015–16 records. The early variable was the fraction of records reaching flowering. The adult variable was log of one plus pods per flowering plant. A family without a flowerer received the site-wide pods-per-flowerer rate before transformation. We gave each family its recorded 2017 planting count as the starting weight.

* **Later siblings.** Holding out the 2017 outcome at each site, adding flowering improved log score by +0.05162 at CS, +0.28245 at GC and +0.15542 at KW. The primary fit used 2017 outcomes at the other sites. Training only on their 2015 predictors and 2016 outcomes still improved predictions at all three sites. A historical pods-per-start predictor alone gained +0.09316 over starts. Adding 2016 seed mass to the combined model gained only +0.00736, with a negative result at one site. We linked 1,772 masses, covering every family.
* **Offspring.** The field mothers grew in 2016. Their open-pollinated offspring planted in 2017 have unknown fathers. The group label is the recorded maternal grandfather. We fitted the relationship to offspring outcomes at the other sites, using the preceding sibling measurements as predictors. Only 96 groups were represented and 64 produced pods. Nine of the 14 absent groups had produced pods in 2016. All three fitted models lost to planting counts at every site. Planting was selective, so unrepresented families cannot be classified as reproductive failures.
* **Same 96 family groups and same predictions.** We froze the model fitted to siblings at the other sites and kept its scores for the represented groups. Using the respective planting counts, this transferred model gained **+0.13172** for siblings and **−0.05765** for offspring against starts. Offspring results by site were −0.10232, −0.10131 and +0.03069. At CS and GC no positive multiple of the transferred scores can beat starts. For a fixed score vector $z$, the gain at scale $t$ is $t\sum_i y_i z_i-\log\sum_i a_i e^{t z_i}$ with normalized starting shares $a$. Its second derivative is minus a weighted variance. The slopes at zero were negative at both sites. This argument applies separately to those two sites and this fixed direction.
* **Changing the question changes the result.** Giving each family the same starting weight and scoring normalized pods per planting record gave +0.01657 for offspring. This weights rare families more heavily and changes the target. Dropping repeated planting positions changed that value to −0.00844. For the original target, dropping repeats kept the matched gains positive for siblings (+0.12522) and negative for offspring (−0.06900).

KW has 60 repeated G1 planting positions accounting for 993 of 1,899 pods. Omitting all rows at those positions in training and scoring left the primary flowering increment at +0.15987. The offspring data also have repeated positions and conflicting maternal references. The [source audit](pea/README.md) describes the checks. These findings establish neither a loss of heritability nor a failure of adaptation. [Matched comparisons and slopes](matched.csv)

## Europe to California • Why did combining four losing comparisons give a gain?

We used 245 *Arabidopsis* lines observed in Madrid and Tübingen in 2015–16 and at Stanford in 2021–22. In each of four European conditions we calculated adult output per plant reaching fruit set, the fraction reaching fruit set and their product, with the smoothing in the [transfer plan](TRANSFER.md). Estimated seeds in the plan are represented by estimated fruits. The source seed estimate is approximately 28.3 times the fruit estimate. A common multiplier cancels from every normalized forecast. Reaching fruit set exactly marked positive output here, so this comparison alone cannot isolate an early stage.

We weighted each forecast by California starting records and normalized within treatment. Averaging the four probability distributions equally before scoring gave a product advantage of **+0.00270 nats over adult output**, positive in seven of 14 treatments. The product lost on average for every individual source and for each European site taken separately. The apparent reversal follows exactly from how the forecasts were averaged.

For model $M$, let $p_{Mi}$ be the predicted probability for line $i$ from one source, with bars denoting means across sources. Its gain from pooling probabilities before taking logs is the nonnegative Jensen gap

$$
J_M=\sum_i y_i\left[\log(\overline{p_{Mi}})-\overline{\log p_{Mi}}\right].
$$

The mean single-source difference was −0.048226. Pooling benefited the product by +0.068717 and the adult rule by +0.017792. Together these give **−0.048226 + 0.068717 − 0.017792 = +0.002699**. The combined result reflects the extra benefit of averaging the product forecasts. It supplies little evidence that one source's stage information transfers reliably. [Decomposition by treatment](pooling.csv)

Omitting the treatment with the largest gain (−50% CA) gave −0.00224. Weighting by output instead of equally gave −0.00949. Mixing each rule equally with starting shares gave +0.00691 for the product over the corresponding adult mixture. Optimizing a mixture of adult and product using California outcomes gave a product weight of 0.567. This is a description of the test sample and has no separate validation. In a sensitivity check using flowering as the earlier stage, flowering alone gained +0.01728 over starts. Its product with conditional output gained only +0.00089 and worsened the Brier score. This check excluded 84 pots with contradictory stage indicators.

California's 14 treatments shared one garden. The roster was selected partly using earlier data. The California paper is a preprint. [European and California sources, rights and extraction](transfer/README.md) · [Model comparisons](transfer/transfer_scores.csv) · [Treatments](transfer/by_treatment.csv) · [Mixture profiles](transfer/profile.csv)

## Implications for the hypothesis

The prediction worth testing next is narrower. For a new field site with known lineages and regions, does seed size predict **which lines contribute within a region** after allowing for their history elsewhere? Compare the fixed regional forecast with simple historical frequencies and a model using geography. Separately score who contributes within regions and how much each region contributes overall. A loss against history at new sites would count against a transferable seed-size advantage. Testing inheritance would also require evidence on the links between generations and the process by which offspring were sampled.

Two recent studies illustrate the difficulty of extrapolation. [Csilléry et al., published online 16 October 2026](https://doi.org/10.1111/nph.71627), associated lighter seeds with more frequent germination in beech and found confounding with geographic origin in fir. [Fijarczyk et al., 14 November 2026](https://doi.org/10.1111/eva.70336), found that the accuracy of black spruce genomic offset predictions varied across common gardens. These studies concern other traits and populations. They motivate testing transfer and do not validate this model.

## Computation and record of decisions

For each fitted forecast, multiply the starting weight by $\exp(x_i^\top b)$ and normalize over the test roster. Standardize predictors separately within each available roster, including the known test predictors. Minimize the mean site cross-entropy plus $0.1\lVert b\rVert^2/2$ using Newton steps. For observed shares $y$ and predictions $p$, log loss is $-\sum_i y_i\log p_i$ and Brier loss is $1+\sum_i p_i^2-2\sum_i y_i p_i$. All gains subtract model loss from reference loss. The displayed precision allows numerical checks. It does not represent sampling precision.

The [primary specification](https://github.com/maldonado-research/TMD/blob/9559cc7bf5ded8eb8e3f38042fe81bd4ffaa8344/research/stage_forecast/DESIGN.md) preceded the two main model comparisons. We knew the published studies and the earlier Swedish rank results. The [transfer specification](https://github.com/maldonado-research/TMD/blob/739a46d89f1a0decb2d074002720b4c1c697e4dd/research/stage_forecast/TRANSFER.md) followed the primary comparisons and preceded the transfer scores. The [history specification](https://github.com/maldonado-research/TMD/blob/1f54cb9fc3003115c0301f2cb73ff71169957ff4/research/stage_forecast/HISTORY.md) followed evaluation of simple historical pooling. The regional decomposition, new regional constraint, germination comparison, offspring tests, linkage audits, alternative weightings and source sensitivities are exploratory. These are retrospective analyses with targeted literature review. The mathematical identities are applications of established results. We make no claim of priority.

Run from the repository root or extracted archive with a POSIX shell, Python 3 and NumPy. Tested with Python 3.12.14 and NumPy 2.3.5.

```sh
sh research/stage_forecast/replay.sh
```

The replay checks input hashes, recomputes the tables, scores the saved probabilities again and tests that changing held-out outcomes leaves predictions unchanged. The five analysis scripts accept `--write` to regenerate their respective tables. Run them in replay order. Rebuild the chart separately with `python3 -B research/stage_forecast/draw.py` and Matplotlib (tested with 3.10.8). The linked source notes explain optional extraction from original downloads. Software is under MIT and original documentation under CC BY 4.0. Third-party materials retain their terms. AI assisted with source review, analysis, code, verification and drafting. Internal computational checks do not constitute independent peer review.
