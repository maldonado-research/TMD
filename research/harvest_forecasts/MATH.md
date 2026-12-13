# What the forecasts can identify

[Report](README.md) · [Original plan](DESIGN.md) · [Source checks](AUDIT.md)

The comparisons use ordinary normalization, proper scoring rules and concave optimization. The calculations here apply those tools to the specific questions in this study. No claim of mathematical priority is intended.

## Shares and scoring

For nonnegative rates $r$ with positive total let $U(r)=r/\sum_i r_i$. Let $u$ be uniform on $k$ sources. Each comparison has the same ordered source roster in both harvests. From the settings outside the test, pool successes and trials before taking rates. For birch we have percentages only and average the three block means of each lot. Let $R$ and $V$ be normalized reference rates from the same and other harvest respectively. If all reference outcomes are zero use $u$. If a target has no output, its composition is undefined.

At reference weight $w$, predictions are $S=(1-w)u+wR$ and $D=(1-w)u+wV$. The fixed primary weight is $1/2$. Write $m$ and $b$ for the positive mass vectors of the target and reference harvest respectively. The proportional correction is $Q=U(Dm/b)$ with componentwise operations. It assumes unit elasticity of the unnormalized forecast weight to a change in mass. It does not follow from a law of heredity. In rockcress, replace the comparison between harvests with a comparison between mothers or with the greenhouse control.

In the primary analysis $y=U(r_{\mathrm{test}})$. For the alternative observed exposure target, multiply each predicted share by the corresponding number of starts before normalizing and set $y$ to the share of successes. Given a forecast $p$ and benchmark $q$, report

$$
G(p,q)=\sum_i y_i\log(p_i/q_i),\qquad
B(p,q)=\sum_i (y_i-q_i)^2-\sum_i(y_i-p_i)^2.
$$

The first quantity is the reduction in cross-entropy and the second is the reduction in expected multiclass Brier loss. Natural logarithms give nats. Predictions are strictly positive on the target roster in all planned comparisons. Average the resulting gains across the held-out settings, without weighting the settings by output.

### Two identities that prevent overinterpretation

First, for fixed vectors $S,D,m$ define $A(p)=G(U(pm),p)$. Then

$$
A(S)-A(D)=\log\frac{D\cdot m}{S\cdot m}.
$$

Indeed, each adjustment contributes $y\cdot\log m-\log(p\cdot m)$. The term containing $y$ cancels. For example, applying the current mass to the two oak forecasts gives −0.02626 for the same harvest and +0.02181 for the other. **The difference of these two gains alone cannot show that seed mass tracks the test outcome.** It is determined by the forecasts and the mass vector. This holds conditional on those inputs, which may themselves depend on data selection.

Second, consider the same held-out setting in two harvests, with target compositions $y_1,y_2$ and forecasts $H_1,H_2$ from each harvest's reference settings, using equal exposure. Swapping target and reference years gives

$$
\frac{G_2(H_2,H_1)+G_1(H_1,H_2)}{2}
=\frac{1}{2}(y_2-y_1)\cdot\log(H_2/H_1).
$$

This measures alignment of changes across years. A component of the target mix that did not change cancels. The symmetric average is +0.11045 nats for oak and +0.01021 for monkeyflower. Both directions use the same observations. They cannot be counted as new replications. [Identity checks](check.py)

## A bound for every blend of older rates and equal shares

Consider $p(a)=(1-a)u+aV$ for $0\le a\le1$. Put $z_i=kV_i-1$. The log gain over equal shares and its derivatives are

$$
F(a)=\sum_i y_i\log(1+a z_i),\qquad
F'(a)=\sum_i\frac{y_i z_i}{1+a z_i},\qquad
F''(a)=-\sum_i\frac{y_i z_i^2}{(1+a z_i)^2}\le0.
$$

If the initial slope is nonpositive, equal shares are optimal on this path. If the final slope is nonnegative, use the full older forecast. Otherwise locate the zero of the slope by bisection. Use the left limit for an endpoint that would assign zero probability to an observed source. The same derivation holds for the mean over settings with a shared weight.

To verify a numerical maximum, take a candidate $p$ and an alternative $q$. The tangent bound for the logarithm gives

$$
G(q,p)\le \sum_i y_i(q_i/p_i-1).
$$

For any mixture of the specified vertices the right side is a weighted average of its values at those vertices. Thus their maximum bounds the remaining improvement, including the effect of numerical error at the fitted weight. For the line between $u$ and $V$, this upper gap is below $10^{-10}$ nats in the checked tables. Every primary forward margin of the fixed same-harvest forecast over that bound is positive. The calculation uses floating point.

We also maximized the average on the line from $u$ to $R$ and checked the direction toward $V$ using the same tangent inequality. For the full forward panels the optimal same-harvest weights were 0.95742 in oak and 0.81232 in monkeyflower. Mean derivatives toward $V$ were −0.000162 and −0.000411. The derivative toward every other vertex was at most numerical tolerance. No shared convex combination of these **three** forecasts improves those two fitted means appreciably. A positive derivative after some source omissions shows that this stronger result depends on the roster. The calculation gives an upper bound, not a fitted three-way weight when a derivative is positive. The per-setting comparison of the fixed forecast with the best older blend is distinct from this joint check.

## Changing the mass adjustment

Let $x=\log(m/b)$ and $p(t)=U(D\exp(tx))$. The gain is $t\, y\cdot x-\log\sum_i D_i e^{t x_i}$. Its slope is $(y-p(t))\cdot x$ and its curvature is $-\operatorname{Var}_{p(t)}x$. A negative initial average slope rules out an improvement at any positive power. The curves table reports the maximum on $[0,1]$ and both endpoint slopes. The same formula covers multiplication by current mass alone with $x=\log m$. These optimizations use the test answers and do not measure performance on future cases.

## Selective mass measurement in monkeyflower

For each population-year, let the observed family mean be $M$. Suppose the unmeasured group has mean $M(1+\epsilon)$ with independent choices $|\epsilon|\le\delta$ in each cell. If the group is a fraction $f$ of all families, the completed mean is $M(1+f\epsilon)$. In the failures-only analysis, assume all other unweighed families have mean $M$ and vary only the families with no emergence. Equal family weighting is preserved.

Write $a_i$ and $b_i^*$ for the affected fractions in the later and earlier years. The completed log ratio $x_i$ lies between

$$
\log\frac{m_i(1-a_i\delta)}{b_i(1+b_i^*\delta)}
\quad\text{and}\quad
\log\frac{m_i(1+a_i\delta)}{b_i(1-b_i^*\delta)}.
$$

Use the same completed ratios for both tray groups. Holding their forecasts $D_j$ and targets $y_j$ fixed, the average gain is

$$
L(x)=\bar y\cdot x-\frac{1}{2}\sum_{j=1}^2\log(D_j\cdot e^x).
$$

This is concave in six log ratios. The minimum occurs at a corner of the box, so test all 64. For the maximum use projected gradient ascent. For any feasible point, the largest possible gain above it is bounded by the gradient dotted with the displacement to the corner maximizing that linear form. The calculation stops when this upper gap falls below $10^{-11}$. Nested boxes permit bisection. The last strictly negative upper bound and the first attained nonnegative result bracket the threshold. Values in the six population columns of [selection.csv](selection.csv) give ratios attaining the reported near-maximum. There is no assumed probability distribution on the missing measurements.

## First recorded family in a rockcress block

The partition is offspring site × archived block × maternal garden × maternal snow treatment. Pool offspring treatments. Compute each forecast on the two other sites as above. Within each block multiply its shares by the numbers of starts per family and normalize again. Restrict log ratios to families with starts. For a group with a germination, take the earliest known ordinal day among successes and include each tied seed and every undated success. If all successes lack dates, include all of them. No failure is a candidate.

For the log ratio $c_i=\log(p_i/q_i)$, the score for any possible first label is its $c_i$. Its sharp lower and upper bounds are the smallest and largest candidate values, allowing order to vary freely within each group. Under a uniform convention average over candidate seeds, including repeated labels if present. The eventual score averages over every germinant. Average groups equally within each of the 18 maternal-setting and offspring-site combinations and average those combinations equally. The bounds describe ambiguity given recorded successes. They do not cover unobserved seedlings.

To verify that both signs can reverse under one ordering, select the candidate minimizing the **sum** of the two log ratios in each group. The joint columns report the scores for those choices. For a separate sensitivity check, start from the uniform convention and replace it with the minimum for some groups. The largest possible fall after changing $j$ groups is the sum of the $j$ largest weighted differences between uniform and minimum. It takes 121 such changes to erase the same-mother gain and 59 to erase the correction gain, separately. These counts quantify reliance on the tie convention.

## File guide

* [panels.py](panels.py) builds source rosters. [forecast.py](forecast.py) produces [folds](folds.csv), [averages](summary.csv), [saved probabilities](predictions.csv), [undefined targets](undefined.csv) and [curves](curves.csv). The share column gives $w$. The observed mode changes the target and forecasts together. The batch column identifies the alternate harvest year or rockcress maternal setting. Monkeyflower settings 0 and 1 mean even and odd trays, or trays 1–28 and 29–56 under the halves check. The labels same, different, ratio and mass refer to $S,D,Q,U(m)$. Same_mass and different_mass multiply by current mass, while old_mass multiplies the different-harvest forecast by its own mass vector.
* [limits.py](limits.py) generates [per-setting limits](setting_limits.csv), [common mixtures](mixtures.csv) and [missing-mass sensitivity](selection.csv). A change in the mass source alone leaves the unadjusted forecasts unchanged, so some mixture rows repeat.
* [first.py](first.py) produces [blocks](blocks.csv), [empty groups](empty.csv), [cell averages](cells.csv) and [first appearance bounds](first_summary.csv). The batch is the target mother's garden and snow treatment. The alternative is the same family's mother under the opposite treatment in that garden.
* [check.py](check.py) verifies archived counts, replaces the target rates after assembly to check prediction independence, checks the swapped-harvest identity and checks reported inequalities. This test cannot detect selection in an input measurement, which requires the separate source audit.
