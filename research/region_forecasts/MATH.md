# Forecasts, regional scores and missing records

[Study and results](README.md) · [Tree design](DESIGN.md) · [Sibling design](SIBLINGS.md) · [Iberian design](IBERIA.md)

## Forecasting a composition

For starting weights $a_i>0$ and predictors $x_i$, set $p_i=a_i\exp(x_i^\top\beta)/\sum_j a_j\exp(x_j^\top\beta)$. Standardize columns across the source roster using population standard deviations. Set constant columns to zero. The model minimizes mean cross-entropy $-\sum_i y_i\log p_i$ plus $\lambda\lVert\beta\rVert^2/2$, with $\lambda=0.1$ unless stated otherwise. Each $y$ is the composition in one garden or trial with positive total. The gradient of each loss is the difference between predicted and observed feature means. Its Hessian is the feature covariance under the forecast. The penalty adds $\lambda I$ to the average Hessian. [Newton solver and tree predictors](model.py)

Starting weights are equal for trees and the Iberian comparison. For rockcress they are observed field record counts in the main comparison. Model fitting and evaluation average gardens within country, then countries equally, for trees. For Iberia use trials within facility, then facilities equally. For rockcress use equal offspring garden weights. A destination is never used to estimate its own prediction. Training references for history exclude the country of the training garden as well as the outer test country. For the forest panel the historical feature is the log of $(k+0.5)/(N+1)$ using reference counts and nominal sowings, including gardens with zero total. In rockcress the denominator uses actual field records and the reference unit is an offspring garden. The predictors refer to the same sources across destinations.

The main comparison evaluates source shares conditional on total recorded output. Forecasts can agree on composition even if total recruitment differs by orders of magnitude. Predicting a rate for each source and predicting shares are distinct tasks. Birch uses normalized mean rates and one Iberian sensitivity uses normalized rates from recorded pots. In coverage.csv the birch total is a sum of percentages, without a count interpretation.

For a new forecast $p$ and reference $q$, write $y_g,p_g,q_g$ for sums over sources from group $g$. With natural logarithms the log score gain is

$$
T=\sum_i y_i\log(p_i/q_i)=
\underbrace{\sum_g y_g\log(p_g/q_g)}_{B}
+\underbrace{\sum_g\sum_{i\in g}y_i\log\left(\frac{p_i/p_g}{q_i/q_g}\right)}_{W}.
$$

The group contribution $B$ scores the predicted regional shares. The conditional contribution $W$ scores predictions within each region, weighted by its observed share. Zero observed shares add zero. Keeping regional shares at the reference values gives $f_i=q_g p_i/p_g$ and a gain of exactly $W$ over $q$. A positive $B$ therefore means the restriction hurts the log score. The Brier columns compare $\sum_i(y_i-q_i)^2$ with the corresponding sum for $p$ or $f$, subtracting the latter. There is no assumption of the same additive decomposition for Brier gain.

In the tree tables, start gives equal shares, weight uses seed weight, fixed constrains the weight model to the starting regional shares, and center_fixed also centers weight within region before the fit. The geo model uses latitude and longitude or, for birch, population indicators. The raw forecast uses normalized smoothed historical rates for forest lots and a half-and-half mixture of the other garden and starts for birch. History fits a coefficient on the standardized log historical rate. Summary minima and maxima omit one country at a time from the evaluation average with fits unchanged. [Country refits](country_refits.csv) instead remove the omitted country before recomputing every prediction. Blank historical columns in [predictions](predictions.csv) mark unavailable birch models.

## A check for all smaller adjustments at once

Take the held-out history forecast $q$ and the history-plus-weight forecast $p$. Within each region let $d_i=\log(p_i/q_i)$ and define

$$
h_{i|g}(t)=\frac{(q_i/q_g)e^{t d_i}}{\sum_{j\in g}(q_j/q_g)e^{t d_j}},
\qquad 0\leq t\leq1.
$$

The within-region log score improvement $L(t)$ relative to $t=0$ is the sum of $y_i\log[h_{i|g}(t)/(q_i/q_g)]$. Differentiating the log normalizer gives

$$
L'(t)=\sum_g\sum_{i\in g}(y_i-y_g h_{i|g}(t))d_i,
\qquad L''(t)=-\sum_g y_g\operatorname{Var}_{h_g(t)}(d)\leq0.
$$

Averaging over destinations with fixed nonnegative weights preserves concavity. Since the average starts at zero, a negative initial mean slope implies a strictly negative mean gain for **every** $t>0$ on this path. The fir and beech emergence results satisfy this condition. This compares two previously fitted forecasts. Changing predictors, fitting procedure, pooling rule or target population can change the conclusion. We used test outcomes to examine these curves. Their maxima describe this sample and cannot serve as validated gains of a tuned method. [Curves](curves.csv) · [Code](sensitivity.py)

## How much unrecorded output could change a sign?

In each Iberian experiment let $n_i$ be the recorded count from source $i$, $n=\sum_i n_i$, and $c_i$ the log ratio multiplying $y_i$ for one of $T,B,W$ above. With forecasts held fixed the score is $\ell=\sum_i n_i c_i/n$. We allow additions only, separately for each endpoint. Training values, forecast parameters and experiment weights remain fixed.

**Continuous version specified in the plan.** Allow any source with a blank worksheet cell for the outcome to receive extra output, up to fraction $r$ of the completed experiment total across sources combined. For any added composition $z$ with fraction $u\in[0,r]$, the score is $(1-u)\ell+u\sum_i z_i c_i$. The upper envelope is

$$
\ell+r\max(0,\max_{i\ \mathrm{eligible}}c_i-\ell).
$$

For the lower envelope replace both maxima with minima. With no eligible source both limits are $\ell$. These bounds are sharp for each component in this relaxed model. Assign all additional output to an extreme source or add nothing. The experiments have separate limits, so their weighted bounds can be averaged. The tie cap is the first zero of the relevant linear envelope in $[0,1)$. This relaxation includes structurally empty worksheet slots and ignores pot capacities. It was deliberately retained for comparison after checking the methods. [Bounds](bounds.csv) · [Code](iberian.py)

**Integer version after reading the methods.** Remove blocks 7 and 8 of experiments 3, 4, 5, 6, 8 and 9. Allow from zero to 60 additions per remaining blank slot. This is still an upper allowance for potentially unreported output. The actual number of missing pots is unknown. For a nonnegative integer number $m$ of additions, maximize the score by taking the first $m$ entries of the decreasing list of coefficients $c_{(j)}$, each source repeated according to its capacity. Exchanging a chosen smaller coefficient for an unused larger one strictly improves the score. For cap $r<1$ the upper limit is

$$
\max_{0\le m\le \min(C,\lfloor nr/(1-r)\rfloor)}
\frac{n\ell+\sum_{j=1}^{m}c_{(j)}}{n+m},
$$

where $C$ is total capacity and the maximum is over integers. Negating coefficients gives the lower limit. Once the next coefficient falls below the running mean, no later prefix can improve it because subsequent coefficients are no larger. The feasible set changes only at fractions $m/(n+m)$. We sort these breakpoints across trials using rational arithmetic and search for the first sign crossing of the averaged bound. Scores use floating point. A separate check allocates by source directly from the block table. For a breakpoint $a/b$, the integer limits immediately below and at it are respectively $\lfloor(na-1)/(b-a)\rfloor$ and $\lfloor na/(b-a)\rfloor$ before applying capacities.

Each optimization addresses a single component. The output preserving the most favorable regional score need not maximize the overall score. [Crossings](integer_crossings.csv) gives counts in experiment order 1 through 9. [Example allocations](allocations.csv) lists nonzero additions by experiment and source, and [joint scores](joint_scores.csv) evaluates all three components for each such allocation. The attained within-region crossings for both endpoints also have negative regional gains. No allocation is an imputation or a proposed correction to the data. The two endpoints are evaluated separately because the archived records do not always obey an ordering between the counts. [Search](integer_check.py) · [Verification](check.py)
