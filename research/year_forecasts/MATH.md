# What changes when forecasts use more records?

[Report](README.md) · [Original plan](DESIGN.md) · [Additional comparisons](CONTROLS.md) · [Precision prediction](PRECISION.md) · [Tray holdout](HOLDOUT.md)

All expectations below are averages over **finite sets of recorded measurements** under the stated sampling rules. They describe the archive. They require neither independent biological observations nor a parametric distribution of outcomes. Generalization beyond those sets requires assumptions the calculations do not establish. These are applications of variance identities and proper scoring rules. We make no claim of mathematical priority.

## 1. What a local record is worth

Choose a target district uniformly from the eligible districts in a year and method. Draw one of its recorded percentages uniformly as the target. A local predictor uses another record from that district, uniformly without replacement. An outside predictor uses one record from a different district chosen uniformly, with records drawn independently across districts. For multiple outside predictors choose **different** outside districts without replacement. Put

$$
E=\mathbb E(Y-X_{\rm local})^2,\qquad
D=\mathbb E(Y-X_{\rm outside})^2,\qquad
\Delta=D-E.
$$

The distinction between one and two records matters even if the chance of selecting any district is exactly the same. For weights that sum to one,

$$
\left(Y-\sum_j w_j X_j\right)^2
=\sum_j w_j(Y-X_j)^2-\sum_{j<l}w_j w_l(X_j-X_l)^2.
$$

Expansion gives the identity. Under the specified sampling every pair of records from different districts has mean squared distance $D$, including pairs involving a local predictor. A local predictor retains the district's uniform marginal distribution after averaging over the excluded target. With $k$ outside districts and equal weights, the loss is

$$
R_{\rm out}(k)=D-\binom{k}{2}D/k^2=\frac{k+1}{2k}D.
$$

Replacing one of those records by a local one leaves every inter-predictor distance unchanged **on average** and reduces loss by $\Delta/k$. With two outside records the loss is $3D/4$. These beat one local record exactly when $E>3D/4$. Under a fixed count of two records, replacing one outside record with a local one saves $\Delta/2$. Averaging two distinct local records, both different from the target, has loss $3E/4$ on the roster that has at least three records per district. Comparing this with two outside records must use that same restricted roster.

For $k>1$ distinct predictor districts with one local weight $u$ and $k-1$ equal outside weights, the loss becomes

$$
R(u)=\frac D2\left[1+u^2+\frac{(1-u)^2}{k-1}\right]-u\Delta.
$$

For $D>0$ the best weight in hindsight is $1/k+(1-1/k)\Delta/D$, clipped to $[0,1]$. This follows by differentiating a convex quadratic. For a single local predictor the weight is one. If all comparisons are zero, every prediction ties. [budget.csv](budget.csv) covers the shared feasible range $1\le k\le N-1$, for $N$ districts. The identity concerns equally weighted district averages. It is not generally valid for a hand-picked outside pair, unequal district weights or mean absolute error.

### Check using district moments

Let $z_i$ denote the mean of the $n_i$ records in district $i$ and $s_i^2$ their sample variance with denominator $n_i-1$. Overbars denote equal district averages. Write

$$
S=\overline{s_i^2},\qquad V=\mathrm{Var}_{N-1}(z_i)-\overline{s_i^2/n_i}.
$$

The subscript denotes the divisor for sample variance. Two distinct local draws have covariance $-s_i^2/n_i$ and marginal variance $(1-1/n_i)s_i^2$. Their expected squared difference is $2s_i^2$. Two different districts add the mean squared difference of their means, twice their sample variance, to their two marginal variances. Therefore $E=2S$, $D=2(V+S)$ and $\Delta=2V$. The corrected contrast $V$ can be negative. It is a finite-record difference, not a required nonnegative population variance component.

In the exploratory comparison using one pilot per district, take the overall pilot mean and move a fraction $\lambda$ toward the focal pilot. With $g=(N-1)/N$ the focal weight becomes $1/N+g\lambda$. Inserting this into $R$ above gives the gain over the overall mean

$$
g[2\lambda V-\lambda^2(V+S)].
$$

The fitted fraction uses the sums of $gV$ and $g(V+S)$ over earlier eligible panels under the same method, dividing the former by the latter and clipping to $[0,1]$. With no prior panel we use one half. The fitted fractions are in [controls.csv](controls.csv). The pooled mean includes the focal pilot but excludes the focal target. The separately reported mean of **other** pilots excludes the entire focal district.

## 2. A prediction for changing measurement precision

Within a harvest and substrate of Iberodes, each of five populations contributes a two-seed percentage on each of 20 trays. Draw distinct trays for all inputs and targets, regardless of their population. Select populations by the same uniform rules as above. Define $E,D$ from pairs of distinct trays, using the same population or different populations respectively. This common tray restriction maintains the same pairwise distribution for every cross-population pair. It allows arbitrary dependence in the observed table. The independent-district moment formula for $V$ above does not apply to aligned trays.

Group $r$ trays per measurement, including the target. The squared distance between two group means equals the average squared cross-group distance minus the two within-group mean squared deviations. The latter each average $(r-1)E/(2r)$ by the pairwise identity. Thus

$$
E_r=E/r,\qquad D_r=D-E+E/r,\qquad D_r-E_r=\Delta.
$$

The local single-input advantage over two outside inputs is $3D_r/4-E_r=(3\Delta-E/r)/4$. If $\Delta>0$, one local input wins when

$$
r>r_*=\frac{E}{3\Delta}.
$$

Equality gives a tie. For $\Delta\le0$ a strict local win is impossible. A threshold beyond the observed range cannot establish an actual reversal. The three groups require $3r$ distinct trays. Comparisons use $r=1,\ldots,6$ within substrate and up to 13 when both substrates are pooled. A change of $r$ changes target precision as well. Compare options **at a fixed r**. An all-zero year has zero losses, although its relative shares are undefined.

[precision.py](precision.py) computes the two base distances with exact rational arithmetic. It also checks all losses using the entire covariance matrix across tray columns. For population means $\mu_i$, sample covariance matrix $A$ across $T$ trays, and coefficients $c_j$ of population labels $i_j$ (possibly repeated), the second moment of the linear combination of disjoint group means is

$$
\left(\sum_j c_j\mu_{i_j}\right)^2+
\frac{1}{r}\sum_j c_j^2 A_{i_ji_j}
-\frac1T\sum_{j,l}c_jc_l A_{i_ji_l}.
$$

This uses variance $(1/r-1/T)A_{ii}$ for one group and covariance $-A_{ij}/T$ for different groups. The latter follows by removing the same-tray diagonal from the sum over all ordered pairs.

For the separate [holdout](holdout.csv), use the sign of $3D_r/4-E_r$ on ten reference trays to select the input on the ten evaluation trays. Ties choose the two outsiders. We swap sides. The decision requires a reference panel of its own. The losses for two local inputs and for one local plus one outside input were added after this test. They are $3E_r/4$ and $3D_r/4-\Delta/2$.

## 3. Learning how much to trust a fresh local result

For absolute rates use percentage points. Let $H_i$ be the equal-year mean of prior district rates under that method. Let $X$ be the mean of $k$ current pilots from the same district, drawn without replacement and excluding the target $Y$. Define

$$
C_i=(z_i-H_i)^2-s_i^2/n_i,\qquad
C=\overline{C_i}.
$$

The expected product $(X-H_i)(Y-H_i)$ is $C_i$ by the negative covariance of distinct draws. The second moment of $X-H_i$ is $C_i+s_i^2/k$. Moving a fraction $w$ from history toward $X$ therefore reduces squared error by

$$
2wC-w^2(C+S/k).
$$

For one pilot the error of $H$ itself is $C+S$. Fit $w$ by dividing the sum of $C$ by the sum of $C+S$ over earlier eligible panels for this method and clipping to $[0,1]$. For no earlier panel use 0.5. A flat objective uses the smallest weight. [pairs.py](pairs.py) checks this result against all distinct ordered pairs. For two pilots, the same-district comparison in [triples.csv](triples.csv) restricts both options to groups with at least three records. At fixed weight the gain from a second pilot is $w^2 S/2$ on that same roster. These subset results retain every eligible parent panel, including the seven qualifying KROJ districts in 2019.

The residual control compares $H_i+(X_i-H_i)/2$ with $H_i+(X_j-H_j)/2$ from a different district $j$. The squared pilot terms cancel in expectation. Replacing the outside pilot with a local one improves the mean by $\mathrm{Var}_{N-1}(z_i-H_i)-\overline{s_i^2/n_i}$. An error in $H_i$ can itself contribute to that contrast.

For the mass comparison let $Q_{ij}$ be $H_i$ multiplied by record $j$'s mass divided by past average mass and capped at 100. The gain using the target's mass instead of a distinct pilot's mass is twice the sample covariance of $Q$ and observed percentage within that district. The marginal squared predictions cancel. The difference of the average diagonal and off-diagonal cross products is exactly the covariance with divisor $n_i-1$. The sign measures the effect of matching the mass record to the same outcome. It does not explain why mass covaries with outcome.

## 4. Relative shares

For relative predictions let $U(x)=x/\sum_i x_i$, $u_i=1/N$ and $y=U(z)$. These are shares under equal exposure. A zero-total reference uses uniform, and a zero-total target has undefined shares. No eligible relative target was empty. The fixed prediction $p=(u+U(H))/2$ uses a historical mean across available years in each district. The analogous latest forecast uses only its most recent earlier year. Let $M_i$ be current mean mass and $B_i$ the equal-year average of earlier mean masses. The adjusted forecast is $U(p M/B)$ with componentwise operations. Comparisons report two gains for alternative $a$ over base $b$,

$$
G=\sum_i y_i\log(a_i/b_i),\qquad
G_{\rm sq}=\sum_i[(y_i-b_i)^2-(y_i-a_i)^2].
$$

The second is the reduction in expected Brier loss, not a change in absolute percentages. Log gains are in nats. With $v_i=N U(H)_i-1$, the derivative of the gain over equal shares for historical weight $w$ is $\sum_i y_i v_i/(1+w v_i)$. It is nonincreasing. We bisect its average over strictly earlier eligible panels or select the maximizing endpoint. See [plan](DESIGN.md) for boundaries and defaults.

For the exploratory mass power $t$ let $x_i=\log(M_i/B_i)$. The gain over $p$ equals $t\,y\cdot x-\log\sum_i p_i\exp(t x_i)$. Its curvature is minus the variance of $x$ under the adjusted forecast. A nonpositive initial slope rules out any positive-power improvement on this path. The table maximizes on $[0,1]$ **after** seeing the observations. [Version 0.19.0](https://github.com/maldonado-research/TMD/blob/1c41936e925bc8ec71dfdbfbfa7039d1501004a0/research/harvest_forecasts/MATH.md) derives related checks.

## File guide

| Files | Units and meaning |
|---|---|
| [Coverage](coverage.csv), [shares](shares.csv), [predictions](predictions.csv) | Expanded by series and year. H and L are prior mean and latest fractions. B and M are masses in the source units. Blank mass fields mean unavailable. Scores compare with equal shares unless the column names another base. |
| [Source omissions](omissions.csv), [calendar and mass checks](sensitivity.csv) | Fixed forecasts are renormalized after omission. For calendar checks we pick two earlier years with maximum roster overlap, breaking ties by latest second and then latest first year. The roster rows retain all their available history. Shared-year rows restrict history to that pair. This follow-up allows fewer than ten districts. |
| [Within-harvest transfer](transfer.csv) | The held label identifies the target group. Other settings provide both references and all mass inputs. Parity zero means even. |
| [Districts](districts.csv), [pairs](pairs.csv), [triples](triples.csv) | H and mean here are percentages. Squared losses and gains are in squared percentage points. In pairs, last, pilot, half, learned and mass predictions are gains over H. Counts of districts and records refer to the roster for that comparison. |
| [District controls](controls.csv), [record counts](budget.csv), [omissions](omit_district.csv) | S and V as defined above. Local and outside losses average over records within districts. Each omission recomputes the full contrast on the reduced panel. |
| [Alternative weighting](weighting.csv), [absolute loss](loss.csv), [individual district losses](loss_by_district.csv) | The weighted check changes target district weights in proportion to count while leaving outside draws uniform. Absolute errors use percentage points. Each district loss averages every feasible outside pair and its records. |
| [Tray thresholds](precision.csv), [tray losses](tray_scores.csv), [disjoint halves](holdout.csv) | Soil 1 is sand and 2 is mixed substrate. Blank crossover means no positive distance contrast. Blank first local win means none in range. Regret is the excess squared loss over the better of the two original options on evaluation trays. |

Labels ending in `_climate` use the source paper's temporal subset. Labels ending in `_unrepaired` omit all rows requiring spreadsheet repairs. All such rows are repeat analyses. Time averages give each comparison year equal weight and summaries stay separate across methods.
