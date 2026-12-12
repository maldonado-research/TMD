# Can prior retention predict the composition of the moths still present?

In six annual cohorts, 242 of 342 melanic moths (70.8%) and 3,559 of 4,522 typical moths (78.7%) remained at their recorded positions. The melanic share went from 7.03% at release to 6.37% among those still present. Relative retention was 0.899, far below the 13.22 needed to tie in the pooled numbers. These are visible forms of the peppered moth, *Biston betularia*.

**Using the other five years helped in four of six years.** It reduced average binary Brier loss from 0.059519 to 0.059489, about 0.05%. Six seasons at one site give little information about how well the adjustment would travel elsewhere.

| Release year | Melanic at release | Forecast from five other years | Melanic among those present | Brier gain × 1,000,000 |
|---|---:|---:|---:|---:|
| 2002 | 12.52% | 11.44% | 11.40% | +124.1 |
| 2003 | 10.09% | 9.03% | 9.91% | −75.4 |
| 2004 | 6.59% | 6.07% | 5.46% | +90.8 |
| 2005 | 7.06% | 6.42% | 6.28% | +59.6 |
| 2006 | 4.21% | 3.76% | 4.26% | −25.1 |
| 2007 | 1.73% | 1.56% | 1.54% | +3.4 |

## Prediction and association ask different questions

With $m,t$ released melanics and typicals, the baseline is $q=m/(m+t)$. In the training years pool the number present divided by the number released, separately for each form, giving $r_m,r_t$. The alternative forecast is $p=mr_m/(mr_m+tr_t)$. Both use only the release counts of the target year. For a random remaining moth, let $Y=1$ for melanic and zero otherwise, and let $y$ be the observed melanic fraction. Averaging $(Y-q)^2-(Y-p)^2$ over that year's remaining individuals gives $(y-q)^2-(y-p)^2$. Positive values favor the adjustment.

| Evaluation | Brier gain, equal years | Brier gain, per remaining moth | Log gain, equal years (nats) | Log gain, per remaining moth (nats) |
|---|---:|---:|---:|---:|
| Hold out each year, 2002–07 | +0.00002957 | +0.00003041 | +0.00018955 | +0.00019618 |
| Train only on earlier years, 2003–07 | +0.00001179 | +0.00001301 | +0.00011127 | +0.00011889 |

The chronological rule improved three of its five forecasts. In the first row the training sets can include later years, and different forecasts share training data. These results measure conditional composition given that a moth is still present. They say little about survival probabilities of individual moths.

A separate calculation conditions on the two release counts and the total number absent $d$ per year. Under exchangeable absences, the number of absent melanics has mass $\binom{m}{k}\binom{t}{d-k}/\binom{m+t}{d}$. Convolving across years gives an expected total of 78.859 against 100 observed. Inclusive probabilities are 0.997861 below or at 100 and 0.003184 above or at 100. The two-sided tail by distance from the expectation includes totals ≤57 or ≥100, giving **0.004677**. It tests that exchangeability benchmark. It gives no probability that the forecast improves, and ignores any within-day or branch dependence absent from the published table.

## How robust is the direction?

Changing recorded melanic absences to presence would require **28 changes** to erase the pooled deficit, the ceiling of $342(3559/4522)-242$. In contrast, **five changes** concentrated in 2003 would erase the average held-out forecast gain after refitting. That year was already close to its release mix. Four changes in any allocation leave a gain of at least 0.00000456. The five-change example gives −0.00000210. Removing any one year and repeating the entire cross-validation leaves a positive gain.

The five-change calculation and year deletions are exploratory. Fix a total of $K$ changes and assign $k$ to a test year. Its training pool receives the other $K-k$ changes, so its score depends only on $k$ given $K$. The script minimizes the sum one year at a time, keeping the lowest cost at each partial total. The independent check enumerates all 461 feasible year allocations of zero through five changes and recomputes binary losses. The calculation assumes only melanic absences are recoded. It estimates neither detection errors nor how many absent moths escaped. Evidence about the cause of a disappearance would leave the literal presence counts unchanged.

## Source and replay

[Cook, Grant, Saccheri and Mallet (2012), Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC3391436/#RSBL20111136TB2) · [doi:10.1098/rsbl.2011.1136](https://doi.org/10.1098/rsbl.2011.1136) · [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). [table2.csv](table2.csv) transcribes the annual integers in columns 3–6. We omit fitted counts in parentheses, the separate local trapping frequency, and 2001 without releases. The release composition was part of the study design. The authors presumed moths missing four hours after sunrise had been eaten and saw birds eat about 26% of the missing moths. We call the source's “eaten” columns “absent”. The authors already reported evidence of differential predation using a different model.

Run `python3 -B score_moths.py` to reproduce [results.json](results.json) and `python3 -B verify_moths.py` to check the sensitivity calculation. Both use the Python standard library. The analysis follows the [retrospective design](../DESIGN.md).
