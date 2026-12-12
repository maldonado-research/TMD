# A majority among allele copies in 37 surviving finches

Among 71 medium ground finches (*Geospiza fortis*) sampled on Daphne Major, the small-beak-associated **S** marker accounted for **70 of 142 copies (49.3%)** at the start of the 2004–05 selection episode. It accounted for **45 of 74 (60.8%)** in the birds recorded alive. [Lamichhaney et al. (2016)](https://doi.org/10.1126/science.aad8786) already reported this shift. Here we separate the change in composition from the chance of recorded survival and recalculate the association using whole birds.

| Marker genotype | Share of 71 starting birds | Share of 37 recorded survivors | Fraction recorded alive within genotype |
| --- | ---: | ---: | ---: |
| LL | 20/71 (28.2%) | 6/37 (16.2%) | 6/20 (30.0%) |
| LS | 32/71 (45.1%) | 17/37 (45.9%) | 17/32 (53.1%) |
| SS | 19/71 (26.8%) | 14/37 (37.8%) | 14/19 (73.7%) |

An SS bird had the highest recorded survival fraction. Yet more survivors were LS because the sample began with 32 LS birds and only 19 SS birds. No genotype reached a majority. The **allele** majority changed because each LS survivor contributes one S and one L, while each SS survivor contributes two S copies.

The S-to-L odds began at 70/72. The share of copies carried by a surviving bird was 45/70 for S and 29/72 for L. Relative retention above 72/70 (1.029) sufficed for S to cross half. Its observed value was 324/203 (1.596). Multiplying the starting odds by this ratio gives 45/29, the survivor odds. This identity uses observed outcomes and supplies no independent forecast.

## An exact test with birds as the units

Following the [retrospective design](../DESIGN.md), assign 37 survival labels uniformly over all subsets of 71 birds. For a possible survivor allocation of x LL, y LS and z SS, with x + y + z = 37, count the allocations as C(20,x) C(32,y) C(19,z), where C denotes a binomial coefficient. The statistic T = y + 2z counts S copies. Each bird carries its two copies together.

The null mean is 37 × 70/71 = 36.4789. The observed T is 45. Including both tails at least as far from that mean gives T ≤ 27 or T ≥ 45, with **p = 0.00669316** (1,400,855,651,466,772,844 of 209,296,471,752,557,936,110 allocations). The paper reports a two-sided Fisher test of allele frequencies with p = 0.005. Our statistic and allocation rule differ. The calculation is exact under exchangeability of recorded outcomes in this sample. The published table cannot adjust for sex, kinship, size or unequal detection. The locus and episode were already known to show an association.

## Which outcomes can the table support?

The [2016 article, Fig. 2F](https://oar.princeton.edu/rt4ds/file/2091/470.full.pdf) provides the six cells in [finches.csv](finches.csv). We transcribed the printed counts and checked both column headings and all cells against the [Cornell Lab seminar transcript, 12 March 2018](https://academy.allaboutbirds.org/live-event/evolution-of-darwins-finches-integrating-behavior-ecology-and-genetics/) in the slide on survival according to *HMGA2* genotype. The slide sums to 71 even though the speaker says 70. This check uses the same observations. Figure 2E's larger sample of 133 birds concerns morphology.

The [2016 supplement](https://www.science.org/doi/suppl/10.1126/science.aad8786/suppl_file/lamichhaney.sm.pdf), under “The target of selection on medium ground finches on Daphne Major Island,” confirms 71 measured before selection, 37 surviving and 34 dying. The broader drought began in 2003. The selective interval was January 2004 to March 2005. The diagnostic marker tracks variation in a region of about 525 kb containing *HMGA2* and three other genes. The data concern existing haplotypes. They cannot identify the causal mutation, mutation supply, future transmission or fixation.

The [original field methods](https://www.science.org/doi/suppl/10.1126/science.1128374/suppl_file/grant.som.pdf) describe repeated island surveys of banded birds. [Grant & Grant (2006)](https://doi.org/10.1126/science.1128374) report finding 21.7% of 152 disappeared *G. fortis* dead in the broader population. The 2016 table does not separate confirmed deaths, presumed deaths, emigration or missed detections. We retain the source label `dead` and interpret it as recorded non-survival.

There is a discrepancy across reports. [The 2006 paper, Table 2](https://agrilife.org/eeb2/files/2015/01/Science-2006-Grant-224-6.pdf) lists 2004 survival proportions of 0.34 and 0.54 for 47 males and 24 females. At the printed precision these imply 16 + 13 = 29 survivors. The 2016 report has the same sex totals but 37 survivors. The tables lack individual identifiers to establish an identical roster and reconcile the difference. All calculations here use the internally consistent 2016 genotype table alone.

### Exploratory sensitivity checks

* **Sampling.** Suppose inclusion depends only on recorded status. Let r be the inclusion probability for survivors divided by that for non-survivors. Weighting each non-survivor by r relative to a survivor gives starting S share (45 + 25r)/(74 + 68r). It equals half at r = 8/9 and falls below half for larger r. Survivor composition is unchanged by this weighting. The sampling fractions are unknown, so the sample reversal alone cannot establish a population reversal. Within-status selection by genotype could also change the survivor share.
* **Missed survivors.** If some birds classified dead were actually alive, reclassifying an LL bird reduces the survivor S-minus-L margin by two. Reclassifying LS leaves it unchanged and SS increases it by two. From a margin of 16, eight LL changes would produce a tie and nine would reverse the majority. These are minimum counts under this one-way scenario. The published records supply no error rate for the 71 birds.

## Reproduce

Run `python3 -B score_finches.py` here for the JSON summary. Run `python3 -B verify_finches.py` to check the transcription hash, stored summary, and every count in the exact null distribution using a separate bird-by-bird recurrence. Both scripts use only the Python standard library. The SHA-256 digest below applies to our six-cell transcription, which is the complete numerical input. No source PDF or original figure is bundled.

`4252f6c5dd1ac7a682c15cafe232834e3eff55ae9b817acc79d7ec38f6f895ba`
