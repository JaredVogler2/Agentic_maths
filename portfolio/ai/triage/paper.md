# Which urgent engines can a good forecast miss?

## Abstract

A maintenance team inspects the lowest fifth of predicted remaining lives, rounding capacity up. How many urgent engines can be missed while reproducing a published accuracy report? For five predictors on NASA's four simulated C-MAPSS cohorts, 52 of 510 predictor–engine cases with at most 15 cycles left were missed. If each forecast list can be paired with targets separately, the sharp maximum is 488 if both RMSE and a mean exponential score may improve, 487 if both must match to three decimals, and 52 if they must match as exact real numbers. Releasing true-life histograms by forecast quartile cuts the three-decimal maximum to 192. If five forecasts on the same engine must share a life, the set of totals under the two score ceilings is exactly 11 through 401. Quartile histograms narrow it to 27 through 99. Even two linked models with identical inspection sets yield an NP-complete decision under RMSE ceilings. A rearrangement minimizes every common convex loss sum for any required omission count. We combine it with assignment bounds and an exact score identification test. The uniqueness under exact equality is specific to the fitted forecasts. On the same cohorts, two deliberately constructed assignments match the forecast and signed-error distributions, have zero bias and identical correlations above 0.91, yet one misses every urgent engine and the other misses none.

A second application uses 5,045 operating truck histories with simulated cutoffs. Two queues each reach six of 60 urgent cases in 253 slots. Even preserving the fitted confusion matrix and improving every checkpoint loss still permits reaching any number from zero to 37.

## A service question about remaining useful life

Suppose there are five units with true remaining lives $(15,16,17,30,40)$, one inspection slot and an urgency threshold of 15 cycles. Compare two sets of forecasts in that same unit order,

$$
(15,17,16,30,40) \quad\text{and}\quad (16,15,17,30,40).
$$

In each case the forecasts have exactly the true distribution. The signed errors, in sorted order, are $(-1,0,0,0,1)$. In the first case the inspection reaches the urgent unit. In the second it goes to another unit. The distinction survives reporting every separate forecast and error quantile.

A benchmark typically reports a measure of accuracy and sometimes an asymmetric score reflecting the greater cost of late warnings. Maintenance also involves a resource allocation decision. If inspection capacity is fixed, the unit assigned the low forecast matters. A forecast assigned to the wrong unit can displace the very unit that needs service.

For fixed labels and a specified performance report, we seek the largest possible miss count. With the forecast list available, one rearrangement gives simultaneous minima of convex losses on signed errors. If the forecasts may vary, a cut and a projection serve the same purpose for score ceilings. We then change the information released to the evaluator. Even the distinction between reporting three decimal places and asserting mathematical equality can change the service guarantee.

### Relation to previous work

Saxena, Goebel, Simon and Eklund described the C-MAPSS simulation and observed that equal aggregate error scores can mask different prediction patterns. They suggested measuring correlation as well. The constructions here preserve the full signed-error histogram and Pearson correlation. Gebraeel studies fleet ranking from sensor prognostics, with the aim of finding reliable units. Our service rule selects the smallest point forecasts.

General relationships between surrogate losses and ranking arise in work by Calauzènes, Usunier and Gallinari. The decision-focused literature, including Mandi and coauthors and Liu and Grigas, studies how predictive losses relate to downstream optimization. Fraiman and Fraiman examine classification with a constrained positive rate. We take fitted predictions or their summaries as given and seek sharp limits on a fixed cohort. The exchange inequalities are classical. Our focus is the service constraint, the exact matching of error distributions on the public cohorts and the impact of score precision. The proofs use assignment duality and the classical transcendence of the exponential base. The linked analysis also relates the audit to matching under several budgets and gives a reduction with forecast-derived costs.

## Finite cohort and audit rule

Sort the target remaining lives as $y_1\leq\cdots\leq y_n$. A unit is urgent if $y_i\leq h$. Let $r$ be the number urgent. A service rule selects the $k$ smallest forecasts, with $1\leq k<n$. We count urgent units outside the selection as misses. The possible miss counts $m$ satisfy

$$
m_0=\max(0,r-k)\leq m\leq m_1=\min(r,n-k).
$$

The lower endpoint is unavoidable even with perfect information. A score can only certify a bound above this floor. The analysis is for one opportunity per unit, identical slot consumption and a single simultaneous decision. Nothing in the calculation estimates the cost or effectiveness of intervention.

For a forecast $x_i$, its signed error is $e_i=x_i-y_i$. A loss report puts upper bounds on sums $\sum_i L_j(e_i)$. Two examples are squared error and the asymmetric exponential loss

$$
A_{a,b}(e)=
\begin{cases}
\exp(-e/a)-1,&e<0,\\
\exp(e/b)-1,&e\geq0 .
\end{cases}
$$

Here a positive error is late. We report root mean squared error (RMSE) and the *mean* exponential score. Dividing by $n$ preserves comparisons within each cohort. A modern C-MAPSS implementation, Adeel's equation 7, uses $(a,b)=(13,10)$. Equation 11 as printed in the original paper supplied with the NASA archive lists the opposite scale assignment $(10,13)$. We evaluate both orders with the same per-unit loss definition. The primary audit uses $A_{13,10}$.

### A fixed list of forecasts

Suppose the evaluator retains the sorted list $p_1\leq\cdots\leq p_n$ of forecast values while considering different assignments to units. Assume $p_k<p_{k+1}$ so the service boundary is unambiguous. For a proposed number of misses $m$, let $q=r-m$ and $j=k-q$. Form the following sequence of true labels in order of forecast rank,

$$
Y^{(m)}=
\big(
 y_1,\ldots,y_q,\ 
 y_{r+1},\ldots,y_{r+j},\
 y_{q+1},\ldots,y_r,\
 y_{r+j+1},\ldots,y_n
\big).
$$

Empty ranges contribute nothing. In the first $k$ positions place the $q$ shortest urgent lives and the $j$ shortest nonurgent lives, in sorted order. The remaining positions contain the excluded labels, also in sorted order.

**Theorem 1.** Among all assignments missing *at least* $m$ urgent units, pairing $p$ with $Y^{(m)}$ simultaneously minimizes $\sum_i L(p_i-Y_i)$ for every finite convex loss $L$ on the signed error. Consequently the largest number of misses compatible with any collection of upper score limits is the largest $m$ at which these minima satisfy every limit. A signed-bias requirement adds only a check of $\sum p_i-\sum y_i$.

**Proof.** For $a\leq b$ and $u\leq v$,

$$
L(a-u)+L(b-v)\leq L(a-v)+L(b-u).
$$

The two left arguments sum to the same value as the two right arguments and both lie between them. Convexity proves the inequality.

Consider any qualifying assignment. If it selects fewer than $q$ urgent units, exchange a selected nonurgent label with an excluded urgent one. The smaller label moves to the smaller forecast, so every convex loss sum weakly decreases. Repeat until exactly $q$ urgent units are selected. Within each urgency class exchange any larger selected label with a smaller excluded label. Finally sort labels within the selected and excluded blocks separately. Every step uses the same two-term inequality. The result is $Y^{(m)}$ with exactly $m$ misses.

This provides one simultaneous minimizer. The feasible sets shrink as the required count increases. The threshold test follows, and the bias sum is invariant under reassignment. $\square$

For tied forecasts at the cutoff the same construction works if a permitted tie resolution can be chosen. A fixed external priority order among ties may add constraints. The reported service boundaries in the data are strict.

## When even full error distributions agree

If both forecast and error distributions are fixed, a score upper bound alone no longer describes the problem. The association between forecast and truth can still be unidentified.

**Proposition 2.** Suppose two assignments share the same forecast multiset, true-label multiset and signed-error multiset, each marginal nonconstant where needed. Then every additive error score, including asymmetric scores, agrees exactly. The two Pearson correlations also agree.

**Proof.** The additive claim follows by summing over equal multisets. For a uniformly chosen record,

$$
2\operatorname{Cov}(x,y)=
\operatorname{Var}(x)+\operatorname{Var}(y)-\operatorname{Var}(x-y).
$$

All three variances are fixed, as are the denominators of the correlations. $\square$

A simple lower bound explains the scale of this phenomenon. Let $0<r<n$, let $g=y_{r+1}-y_r>0$, and suppose the selected and excluded forecasts are separated by at least $\delta>0$. With $m$ misses there are at least $s=m-m_0$ disjoint pairs, each an excluded urgent unit and a selected nonurgent unit. In such a pair the first signed error exceeds the second by at least $g+\delta$. Since $u^2+v^2\geq(u-v)^2/2$,

$$
\mathrm{RMSE}^2\geq\frac{s(g+\delta)^2}{2n}.
$$

When $\delta=g$ this is sharp even with a second assignment having the same three multisets and no misses. Take $r$ copies each of $h,h+g,h+2g$, set $k=r$ and, if desired, append larger labels. Start with forecasts equal to truth. Swapping $s$ pairs from the first two groups creates $s$ misses. Swapping $s$ pairs from the second and third groups instead produces zero misses. Each error distribution has $s$ copies of $g$, $s$ copies of $-g$ and zeros elsewhere. The five-unit example is the case $s=r=1$ and $g=1$.

### Constructing an exact pair on an arbitrary histogram

Let $p$ equal the sorted truth list and suppose $r\leq k\leq n-r$ with $p_k<p_{k+1}$. Use $Y^{(r)}$ to construct the assignment that misses every urgent unit. By Theorem 1 it already has minimum squared and exponential error among complete misses with these predictions. Let $b_d$ count signed errors equal to $d$ in that assignment.

Can we preserve every $b_d$ and serve every urgent unit? We try a more restrictive construction, leaving all urgent forecasts at their true value. Let $H_a$ count true labels equal to $a$. For distinct nonurgent label values $a,b$, let $z_{ab}$ be a nonnegative integer number of units with true value $a$ assigned forecast $b$. Seek

$$
\sum_{b\ne a} z_{ab}=\sum_{b\ne a} z_{ba}\leq H_a,\qquad
\sum_{b-a=d}z_{ab}=b_d\quad(d\ne0).
$$

The first constraint balances each changed forecast count and respects the number of available labels. Assign every unused unit its truth. The second constraint fixes all nonzero error counts. The zero count follows by subtraction. Thus a feasible integer table gives exactly the three desired multisets and leaves every urgent unit ahead of every nonurgent one. Failure of this restricted search would leave open constructions moving urgent forecasts too.

This is a contingency-table feasibility problem. For each of the four NASA cohorts we provide a short integer witness. Its lexicographic list order is immaterial. Verification adds counts and checks the identities directly, without trusting a solver's optimality report.

### Which changes must be offset elsewhere?

A threshold-crossing identity explains what the full error distribution does identify. Let the forecast cutoff move with the urgency horizon $h$ at a fixed offset $d$. The service rule accepts all forecasts at most $h+d$. Write

$$
M_d(h)=\#\{i:y_i\leq h,\ x_i>h+d\}.
$$

The function counts urgent omissions. It is the one-sided threshold event in the elementary quantile scores of Ehm and coauthors, applied to the shifted forecast $x_i-d$.

**Proposition 3.** For finite cohorts, equality of signed-error multisets is equivalent to equality of all areas

$$
A(d)=\int_{\mathbb R}M_d(h)\,dh
     =\sum_i (e_i-d)_+,\qquad d\in\mathbb R.
$$

On the same true labels, suppose the forecasts and signed errors have common multisets. A strict coverage advantage at one horizon with no tie at the service cutoff forces a disadvantage at another horizon along that same offset.

**Proof.** Unit $i$ is counted on the interval $[y_i,x_i-d)$ if that interval is nonempty. Its length gives the displayed formula. The right derivative of $A$ at $d$ is the negative count of errors strictly greater than $d$. These counts recover the entire error multiset. For the last claim choose $d$ to put the forecast cutoff between the last accepted and first rejected value. A strict advantage persists on a nonempty interval because the counts are right-continuous step functions. Equal areas then force the opposite inequality somewhere. The common forecast multiset gives identical accepted counts in the two assignments at each horizon. $\square$

This result allows the number of slots to change with the horizon. It would be incorrect to infer a crossing at the original capacity alone. For integer data the areas at integer offsets suffice, since $A(d-1)-2A(d)+A(d+1)$ is the number of errors equal to $d$.

## When the forecast list is not fixed

Suppose only the targets and score ceilings are known. Require that every selected forecast is at most $c$ and every excluded one at least $c+\delta$ for some $c$. Let $\delta\geq0$ be a prescribed margin. Zero corresponds to allowing arbitrary tie resolution. Let $S_m$ denote the set of selected units specified by the first block of $Y^{(m)}$.

**Theorem 4.** Suppose each score sums a common loss across units. Each loss is minimized at zero and is nondecreasing as the error moves away from zero on either side. Convexity is unnecessary. At least $m$ misses are possible under all the loss ceilings if and only if there is a common $c$ for which the following forecasts meet them,

$$
x_i(c)=
\begin{cases}
\min(y_i,c),&i\in S_m,\\
\max(y_i,c+\delta),&i\notin S_m.
\end{cases}
$$

For a bounded target and forecast range $[0,M]$, restrict $0\leq c\leq M-\delta$.

**Proof.** For fixed $c$ and membership, each projection is as close to the target as the assigned side permits, simultaneously minimizing the losses. The change in loss from assigning target $y$ to the selected side instead of the excluded side equals

$$
L(\min(0,c-y))-L(\max(0,c+\delta-y)).
$$

This expression is nondecreasing in $y$ by the two monotonicity assumptions. Thus selecting the smallest labels in each class and as many urgent labels as permitted minimizes every sum at once. A feasible forecast assignment gives a cut and hence a feasible projection. Conversely the displayed projections realize the selected set with the required separation. $\square$

With convex losses the score sums are convex functions of $c$. Each acts only on the penalized half of a residual, with a minimum at zero. The intersection of their sublevel intervals therefore characterizes feasibility. For squared loss the derivative is $2\sum_i (x_i(c)-y_i)$. An interior minimizer has exactly zero average bias. The replay finds it by sweeping the breakpoints $y_i$ for selected units and $y_i-\delta$ for excluded units. Between consecutive breakpoints the residual sum is affine.

**Optional exact bias constraint.** For convex losses, if the signed error sum must equal a specified $B$, first apply the exchanges in Theorem 1 to obtain $S_m$ without changing that sum. At fixed $c$, each residual now lies in an interval $[\ell_i,u_i]$ determined by membership and the forecast range. If $\sum\ell_i\leq B\leq\sum u_i$, choose $\theta$ so that

$$
\sum_i\min(u_i,\max(\ell_i,\theta))=B.
$$

Continuity gives a solution for finite bounds. These clipped residuals minimize every convex loss sum at the required bias. Indeed for a subgradient $a$ of $L$ at $\theta$, each clipped residual minimizes $L(e)-ae$ over its own interval. The subtracted terms sum to the constant $aB$. This bias extension is useful when a reported mean is binding.

## Reducing ambiguity with rank bins

A compact addition to the public report is the distribution of true labels within consecutive forecast-rank bins. If $k$ is a bin edge, all misses are identified. Otherwise just one bin straddles the cutoff. Sort the labels in every other bin to minimize all convex costs. The missed urgent count after that bin is fixed. Apply Theorem 1 to the straddling bin with the remaining required misses and capacity. The same score test is sharp because reassignment within one bin does not change the constraints on the others.

If only urgent counts are retained, let $b$ be the size of the straddling bin, $u$ its urgent count and $v$ its number of selected positions. Within that bin the missed count ranges from $\max(0,u-v)$ to $\min(u,b-v)$. Both extrema can be reached by ordering urgent positions. The interval width is at most $\min(v,b-v)$. For a fixed partition, maximizing over possible labels and cutoffs gives exactly $\lfloor b_{\max}/2\rfloor$, with $b_{\max}$ the largest bin size. Split a largest bin near its midpoint and place half its labels in the urgent class to attain the bound. Balancing bin sizes minimizes this worst width for a given number of bins. Where the intended capacity is already known, publishing the urgent count at that exact rank is simpler.

## Empirical setting

NASA C-MAPSS provides simulated engine trajectories. The last observed cycle and true number of subsequent operating cycles are available for each test engine. We cap targets at 125 cycles to match the released prediction study. None of the urgency thresholds considered here exceeds that cap. The test counts in FD001 through FD004 are 100, 259, 100 and 248. The readme lists FD004 train and test counts in the opposite order from the files. We checked distinct unit indices and used all 248 terminal labels in that test file.

Our main illustrative policy is $h=15$ and $k=\lceil n/5\rceil$. The four cohorts are treated as separate static service lists. In total there are 142 available slots for 102 urgent units. Every cohort can cover all its urgent units. A test trajectory's final observation is not a timestamp shared by the entire fleet. These rankings are standardized offline decisions, without a physical shop schedule.

### Exact assignments with the same score distributions

In all four cohorts the restricted integer construction succeeds. The two assignments in each row share every reported number. The only change in the service column is which of the units a forecast is assigned to.

| Cohort | Urgent | Slots | Misses, pair | RMSE | Correlation |
|:--|--:|--:|--:|--:|--:|
| FD001 | 10 | 20 | 0 and 10 | 9.840 | 0.96985 |
| FD002 | 46 | 52 | 0 and 46 | 17.818 | 0.91391 |
| FD003 | 10 | 20 | 0 and 10 | 12.666 | 0.94771 |
| FD004 | 36 | 50 | 0 and 36 | 15.205 | 0.93743 |

Both assignments use the true distribution of remaining lives as the forecast distribution. The squared-error sums are respectively 9,682, 82,224, 16,042 and 57,332. The exact aggregate error scores agree for any weighting of signed error that depends only on that error. The strict adjacent forecast gaps at the capacity cut are 2, 1, 3 and 1 cycles. No tie convention creates the reversal.

**Where coverage switches.** In FD002, taking $d=3$ places the forecast cutoff at 18 cycles for $h=15$. The first assignment omits 46 urgent units, the second zero. At $h=68$ the two rules accept the same number of units, 112, at a forecast cutoff of 71 cycles. Now the first assignment omits zero and the second omits 17. Both curves enclose exactly 1,219 engine-cycles. This comparison uses the archived witnesses. Other error-preserving assignments can place the offsetting misses elsewhere.

![Two synthetic assignments on the same FD002 labels. At each horizon, service covers forecasts up to three cycles beyond that horizon. The number of slots therefore changes along the horizontal axis.](figures/coverage.pdf)

### Lower error levels when the distribution can vary

Allow forecasts to change and require a quarter-cycle service margin. Applying Theorem 4 to a complete miss gives the following zero-bias constructions.

| Cohort | Cut $c$ | RMSE | Mean $A_{13,10}$ | Mean $A_{10,13}$ |
|:--|--:|--:|--:|--:|
| FD001 | $937/42$ | 6.081 | 0.472 | 0.534 |
| FD002 | $4377/172$ | 9.963 | 1.218 | 1.447 |
| FD003 | $419/16$ | 7.557 | 0.722 | 0.747 |
| FD004 | $925/36$ | 8.721 | 0.951 | 1.116 |

Thus, considered as simultaneous ceilings, RMSE below ten cycles, mean $A_{13,10}$ below 1.25 and mean $A_{10,13}$ below 1.5 remain compatible with all urgent units missed in every cohort, even at zero mean bias. The margin matters. At a one-cycle separation, FD002 requires minimum RMSE 10.165, so its complete miss no longer meets the ten-cycle constraint. These thresholds illustrate the constructed boundary and were inspected after examining the benchmark.

## A separate test on recorded 2026 forecasts

We used Hong Yan's July 2026 public archive for *Conformal prediction intervals for turbofan remaining useful life*. The base artifact contains point predictions for five fitted models on each cohort. Its manifest also identifies a tuned Transformer sensitivity run. Across the 24 test partitions, all 4,242 targets agree in order with the capped NASA values. Training was not repeated. We excluded calibration rows and never clipped the archived predictions themselves.

For each base model and cohort, let the two ceilings be the observed squared-error sum and observed $A_{13,10}$ sum. Freeze the model's own forecast multiset, which also fixes the bias. Ask how many misses are compatible with **no worse** values on both measures. Unlike the exact constructions above, a feasible reassignment here may strictly improve the scores. We then add the actual true-life histogram in each forecast quartile, using cumulative ceiling ranks. Actual service counts are held out of both calculations and used to compare the answers with what happened.

| Predictor | Observed | Score ceilings | With quartiles |
|:--|--:|--:|--:|
| CNN-LSTM with dual attention | 18 | 102 | 44 |
| Functional MLP | 15 | 100 | 41 |
| LightGBM | 7 | 96 | 36 |
| LSTM | 7 | 97 | 36 |
| Transformer | 5 | 93 | 35 |
| Total | 52 | 488 | 192 |

Each predictor has 102 urgent cases. Totals count the same engines under five predictors and carry no independence assumption. Until the linked analysis below we allow each model its own reassignment of lives. The maxima in this table refer to those separate information sets. In 14 of 20 model–cohort panels, a complete miss is feasible under the two original ceilings. After adding quartile histograms, the score ceilings no longer tighten the simple upper bound from the four urgent counts at this policy in any of the 20 panels. The four counts alone would certify the same maximum of 192. Under the opposite exponential convention the total maximum without quartile information is 489. Requiring both conventions and RMSE gives 488. The separate tuned Transformer has four actual misses, a maximum of 93 and a quartile-constrained maximum of 35.

![Left, minimum RMSE for a required miss count with a quarter-cycle selection margin and variable forecasts. Lines connect discrete counts. Right, archived omissions and sharp upper limits when forecasts and score ceilings are retained, with and without true-label quartile counts.](figures/triage.pdf)

### What if the scores have to match?

Consider a hypothetical release that rounds each predictor's RMSE and mean $A_{13,10}$ to the nearest 0.001 separately in each cohort. The service rule, targets and forecast multisets stay fixed. We compare the sharp maxima across the 510 urgent predictor–engine cases under three reporting policies.

| Information about both scores | No bins | With quartile histograms |
|:--|--:|--:|
| At most their observed values | 488 | 192 |
| Match their three-decimal reports | 487 | 192 |
| Match as exact real numbers | 52 | 52 |

All 40 assignments attaining the middle row strictly improve both unrounded scores while preserving their three-decimal reports. Adding the upper limits in the first row to the rounding requirement therefore leaves the middle row unchanged. This holds for both the archived forecasts and their stored versions rounded to 0.0001 cycle. Each score is rounded directly from the corresponding full-precision computation.

The difference of one miss arises on FD003 for the base Transformer. At native precision the observed RMSE and mean exponential score are approximately 13.51867828 and 5.09750430. The nine-miss witness gives 13.51865775 and 5.09750188. Both pairs display as 13.519 and 5.098. A tenth forces the exponential score **below** the display interval if RMSE is to stay in its own interval. Theorem 1 alone rules out excessive error. Here the lower limit matters too.

The last row already follows from exact equality of the exponential score on these panels. Integer synthetic assignments above demonstrate why such identification can fail for other forecast lists. The appendix proves the bounds and distinguishes exact equality from a finite-precision calculation.

## One true life across all five predictors

Assume the five prediction files preserve engine order within each cohort. This is supported by the source pipeline and matching sequences of true lives and operating regimes. There is no engine identifier in the forecast files. Under this assumption the archival rows permit a stronger requirement. Sort the engines by the first predictor and keep their ranks under all five. If the targets are hidden, how many cases can be missed when each row must receive the same remaining life for every model? A row outside three of the five service lists now contributes three misses if urgent.

**Theorem 5.** Under this linkage, the two observed score ceilings on each predictor and cohort permit exactly the following totals across the 510 urgent predictor–engine cases.

| Information in addition to the linked forecasts and life counts | Feasible totals |
|:--|--:|
| Two score ceilings per predictor and cohort | 11–401 |
| Also urgent counts within each predictor's forecast quartiles | 27–101 |
| Instead include the full life histogram within each such quartile | 27–99 |

Every integer in each range occurs. The actual 52 lies in all three. These bounds also hold if both displayed scores must be no worse to three decimals. Requiring both displayed scores to be *equal* is a separate restriction. The upper bound of 487 earlier permits a different assignment for each predictor.

The [linked forecast analysis](LINKED.md) gives the proof and the finite certificates. For a proposed set of urgent rows, a vector of nonnegative weights on the score ceilings and prices on label counts yields a necessary inequality. A recursion eliminates subsets that cannot satisfy the first inequality. Only 488 sets across all counts above the witnessed maxima survive that test. Additional prices exclude all of them. These 488 subsets are unrelated to the earlier total of 488 misses.

A [second certificate check](GROUPS.md) permits both scores to worsen by as much as 0.01 for each predictor and cohort. The sets in Theorem 5 do not change, even allowing half a unit in the fourth decimal place around each forecast center. This check groups rows by their number of service omissions. Extra prices remove all but seven of 2,957 surviving sets, and a single predictor excludes those seven. Thus the same sets also hold for ceilings displayed to two decimals. Equality of displayed scores remains a different question.

**Theorems 6 and 7.** With two rational predictors selecting the same fifth, deciding if both can miss every urgent case without increasing either RMSE is NP-complete. Even preserving exact quartile histograms and limiting ranking disagreements to a short unselected block permits hardness. On the other hand, if $d$ rows participate in ranking disagreements, testing at most $(n+1)(d+1)d!$ assignments suffices for convex score ceilings with no bin constraints or bins common to all predictors. The [proofs and restrictions](LINKED.md) distinguish ranking agreement from agreement on which engines to inspect.

A [displacement bound](DISPLACEMENT.md) allows different bin memberships. With a maximum change of $w$ ranks relative to one predictor, $s$ distinct lives and $q$ common rank intervals, at most $(n+1)2^{(6s+2)qw}$ assignments suffice. With unbounded $s$, even disjoint exchanges of adjacent pairs outside the service set can give NP-completeness for two RMSE ceilings and one urgent engine.

## Where the model comparison actually changes

Returning to separate predictor reports, under the main capacity and horizon, none of the five base predictors with strictly smaller RMSE and smaller $A_{13,10}$ than another has more misses in the same cohort. This negative result matters. Large compatible losses need not appear in measured performance.

For sensitivity we crossed horizons 15, 30 and 60 with capacities 10%, 20% and 30%, rounded up. Across that grid there are 315 model-pair comparisons ordered strictly by both metrics. Nine favor a predictor with more misses. For example, in FD004 at 30 cycles and 20% capacity, LightGBM has RMSE 19.318 and mean score 10.138 against LSTM's 21.341 and 25.692, yet misses 11 urgent cases versus nine. Three misses would be unavoidable in this setting. These comparisons reuse the same predictions and are descriptive.

| Horizon | Capacity | Observed | Score ceiling maximum | With quartiles |
|:--|--:|--:|--:|--:|
| 15 | 10% | 226 | 510 | 483 |
| 15 | 20% | 52 | 488 | 192 |
| 15 | 30% | 8 | 275 | 17 |
| 30 | 10% | 453 | 792 | 589 |
| 30 | 20% | 152 | 629 | 234 |
| 30 | 30% | 25 | 384 | 59 |
| 60 | 10% | 1,010 | 1,233 | 1,015 |
| 60 | 20% | 655 | 931 | 660 |
| 60 | 30% | 333 | 681 | 483 |

Each cell sums separate cohort and predictor optimizations. A different reassignment may be required for each capacity and horizon. The table does not claim one forecast assignment achieves all those maxima at once.

## A separate application to real truck histories

The [Scania Component X study](SCANIA.md) changes both the source and the task. It uses ordinal warning grades, an asymmetric benchmark cost and two capacity-limited orderings of a common set of alerts. Each assessment consumes one slot. Test histories were randomly truncated and the most urgent class is the last six time units before a recorded repair. The data support a retrospective benchmark calculation on individual trucks. They do not identify avoided failures or the value of intervening.

The fit issues 2,234 alerts on 5,045 test trucks. Of the 60 urgent trucks, 23 have no alert. Of the remaining 37, either ordering reaches just six in the first 253 slots. The two sets of 253 share 242 members.

Keep the ordinary confusion matrix, issued grades and both orders. Hold the loss at or below its measured value on each order at each half percentage point of the fleet through 20% staffing, giving 80 inequalities. Let $(g,u)$ count urgent cases among the first 253 under each order. The [joint calculation](SCANIA_SCORES.md) gives the exact set
$$
 0\le g,u\le37,\qquad |g-u|\le11,\qquad g,u\text{ integers}.
$$
All 742 pairs admit strict improvement in all 80 inequalities with a single assignment of true classes to trucks for each pair. If instead one requires all 80 mean losses to match hypothetical three-decimal reports, every observed urgent count at these checkpoints is identified. This depends on the numbers reported. Other exact loss curves with this matrix and these orderings can conceal a 16-truck difference at every checkpoint.

A different [design problem](SCANIA_DESIGN.md) holds the nominal counts fixed and allows extra cumulative counts without loss reports. In the single alert grade of the fitted model, seven well-chosen counts suffice to guarantee average ambiguity of at most five trucks over capacities one through 1,009 on a list. Guaranteeing the same width at every capacity requires 92 reports. Neither the benchmark nor the guarantee assumes that workshop staffing is known when scores are reported.

## Verification and interpretation

The short checker verifies the equal-error witnesses using integers. The full replay independently recovers their error counts from the areas at 1,012 cohort–offset combinations. For the reassignment audit we store sorted forecasts rounded to ten-thousandths of a cycle, aggregate score enclosures, quartile histograms and separate service counts. The source check reruns the cutoff tests on the original-precision predictions and verifies both sides of each reported reassignment boundary for both exponential conventions. None of the service or quartile boundaries changes with rounding. The three-decimal audit also checks interval bounds on the original binary rational forecasts. The exact-real identification test requires the two source archives because the ordinary replay omits the fitted forecast-to-target assignments.

Squared-error comparisons use integers. Exponential scores use a positive Taylor series with outward rounding at scale $10^{22}$. If argument $z\geq0$ and the last retained term is $t_{96}$, the remaining sum is at most $t_{96}z/(97-z)$ for $z<97$. The implementation requires $z\leq20$ and rejects overlapping score intervals when an inequality matters. Additional checks cover 4,014 independent high-precision exponential evaluations, 229,376 five-unit assignment and capacity cases, and 55 dynamic programs that merge sorted urgent and nonurgent streams under a required count at the cutoff.

These are finite-cohort information bounds. The exact pairs and upper-envelope reassignments deliberately use the labels. No forecasting algorithm is inferred to have produced them. A model trained prospectively would face a different problem. The archive contains simulations from a long-established benchmark. Its 2026 reuse gives a recent comparison of prediction artifacts, without making the underlying engines contemporary field observations.

For an actual service evaluation, a reviewer should choose a lead time and inspection capacity before seeing outcomes, then report the observed urgent count among selected units. Where multiple service capacities matter, rank-bin histograms make sensitivity to those choices auditable without releasing engine identifiers. Heterogeneous costs, uncertain degradation and repeated scheduling remain open extensions.

## Appendix. Certifying the effect of score precision

### Lower witnesses for a three-decimal report

Start at the assignment of Theorem 1, using the restricted version for quartile histograms. Exchange two selected targets, two unselected targets, or two of the same urgency class. These moves preserve the miss count. When quartiles are imposed, require both positions in the same quartile. Searching pairs of disjoint swaps with complementary changes to the two score totals yields the 40 witnesses. The replay checks all target counts and both score intervals directly. No reported comparison involves a rounding tie. A successful search supplies a lower bound regardless of how many other feasible assignments it misses.

### Why a tenth miss is impossible on FD003 for the Transformer

With quartile histograms, the upper count bound suffices on all 20 panels. Without quartiles, 19 panels attain the same maxima as under the score ceilings. Where that maximum is below complete omission, the minimum of at least one loss for the next miss exceeds the top of its rounding interval by Theorem 1.

For the remaining panel, $n=100$ and $k=20$. Write $Q$ for the squared-error sum and $A$ for the sum of $A_{13,10}$ losses. Necessarily $Q\le U=100(13.5195)^2$ and $A\ge509.75$. Take the complete-miss assignment of Theorem 1 as the diagonal of an assignment problem, with targets $z_j$ in that order. Forbid matches from the first 20 positions to urgent targets. On remaining edges let

$$
w_{ij}=(p_i-z_j)^2-(p_i-z_i)^2 .
$$

Every directed cycle has nonnegative total weight by optimality of the diagonal. Let $d(j,i)$ be the minimum path weight from $j$ back to $i$. Any permutation containing $i\to j$ has total squared error at least $Q_{\mathrm{diag}}+w_{ij}+d(j,i)$ because a permutation decomposes into disjoint cycles. Delete edges for which this exceeds $U$, or with no return path. The calculation retains 4,096 edges. The replay checks the path lower bounds using potential inequalities on all original edges.

For $\mu=61/500$, every admissible assignment satisfies

$$
A\le \mu U-\min_{\pi}\bigl(\mu Q(\pi)-A(\pi)\bigr),
$$

where the minimum runs over permutations on retained edges. The replay obtains row and column potentials for the assignment problem and verifies that on each edge their sum is at most a lower enclosure of the edge cost. Summing along a permutation gives a lower bound on the minimum. The resulting upper bound on $A$ is 502.646998 for stored forecasts and 502.646663 at original precision, both rounded outward. Both fall below 509.75. The multiplier was selected after inspecting this panel. The certificate holds independently of that selection.

### Exact equality at infinite precision

For rational forecasts take a common denominator $D$ and integer targets. Put $E=D(p-y)$ and let $H(E)$ be $13E$ for $E\ge0$ and $-10E$ otherwise. For $z=\exp(1/(130D))$,

$$
A+n=\sum_i z^{H(E_i)}.
$$

By Hermite's transcendence theorem for $e$, $z$ is transcendental since $z^{130D}=e$. Two exact scores for a common cohort size agree if and only if the integer exponent histograms agree. Otherwise subtraction would yield a nonzero integer polynomial vanishing at $z$.

For each forecast, list every distinct target value whose exponent occurs in the reference histogram. Enumerate the products of these lists and retain only assignments matching both target and exponent histograms. On each of the 24 fitted panels, including the tuned Transformer, exactly one assignment of target **values** to the distinct forecasts survives. Identities of units with equal targets can remain ambiguous. This holds under either scale convention separately, at both forecast precisions. Across these 96 checks the largest candidate product before screening has four assignments at native precision and 256 at stored precision. We use the original pairings to compute the reference histograms. A displayed score need not permit that reconstruction.

More generally, the two exact exponential scores together determine the signed-error multiset for rational errors of fixed sample size. Use a common denominator in any two candidate lists. If $M>0$ is the largest remaining absolute integer error, the largest exponent across both histograms is $13M$. Its multiplicities in the first and reversed-scale histograms give the counts at $+M$ and $-M$, respectively. Subtract their contributions at $13M$ and $10M$, then repeat. Only zeros remain. Recovering that multiset still permits the distinct service assignments in the integer examples.

## References

* A. Saxena, K. Goebel, D. Simon and N. Eklund (2008). [Damage Propagation Modeling for Aircraft Engine Run-to-Failure Simulation](https://doi.org/10.1109/PHM.2008.4711414). Included with the [NASA C-MAPSS data](https://data.nasa.gov/dataset/cmapss-jet-engine-simulated-data).
* N. Gebraeel (2010). [Prognostics-Based Identification of the Top-k Units in a Fleet](https://doi.org/10.1109/TASE.2009.2023209). IEEE Transactions on Automation Science and Engineering.
* C. Calauzènes, N. Usunier and P. Gallinari (2013). [Calibration and regret bounds for order-preserving surrogate losses in learning to rank](https://doi.org/10.1007/s10994-013-5382-3).
* W. Ehm, T. Gneiting, A. Jordan and F. Krüger (2016). [Of Quantiles and Expectiles: Consistent Scoring Functions, Choquet Representations and Forecast Rankings](https://doi.org/10.1111/rssb.12154).
* H. Liu and P. Grigas (2021). [Risk Bounds and Calibration for a Smart Predict-then-Optimize Method](https://proceedings.neurips.cc/paper_files/paper/2021/file/b943325cc7b7422d2871b345bf9b067f-Paper.pdf).
* J. Mandi, V. Bucarey, M. Mulamba and T. Guns (2022). [Decision-Focused Learning: Through the Lens of Learning to Rank](https://arxiv.org/abs/2112.03609).
* D. Fraiman and R. Fraiman (2026). [Imbalanced Classification under Capacity Constraints](https://arxiv.org/abs/2605.03289v2).
* M. Adeel (2026). [Operating-Condition Normalization in C-MAPSS: Matched Historical Baselines, Multi-Seed Robustness, and Prognostic-Score Trade-offs](https://arxiv.org/abs/2611.28759).
* H. Yan (2026). [Conformal prediction intervals for turbofan remaining useful life: an audit across operating regimes, code and run artifacts](https://doi.org/10.5281/zenodo.21330745). Zenodo. Derived distributions, group counts and synthetic reassignment tests adapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
