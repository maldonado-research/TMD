# How much could missing harvests change the plant forecast?

These are exploratory checks on the [20 Arabidopsis line matches](../arabidopsis/README.md). The reference uses the mean fruit production of the other lines at the same site. The alternative uses a straight line fitted to their private substitution densities and fruit means. Gain is reference mean squared error minus alternative mean squared error. We refit both forecasts whenever the outcomes or roster change.

## Two sharp thresholds for Michigan

Eight flowering plants from six lines were missing at harvest. Using observed denominators gave a gain of −0.01427. With all 140 starting seeds in each denominator and zero fruits assigned to the eight plants, gain is −0.01422. Now allow unequal nonnegative integer counts.

| Constraint | Largest possible gain just below threshold | First attainable nonnegative gain | An allocation attaining it |
|---|---:|---:|---|
| Total fruits across the eight plants | −0.00001154 at 88 | +0.00013575 at 89 | 89 on the missing plant from line 112, zero elsewhere |
| Maximum fruits allowed on each plant | −0.00018132 at 54 | +0.00004060 at 55 | 55 on each missing plant from lines 34, 38 and 112, zero elsewhere |

The first row permits concentrating all the output on one plant. The second permits four plants to contribute 220 fruits in all, including two plants from line 38. Both bounds hold across every allowed allocation under their respective constraints. The figures are mathematical examples. The table cannot tell us what any missing plant produced or the likelihood of either example.

## Why the bounds cover every allocation

Let $z$ contain the six additional **line totals** in order 34, 38, 40, 58, 69, 112. Their missing plant counts are $m=(1,2,2,1,1,1)$. Write $t$ for the 20 observed fruit totals and $E$ for the matrix inserting the six entries into their correct rows. For fixed predictors, both vectors of held-out residuals are linear functions of $y=(t+Ez)/140$. For test line $i$ each training outcome $j$ receives regression prediction weight

$$
w_{ij}=\frac{1}{19}+
\frac{(x_i-\bar x_{-i})(x_j-\bar x_{-i})}{\sum_{k\ne i}(x_k-\bar x_{-i})^2}.
$$

The reference uses weight $1/19$. Each residual matrix has diagonal one and negative prediction weights elsewhere. Call them $R_0$ and $R_1$ for the reference and regression. Then

$$
G(z)=\frac{\lVert R_0 y\rVert^2-\lVert R_1 y\rVert^2}{20}
=c+p^T z+z^T Qz,
\qquad \nabla G=p+2Qz.
$$

The [calculation](bounds.py) uses rational arithmetic for both the weights and the following inequalities.

* **Total budget.** On the simplex with nonnegative coordinates summing to at most 89, the partial derivative for line 112 is positive and strictly larger than each other derivative. The code checks these affine inequalities at the origin and all six vertices with 89 fruits on one line. Moving mass to line 112 therefore improves the gain everywhere on the simplex. Allocating the whole budget there maximizes it for any smaller budget too.
* **Per-plant cap.** With $0\le z_i\le55m_i$, the smallest and largest values of each derivative follow by taking the appropriate endpoints according to the coefficient signs. Derivatives stay positive for lines 34, 38 and 112, and negative for 40, 58 and 69. The gain is maximized by filling the three positive lines to the cap and leaving all others at zero. The same signs hold for any smaller cap.

The maximizing corners are feasible as integer allocations. The script checks each crossing by separately refitting all 20 regressions and the 20 reference means. Extra decimal places in [results.json](results.json) allow numerical verification.

## Matching and influence

[linkage.py](linkage.py) uses the original observed denominators. Dropping one line and redoing all remaining forecasts changes the Michigan sign only when line 114 is removed. None of the 20 deletions changes the Virginia sign. Separately, swapping the field outcomes of just two line labels changes the sign for 24 of 190 possible pairs in Michigan and 12 of 190 in Virginia. [Full list and ranges](linkage.json)

These swaps test sensitivity to particular mismatches inside the 20-line set. They supply no probabilities of an actual label error and do not cover arbitrary errors or replacement of missing lines. The harvest bounds assume the original line assignments throughout.

Run `python3 -B bounds.py` and `python3 -B linkage.py` here. Both scripts read the adjacent Arabidopsis tables and print JSON.
