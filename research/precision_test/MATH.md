# When the target is in another field block

[Report](README.md) · [Plan](DESIGN.md) · [Frozen decisions](PREDICTIONS.md) · [Follow-up checks](FOLLOWUP.md)

The question is whether averaging more observations from one field block can compensate for weak agreement between two blocks. A block is one subdivision of a trial. An origin is a seed provenance in the beech trials or an entry in a crop trial. Here “match” means the same origin as the target. All expectations are finite averages under the specified draws. The identities follow from elementary variance and covariance calculations. We make no priority claim.

## Three distances

Pick target origin $i$ uniformly from $N\ge3$ origins. Pick two other distinct origins $j,k$ uniformly without replacement. Write $Y_i$ for a target measurement, $X_i$ for the matching input and $X_j,X_k$ for outside inputs. Every measurement is the mean of $r$ distinct records. Use disjoint records when drawing again in the same cell and independent draws across cells. A cell denotes one origin in one block. In a crop trial $r=1$ and inputs and targets always occupy different blocks.

$$
D = \mathbb E(Y_i-X_j)^2,\qquad E = \mathbb E(Y_i-X_i)^2,\qquad
P = \mathbb E(X_j-X_k)^2,\qquad C=D-E.
$$

Uniform averaging makes $(i,j)$ and $(j,k)$ equally distributed ordered pairs of different origins. Thus $\mathbb E(X_i-X_j)^2=P$. For a convex combination, expanding the square gives

$$
\begin{aligned}
R_{\rm pair}&=D-P/4,\\
R(w)&=\mathbb E[Y_i-wX_i-(1-w)X_j]^2=D-wC-w(1-w)P,\\
G&=R_{\rm pair}-E=C-P/4.
\end{aligned}
$$

Positive $G$ favors one match over two outsiders. Within one block $P=D$, recovering the three-quarter result in [0.20.0](https://doi.org/10.5281/zenodo.25215980). **Using $3D/4$ across blocks can give the wrong decision.** The two outside inputs share a block, so their distance can differ from the distance to the target. In a comparison of two matched inputs with two outside inputs, the two matches have loss $E-\overline{s_x^2}/(2r)$, obtained by subtracting one quarter of the same-origin distance between the two inputs.

For $P>0$, the minimizing weight is the projection of $(1+C/P)/2$ onto $[0,1]$. Before clipping, the excess risk over the unconstrained minimum is $P(w-(1+C/P)/2)^2$. At $P=0$ the input measurements coincide almost surely and $C=0$. The weight is immaterial. These formulas describe the evaluation records. A forecast uses the reference estimates only.

## Why a precision threshold can disappear

For each origin write $x_i,s_{xi}^2,n_{xi}$ for its recorded input mean, sample variance and count. Use $y_i,s_{yi}^2,n_{yi}$ for the target block. Define a singleton's sampling variance as zero when using that single observation. Variances and covariances over origins divide by $N-1$. Overbars give each origin equal weight. A simple random mean from a finite cell has variance $v_{xi}=s_{xi}^2(1/r-1/n_{xi})$.

Two distinct origin means have average squared difference $2\mathrm{Var}(x)$. Adding the two sampling variances yields

$$
P(r)=A_x+B_x/r,\qquad
A_x=2\left[\mathrm{Var}(x)-\overline{s_x^2/n_x}\right],\qquad
B_x=2\overline{s_x^2}.
$$

Within one block the covariance of two disjoint sample means from origin $i$ is $-s_{xi}^2/n_{xi}$. Consequently $E=B_x/r$ and $C=A_x$. A match wins if $3rA_x>B_x$. In the notation of the previous report this is $3r(D_1-E_1)>E_1$, where the subscript denotes one record.

Across two blocks $E=\overline{(x-y)^2}+\overline{v_x+v_y}$. When subtracting it from $D$, the sampling variance terms cancel. The cross-product changes from the average over matched indices to the average over distinct indices. Subtracting those products gives

$$
C_{xy}=\frac{2}{N-1}\sum_i(x_i-\bar x)(y_i-\bar y)=2\mathrm{Cov}(x,y).
$$

This contrast does not depend on $r$. A strict win for one match requires

$$
r(4C_{xy}-A_x)>B_x.
$$

If $4C_{xy}\le A_x$, there is no winning size. Even if $C_{xy}>0$, agreement may be too weak to offset the gain from averaging two outsiders. For a positive denominator, the first winning integer exceeds $B_x/(4C_{xy}-A_x)$ strictly. It must also fit in every input and target cell. This last bound covers only the cross-block comparison of one match with a pair from distinct origins. The main study uses the stricter common range $r=1,\ldots,6$ so that within-block comparisons with two matches remain feasible for 18 records. No claim is made about future observations added to the archive.

**Example.** In BU1908, from block 2 to 3, $C$ is about 733 cm² and $A_x$ is about 9,557 cm². A match beats a single outsider but $4C$ is only about 2,932 cm². The outside pair wins for every feasible size. BU1901 has a positive denominator and first favors the match at eight records. See [all thresholds](thresholds.csv).

## How much of the apparent advantage is confined to a block?

Using the same input block and changing only the target block cancels the pair term in the raw advantage difference. Thus $G_{xx}-G_{xy}=A_x-C_{xy}$. Reverse the two blocks and average. The result is

$$
\frac{(G_{xx}-G_{xy})+(G_{yy}-G_{yx})}{2}
=\mathrm{Var}(x-y)-\overline{s_x^2/n_x+s_y^2/n_y}.
$$

This is a sample variance identity obtained by expanding $\mathrm{Var}(x-y)$. It measures how unevenly the recorded origin means shift between blocks after a finite-sample correction. A constant shift gives zero variance before correction. The corrected statistic can be negative. It is unchanged across feasible $r$ **for the same roster and raw squared units**. Dividing each contrast by a different outside loss breaks that invariance. Plot effects, selective recording, composition and genuine response differences could all contribute. [Computed differences](gaps.csv)

## Computing decisions and expected losses

- **Beech** uses $A_x/P(r)$ from the early reference block in place of $C/P$. The rule selects a match when this exceeds 1/4. The matching weight in a two-input forecast is half of one plus the estimated ratio, clipped to the unit interval.
- **Crops** use the mean $C$ divided by the mean $P$ over all six ordered directions for each earlier year. The estimate for a setting is the equal-year average of these ratios. This works across changing rosters because no entry-specific outcome from earlier years enters a later forecast.
- **Conditional losses** in [score.py](score.py) retain each target origin. For the other origins let $m,t^2,\bar v$ denote the mean, sample variance of means and mean sampling variance of inputs. The single outside loss is $(m-y_i)^2+(N-2)t^2/(N-1)+\bar v+v_{yi}$. Subtract $(t^2+\bar v)/2$ to obtain the outside pair loss. For a mixture, use the squared distance to a matching input instead of the target in the single outside formula to compute the conditional input distance. This can differ from the conditional distance of two outsiders. [check.py](check.py) compares the formulas to direct enumeration on small, uneven groups.
- **Summary** uses the average of the raw losses across directions first for crops. Divide by single outside loss in each panel before averaging panels. For the binary decision, subtract the rule's mean loss from the smaller of the two fixed mean losses. Regret instead compares to the mean of the smaller losses chosen separately in each panel. Every denominator here is positive. Relative changes in the report divide by the stated comparator.
- **Common weights** in the exploratory analysis give each setting with tests one vote in the mean training weight. The best common weight in hindsight uses $\overline{C/D}/\overline{P/D}$ in place of $C/P$ above. Neither the best constant found after scoring nor the observed crossover can serve as independent confirmation.
