# What does it mean to predict a leader?

[Report](README.md) · [Forecasts](FORECASTS.md) · [Source notes](SOURCES.md)

Each panel is a target site and harvest year. Within a panel the observed scores $y_i$ are fixed. Draw a set of source records under rule $s$ and predict the variety with the largest average. The probability $p_{si}$ is the fraction of draws selecting variety $i$, with ties divided equally. It describes a randomized rule on an archive. It does not express posterior confidence about the best variety. Average over all draws within a panel and give each panel equal weight.

## One curve covers exact wins, near wins and average losses

Write $d_i=\max_j y_j-y_i$. The chosen entry has gap $D_s$. Its cumulative distribution is

$$F_s(t)=\Pr(D_s\le t)=\sum_i p_{si}\,\mathbf{1}(d_i\le t).$$

Exact hit frequency is $H_s=F_s(0)$. For $R_s=E[D_s]$, integrate the survival function of a nonnegative random variable. For each draw its gap is the length of the interval from zero up to that gap. Thus

$$R_1-R_3=\int_0^\infty [F_3(t)-F_1(t)]\,dt.$$

These formulas hold after mixing panels equally, provided the endpoint and unit are common. The integral up to $u$ gives the difference in expected gaps capped at $u$. The [tolerance table](tolerance.csv) reports the right-continuous functions as fractions at every distinct observed gap. The area is cumulative through that threshold. The figure multiplies the vertical scale by 100. All gaps, choice masses and integrals are computed as fractions before export.

If $F_3(t)\ge F_1(t)$ at each distinct gap, the inequality also holds between gaps. For any nondecreasing penalty $L$ on the common support $0=t_0<t_1<\dots<t_K$, the difference in expected penalties is

$$E[L(D_1)]-E[L(D_3)]=
\sum_{k=1}^{K} \big[L(t_k)-L(t_{k-1})\big]\big[F_3(t_{k-1})-F_1(t_{k-1})\big].$$

This follows by summing the increments of $L$ up to the realized gap. Every term is nonnegative under the stated condition. Conversely, if the curves cross, penalties that charge one unit for exceeding a chosen tolerance can favor either strategy. This is ordinary first-order stochastic dominance for smaller losses. The statement concerns the **pooled empirical distribution** with fixed panel weights. It need not hold panel by panel, under a different mix of years or in a new population. It assumes a penalty based on gap alone.

In the planned Swiss yield comparison the differences are positive at 190 of 196 thresholds and zero at six. Omitting 2017 yields differences ranging from −0.963 to +0.889 percentage points. Both Iowa comparisons cross. The pooled Swiss result therefore gives a stronger description of this particular sample than a mean comparison does, with a clear limit on transfer.

## How fewer exact wins can coexist with a smaller gap

For the same mixture of panels and draws, let $M_s=E[D_s\mid D_s>0]$ when there are misses. Since hits contribute zero, $R_s=(1-H_s)M_s$. The symmetric product difference is

$$R_1-R_3=(H_3-H_1)\frac{M_1+M_3}{2}+
\left(1-\frac{H_1+H_3}{2}\right)(M_1-M_3).$$

The first term describes the change in hit frequency at the midpoint of the two miss sizes. The second describes the change in miss size at the midpoint miss rate. These are accounting terms. They cannot identify causes. Averages of conditional miss sizes across individual panels would use different weights.

| Iowa inputs | Hit frequency term | Miss size term | Total reduction in mean gap |
|---|---:|---:|---:|
| Same season | −0.190 | +1.816 | +1.626 |
| Previous season | +0.403 | −1.758 | −1.355 |

[Decomposition](misses.csv) uses floating-point summaries. A residual around $10^{-17}$ in the extra protein hit term is rounding. The decomposition and probability curves were added **after** scoring.

## What the inputs reveal before any target is scored

Let $X_s$ be the vector of predicted levels across varieties for one draw. Under both rules each donor site has the same expected weight, and repetitions within a donor have the same expected weight. Thus $E[X_1]=E[X_3]=m$, the vector obtained by averaging all donor observations. Let $\lVert v\rVert^2$ denote mean squared coordinate size. Expand around $m$ to obtain

$$E\lVert X_s-y\rVert^2 = \lVert m-y\rVert^2 + E\lVert X_s-m\rVert^2.$$

The cross term vanishes. The difference between the two expected errors is exactly the difference in dispersion around $m$ for **any** target. Applying the linear centering operator $Cv=v-\bar v\mathbf{1}$ to each vector gives the same result for centered errors. This variance identity requires equal means, which the code checks using fractions. It does not require independent observations. Averaging all draws first would give the same level forecast under both rules. Selecting the leader of that average is a separate, more data-intensive comparison.

For the winner rule define $T=\tfrac12\sum_i |p_{3i}-p_{1i}|$, the total variation distance. The positive and negative parts of the signed probability difference each have mass $T$. Putting all positive mass at the highest score and negative mass at the lowest gives the sharp range bound

$$|R_1-R_3|=\left|\sum_i(p_{3i}-p_{1i})y_i\right|
\le T(\max_i y_i-\min_i y_i).$$

Applying the same argument to indicators gives $|F_3(t)-F_1(t)|\le T$ for every margin. If $T=0$ no possible target can distinguish the two leader distributions. This predicted the 2020 Swiss yield tie. With $T>0$, changing the target order can change the sign of the comparison. In 2018 the three-site draw reduced raw and centered mean squared errors by 62.322 and 29.104 squared dt/ha, yet its mean leader gap was **1.207 dt/ha larger**.

## The separate within-site weight

For training panel $a$, let $X_{ar}$ be repetition $r$ across complete entries. Let $c_a$ be the mean of the three pairwise sample covariances and $v_a$ the mean of the three sample variances. Average $h_a=c_a/v_a$ over panels with $v_a>0$ and set $w=\operatorname{clip}_{[0,1]}((1+\bar h)/2)$. Predict $wX_{i1}+(1-w)X_{j1}$ with $j\ne i$ chosen uniformly. Average the squared discrepancies against repetitions 2 and 3 across all ordered pairs. Divide by the error using $w=0$ in the same panel, then average across panels.

For a single panel averaged symmetrically over repetition directions, differentiation gives the unclipped optimum $(1+h_a)/2$. In detail, write $A=X_{i r}$, $B=X_{j r}$ and $Y=X_{i q}$ for $q\ne r$. The derivative is zero when $w=E[(A-B)(Y-B)]/E[(A-B)^2]$. Averaging over ordered distinct entries gives $E[(A-B)^2]=2v_a$ and $E[(A-B)(Y-B)]=c_a+v_a$ after averaging directions. Panel offsets cancel because the mean of $A-B$ within a direction is zero. A fixed input direction, new panels and normalization by each panel's baseline can all change the optimum. The training rule is a candidate to test. It gives no guarantee of beating 75%.

These are applications of standard probability and least squares. The empirical comparisons and their checks are the contribution here. For broader background on diversity and prediction error see [Ortega, Cabañas and Masegosa (2022)](https://proceedings.mlr.press/v151/ortega22a.html).
