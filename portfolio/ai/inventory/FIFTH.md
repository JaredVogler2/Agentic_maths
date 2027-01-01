# A fifth observation must change the ordering decision

## Main result

Fit independent future demand by sampling uniformly from a short list of nonnegative observations, counting repetitions. A constant order policy (COP) buys the same real amount each period. A projected inventory level policy (PIL) places a real order to bring expected inventory at its arrival to a fixed target. Refit the demand law, the forecast inside the policy and the best parameter in **each** class whenever an observation is added. Use unit holding cost, a lost-unit penalty of $5/2$ and no backorders.

**Theorem 16.** Suppose the first four observations, in some order, are
$$
 a,\quad a+d,\quad a+d,\quad a+6d,\qquad a\ge0,\quad d>0 .
$$
Let $\Delta_L$ be the minimum long-run cost of PIL minus that of COP at a fixed positive delivery lead $L$. For the four observations,
$$
 \Delta_1<-0.028d,\qquad \Delta_2>0.027d .
$$
Add **any** fifth observation $y\ge0$, even a repeat or an arbitrarily large outlier. Under the new five-point empirical law,
$$
 \Delta_1<-0.0013d,\qquad \Delta_2<-0.0013d. \tag{T1}
$$
Thus at lead two the recommended policy class must switch. Picking the fifth observation cannot prevent the switch. The proof even constructs a target at each lead that beats every constant order. No optimality in the unrestricted control problem is asserted.

For example, take the four values $0,1,1,6$. They make the constant order 1 cheaper than every fixed projection target at lead two. If the fifth observation equals 2, the feasible target $31/16$ already makes projection cheaper than every constant order. Its cost is at most 3.120428 and the best constant costs at least 3.121761. The extra observation changes the *empirical weights and the fitted policy*, with the penalty held fixed.

This question arose in a [check of reported sales](SALES.md). The original three-point law is from [Yuan, Guan and Jiang, Section 6](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7442398). Their benchmark uses a different penalty. The universal statement about a fifth observation was developed **after** seeing the data. Its validity rests on deterministic inequalities for all possible fifth values, independent of how those data were collected.

## 1. A shape property of the projection policy

Let $D=(D_i)$ be a nonnegative demand vector with fixed probabilities on its labels. Each period draws a fresh independent label. Write $\mu$ for its mean. At placement the state $s$ consists of stock $x$ before demand and the next $L-1$ orders in the pipeline. Let $F_D(s)$ denote the expected carry immediately before the new order arrives. It is the expectation of a maximum of suffix sums, including zero, with the future demands subtracted. The order at target $U$ is $U-F_D(s)$. At $L=2$ the successor after observing label $i$ is
$$
 T_i(s,U,D)=\big((x-D_i)^++v,\ U-F_D(s)\big).
$$
At $L=1$ the only coordinate is $(x-D_i)^++U-F_D(x)$. For larger leads shift the intervening orders one step forward.

Write $C_L(D,U)$ for long-run expected average cost from empty. By the [finite-window argument](POSITION.md), if $H_L(D,U)$ is the limiting mean forecast, then for holding cost $h$ and penalty $p$
$$
 C_L(D,U)=p(\mu-U)+(h+p)H_L(D,U).
$$

**Lemma 16a.** With fixed label probabilities, $C_L(D,U)$ is jointly convex in the nonnegative atom values and target. It is positively homogeneous. Both properties hold after minimizing over the target. In particular, for two items with the same lead and costs whose demand pairs are independent and identically distributed over time with arbitrary dependence within each pair,
$$
 \min_U C_L(D+E,U)\le \min_U C_L(D,U)+\min_U C_L(E,U).
$$
Here $D,E$ use a common list of joint outcomes. Compare van Jaarsveld and Arts, [Lemma 9 and Theorem 5](https://arxiv.org/abs/2101.07519v4), for convexity with a fixed demand law. The two items must be completely interchangeable in the pooled system. There is no claim about the size of the benefit.

*Proof.* Fix a label string and let $A_n$ be the sum of forecasts at the next $n$ placements. Use the signed auxiliary recursion of [inequality (P1)](POSITION.md) and write $\sigma$ for the maximum suffix sum of a vector, including the empty suffix. For fixed $D,U$, (P1) bounds the increase in $A_n$ under a change of initial state by $\sigma$ of that change. This comparison is pathwise.

We show joint convexity of $A_n$ in $(s,U,D)$ on each fixed string by induction from $A_0=0$. The forecast $F_D(s)$ is jointly convex in $(s,D)$ by the suffix representation using fixed probabilities. Consider a convex combination of two triples. Let $b\ge0$ be the average of their forecasts minus the forecast at the combination. Compare the successor at the combination to the combination of the two successors for the same first label. In the stock update, convexity of the positive part can only decrease the former. The new order increases by exactly $b$, and the other updates are affine. Even when stock and the new order share a coordinate, the maximum suffix sum of this difference is at most $b$.

By (P1) applied at the mixed target and demand vector, the continuation sum on the actual successor is at most the continuation at the averaged successor plus $b$. Apply induction to the latter. The first forecast saves exactly $b$, proving the claim. All steps scale by a common positive factor. Averaging over the fixed label probabilities and taking limits gives the assertion for cost. Interpolation of targets proves convexity after optimization. Homogeneity and convexity imply subadditivity, giving the last display. $\square$

The same proof applies to any coupling of integrable nonnegative random variables as the common label, by integrating the maxima instead of taking finite sums. It does not assert convexity along a mixture of *probability weights*. The proof specifically interpolates the **values** of the labels. Classical risk-pooling analyses include [Corbett and Rajaram](https://doi.org/10.1287/msom.1060.0117) and [Berman, Krass and Tajbakhsh](https://doi.org/10.1111/j.1937-5956.2010.01134.x). These references were screened by abstract. The property used here concerns a particular forecast-based replenishment rule with positive lead time.

**Lemma 16b.** Translating all demands by $c\ge0$ and the constant order or projection target by $c$ preserves the corresponding long-run costs. Optimized costs are also unchanged.

*Proof.* Couple the two systems with the same labels. At placement $t$, the new and old systems have identical past carry. Every scheduled arrival for a period from $L$ onward is larger by $c$ by induction. Until then both systems have zero arrivals and no carry from empty. In the forecast window the extra demand either meets an extra $c$ in the arrival or occurs before the first arrival, where both systems remain empty. This proves pathwise equality of the terminal forecast carry under the coupling. Hence the next order is larger by $c$, advancing the induction. From period $L$ onward the one-period costs agree. The first $L$ periods add a total $Lpc$ and have no effect in the limit. For the constant policy the same path comparison applies directly.

No parameter below $c$ improves the shifted optimum. With a constant order below $c$ there is no carry and the order $c$ does better. A projected target below $c$ likewise leaves zero projected carry and buys the target in every period, by induction. Thus the minimizations can be restricted to the translated range. $\square$

## 2. Reduction to a single real coordinate

Scale the law $0,1/2,3$ with probabilities $1/4,1/2,1/4$ by $2d$, then add $a$. The [price bounds](PRICE_TURNS.md) and Lemma 16b give the two four-observation claims. For the five-observation comparison use
$$
 z=(y-a)/d,\qquad b(z)=\max(0,-z),\qquad
 D(z)=(0,1,1,6,z)+b(z)\mathbf1 ,
$$
with equal weight on the five labels. Multiplying $D(z)$ by $d$ and adding $a-db(z)=\min(a,y)$ recovers the new list. It suffices to prove (T1) for $D(z)$ in units of $d$ and all real $z$.

In both policy classes subtract the common affine term $p(8+z)/5$ from cost. Call the adjusted constant optimum $K(z)$ and the adjusted projected optimum $P_L(z)$. By Lemma 16a, $P_L$ is convex separately on the two sides of zero. Consequently two upper bounds at the ends of any interval on one side give an upper bound throughout by linear interpolation. We will compare them with a **single affine lower bound** on $K$ for that interval. The numerical inequalities use exact rational arithmetic.

## 3. Seven feasible projection targets at each lead

For each row take the indicated target at the **shifted** law $D(z)$. The two right columns are upper bounds on adjusted cost rounded upward to six places. A target for the original data is obtained by multiplying by $d$ and adding $\min(a,y)$.

| $z$ | Grid $M$ | $MU_1$ | $MU_2$ | Lead 1 | Lead 2 |
|--:|--:|--:|--:|--:|--:|
| $-2$ | 4 | 15 | 15 | 0.790587 | 0.996281 |
| 0 | 8 | 11 | 10 | $-0.876244$ | $-0.793366$ |
| 1 | 8 | 10 | 11 | $-1.640977$ | $-1.566795$ |
| $3/2$ | 8 | 12 | 13 | $-1.810032$ | $-1.742033$ |
| 2 | 16 | 30 | 31 | $-1.949260$ | $-1.879572$ |
| 4 | 4 | 13 | 13 | $-2.494850$ | $-2.344499$ |
| 9 | 4 | 20 | 18 | $-3.033393$ | $-2.796654$ |

Here is the upper certificate. Use the [mean-preserving auxiliary rounding bound (P7)](POSITION.md). Round the next order in ticks to the two adjacent integers with its exact mean. This only increases expected cumulative forecast because the exact continuation forecast sum is convex in the initial state. Apply the rounding bound by induction over the remaining horizon. An auxiliary order may be negative. The unrounded system is the policy under test.

For each of the 14 targets we supply a closed finite set of tick states containing zero, and integers $B_j$ on these states. Let $f_j$ be the forecast in ticks, and $p_{ji}$ the transition probabilities under the auxiliary lottery and the five labels. Use $Q=2^{40}$ and compute
$$
 R=\frac{1}{M}\max_j\left(f_j+\frac{\sum_i p_{ji}B_i-B_j}{Q}\right).
$$
Telescoping gives $H_L(D(z),U)\le R$. Hence an adjusted upper bound is $(1+p)R-pU+pb(z)$. Every transition and inequality can be checked from the [bias records](evidence/fifth.json) without regenerating them. The generator starts the bias at zero, updates 45 times by adding the forecast to the expected next bias, and rounds in units $1/Q$ of a tick. The number of steps and quality of the approximations affect tightness only. The bound uses the final exact residual.

## 4. Eight lower bounds valid for all constant orders

For constant order $r$ set $u=r-b(z)$. Let $S_t$ be the sum of $t$ independent draws from the **unshifted** list $(0,1,1,6,z)$. The [running maximum identity](https://doi.org/10.1090/S0002-9947-1956-0079851-X), truncated at $T=64$, lower bounds the adjusted constant cost by
$$
 -pu+\sum_{t=1}^{64}\mathbb E (u-S_t/t)^+ . \tag{T2}
$$
Indeed the carry is the maximum of the backward partial sums, starting with zero. Its limiting mean dominates the expected maximum to depth 64 irrespective of stability. The stock balance converts this into (T2) since cumulative unmet demand equals cumulative demand minus arrivals plus terminal carry. The first $L$ periods have no effect on the limiting average.

Classify each length-$t$ label string by the count $m$ of the fifth label and the sum $s$ of all other entries. The group has mass
$$
 w_{tms}=5^{-t}\binom{t}{m}[x^s] (1+2x+x^6)^{t-m}.
$$
Select amounts $0\le q_{tms}\le w_{tms}$ totaling $p=5/2$ **over all lengths**. Then each term $w_{tms}(u-(s+mz)/t)^+$ is at least $q_{tms}(u-(s+mz)/t)$. The $u$ terms in (T2) cancel. We obtain a line valid for every real $z$,
$$
 K(z)\ \ge\ -\sum_{tms}q_{tms}s/t\ -\ z\sum_{tms}q_{tms}m/t. \tag{T3}
$$

The following recipes specify all eight selections. Include the whole mass when $(s+m z_0)/t<r_0$ and nothing above $r_0$. Among ties take groups by increasing $m/t$ for “low” and decreasing $m/t$ for “high”. Stop when total mass is $5/2$, splitting the last group as needed. Groups tied on both keys have identical coefficients per unit. The final row uses only $m=0$ and compares $s/t$ to $r_0$.

| Range of $z$ | $z_0$ | $r_0$ | Ties | Minimum endpoint margin, rounded down |
|:---|--:|--:|:---|--:|
| $z\le -2$ | $-3$ | $-5/24$ | low | 0.176069 |
| $[-2,0]$ | $-1/2$ | $1/2$ | low | 0.016660 |
| $[0,1]$ | $1/2$ | $7/10$ | high | 0.002575 |
| $[1,3/2]$ | 1 | $22/25$ | low | 0.004922 |
| $[3/2,2]$ | 2 | 1 | high | 0.001334 |
| $[2,4]$ | 2 | 1 | low | 0.001334 |
| $[4,9]$ | 6 | $8/5$ | low | 0.096477 |
| $z\ge9$ | only $m=0$ | $9/4$ | low | 0.083282 |

Each last-column value is obtained by taking the lower line minus the larger of the **exact** two upper bounds at each finite endpoint and then rounding the smallest margin down. They all exceed $0.0013$. On each bounded interval compare (T3) to the interpolation of the upper bounds. Affineness proves (T1) throughout that interval. The same interpolation of the endpoint targets works, by joint convexity.

## 5. Unbounded observations

For $z=9+x$ with $x\ge0$, add $x(0,0,0,0,1)$ to $D(9)$. That additional demand vector costs $px/5$ at target zero. Subadditivity from Lemma 16a shows the adjusted upper bound cannot increase, and the last lower line is constant.

For $z=-2-x$ with $x\ge0$, add $x(1,1,1,1,0)$ to $D(-2)$. For the unit vector of these five outcomes use target $1+L/5$. To verify its cost, start with stock one and $L-1$ scheduled orders of one. In a system with $L+1$ units available or on order just after each placement, demand at most one implies no shortages. More explicitly, stock before demand is $L+1$ minus the preceding $L$ demands, with prehistory set to ones. The stock plus pipeline before each placement is $L+1$ minus the last demand. Each pending order is at most one. Before a new placement there are at least $L$ units on hand or in the pipeline. For every $1\le j\le L$, stock plus the first $j-1$ scheduled receipts is therefore at least $L-(L-j)=j$. This precludes a shortage on every forecast continuation. Forecasting $L$ demands subtracts $4L/5$ from this amount. The projected order therefore replaces the last demand, which verifies the invariant including the initial placement. Expected carry after the initial transient is $(L+1)/5$. By (P1) any finite initial displacement changes the forecast sum by a bounded amount, giving the same mean cost from empty.

Subadditivity and the change in the common affine term now give an adjusted upper increase of at most $(3/5+p/5)x=1.1x$. The first lower line increases by more than $1.175x$. Both ray comparisons follow from the finite endpoints. This completes the proof of Theorem 16. $\square$

## 6. Checks and limits

Run the following from the study directory, using Python 3.12 and only its standard library.

~~~sh
python -B scripts/fifth.py
python -B scripts/fifth_check.py
~~~

The [generator](scripts/fifth.py) builds the graphs and uses coefficients of powers of a polynomial for the lower bounds. The [second checker](scripts/fifth_check.py) reconstructs the 256,539 walk states by extending words, builds the forecasts from maxima of suffix sums and checks all 2,846 bias inequalities, 28 finite endpoint comparisons and two unbounded rays. The [sales tests](scripts/sales.py) also exercise translation and joint convexity on finite demand paths. The main replay includes both implementations.

The computation was exploratory. Sample paths were used to suggest targets before constructing the rational certificates. Several sets of interpolation knots and cut choices were tried. Only feasible targets and inequalities, tested over the entire domain, enter the proof. The number 0.0013 is a certified margin. It may be possible to increase it.

The result is sensitive to the statistical rule. The empirical distribution gives each observation equal weight, including a repeated fifth value. Appending an observation with a smaller weight, imposing time dependence or retaining the original forecast in the policy changes the question. A random fifth value averaged **into** a population law is also different. For example, if it is itself drawn from the original four-value empirical law, the average of the new empirical measures is the original law. The strict switch concerns fitting to each realized list.
