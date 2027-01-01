# Extra samples can hurt at arbitrarily large training sizes

More observations can increase the expected cost of a fitted projected inventory level policy even when the sample is large, the lead is fixed and the true distribution does not change. In the regime studied here, both the benefit and the harm become exponentially small. We compute the leading term, including its dependence on the delivery lead. We also ask how many observations an independent randomized rule needs to set aside to remove the oscillations.

## 1. Fit the demand law and the target

Use the lost-sales model in the [main paper](paper.md) with holding cost one, lost-unit penalty $p>0$, a fixed positive integer lead $L$ and real orders. Independent demands are zero with probability $1-r$ and otherwise have the law of an integrable positive variable $Y$ with essential infimum one. This normalization can be achieved by rescaling whenever the positive demand has a strictly positive lower endpoint. Set
$$
 \alpha=\frac1{1+p},\qquad 0<r<\alpha,\qquad B=(1-\alpha)^L .
$$
Take $n$ independent uncensored training observations, independently of service. Fit the empirical distribution, choose its smallest optimal fixed projection target, and operate that policy on the true distribution forever, keeping its forecast fixed at the empirical law. The training law has finite support. If all observations are zero its long-run cost at target $U$ is exactly $U$, since the first arrival sets stock to $U$ permanently. For a fixed law the cost is continuous and coercive in the target by [the state calculation](POSITION.md) and the lower bound below. The smallest minimizer is measurable, for example by using costs on rational targets to test attainment on each compact interval with rational endpoints.

Let $E_n$ be the expectation over training of the deployed long-run cost in excess of ordering zero. Use the limsup of the time-average expected cost from empty if necessary. At stock $W$ the one-period expected cost less the cost of ordering zero is
$$
 (1-r/\alpha)W+\alpha^{-1}\mathbb E[(W-D)^+\mathbf1_{\{D>0\}}\mid W]. \tag{N1}
$$
Ordering zero is therefore optimal even among unrestricted policies under the true law. The deployment criterion is an absolute cost difference per period, not a ratio of small differences.

**Theorem 25.** For every such law and fixed $L$,
$$
 E_n\sim C\,\Pr\{\operatorname{Bin}(n,r)>n\alpha\},
 \qquad C=(1-r/\alpha)\frac{B}{B+r(1-B)/\alpha}. \tag{N2}
$$
If $\lfloor(n+1)\alpha\rfloor-\lfloor n\alpha\rfloor$ is zero, then $E_{n+1}/E_n$ tends along that subsequence to $(1-r)/(1-\alpha)>1$. When the difference is one, the limit is $r/\alpha<1$. Both cases occur infinitely often.

The result for $L=1$ and $Y=1$ is unchanged if constant orders are included in the fitted choice with ties favoring projection, by [the two-point comparison](BINARY.md). The [four and five observation study](SAMPLE.md) covers a different finite range. The oscillations concern a prescribed fitting procedure. A decision maker can ignore information.

### Why the fitted target tends to a nonzero boundary

Let $s$ be the empirical positive fraction and $\widehat\mu$ the empirical mean of all observations. Use a tilde for forecasts under the fitted law. Write $B_s=(1-s)^L$. The main paper shows, pathwise even if the forecast is wrong, that the forecast equation at time $t$ is exact,
$$
 U=\widetilde{\mathbb E}_t W_{t+L}.
$$
The expectation uses $L$ fresh demands under the fitted law, with the current stock and pending arrivals fixed. Considering all-zero forecast demands, or bounding the total possible consumption by total demand, gives
$$
 B_s W_t\le U,\qquad W_t\le U+L\widehat\mu. \tag{N3}
$$
Under the fitted law, mean stock from date $L$ onward is $U$. Its cost is at least $U-\widehat\mu$ by the mean carry alone, and the zero policy costs $p\widehat\mu$. Thus every optimal target obeys $U\le\widehat\mu/\alpha$.

If $s\le\alpha$, (N1) with $r$ replaced by $s$ shows that the selected target is zero. This explains the **strict** inequality in (N2). Suppose $s>\alpha$. For $U\le B_s$ and $s<1$, (N3) bounds stock by one, so there is no carry after a positive demand. The fitted excess cost equals $(1-s/\alpha)U$ on this interval and is strictly decreasing. Every optimizer has $U\ge B_s$, also true trivially at $s=1$. Comparing to $B_s$ in (N1), the fitted long-run mean of
$(W-D)^+\mathbf1_{\{D>0\}}$ is at most
$$
 (s-\alpha)(U-B_s). \tag{N4}
$$

Condition on the upper binomial tail in (N2). Then $s\to\alpha$ from above in probability. Indeed adjacent probability ratios beyond the cutoff are bounded above by $\rho=r(1-\alpha)/[\alpha(1-r)]<1$. Conditional on the count, the positive observations are independent draws of $Y$. Hence $\widehat\mu$ stays bounded in probability, and for each fixed $\varepsilon>0$ the fitted mass of $[1,1+\varepsilon/2]$ is bounded away from zero with probability tending to one. The right side of (N4) tends to zero in conditional probability.

In fact $U-B_s\to0$ in this conditional probability. Fix $\eta>0$ and $0<\varepsilon<\eta/2$. Whenever $W_t\le1+\varepsilon$, under a forecast string containing a positive demand at least $\min(W_t,1)$ of the initial stock can be charged to consumption. Consequently
$$
 U\le B_s W_t+(1-B_s)(W_t-1)^+ +\sum_{i=1}^L q_{t+i}
 \le B_s+\varepsilon+\sum_{i=1}^L q_{t+i}.
$$
If $U\ge B_s+\eta$, a block of $L$ actual zeros increases stock by at least $\eta-\varepsilon$ unless it is already above $1+\varepsilon$. During zeros stock cannot fall. A fixed number of consecutive zero blocks thus forces stock above $1+\varepsilon$ from any state. For $s$ near $\alpha$, this event has probability bounded below under the fitted law. Follow it by a demand in $[1,1+\varepsilon/2]$. This gives a positive lower bound on the left side of (N4), uniform over the indicated typical training laws, by using this preceding string at every sufficiently late date. This contradicts (N4) as $s\to\alpha$ and $U$ remains bounded. Since the exceptional conditional probabilities can be made arbitrarily small, the claim follows.

### Deployment with the wrong forecast

On these conditional typical samples, $W_t\le U/B_s=1+o(1)$ uniformly in the entire observed demand path by (N3), where the error tends to zero in conditional probability. This also holds on any forecast path starting from a reachable state. Positive demands almost reset carry. Applying the exact carry recursion for $L$ forecast steps therefore gives
$$
 U=B_s W_t+\sum_{i=1}^L(1-s)^{L-i}q_{t+i}+o(1).
$$
The error is bounded by $L(U/B_s-1)$ because the extra carry in each positive-demand step is at most $U/B_s-1$. For each fixed training set under consideration, average in time and take expectations under true demand. Conservation of stock implies that average orders equal average sales up to a vanishing endpoint term. Each true period's expected sales differ from $r\,\mathbb E W_t$ by at most $r(U/B_s-1)$. Thus every limit point $\bar W$ of the expected stock averages satisfies
$$
 U=[B_s+r(1-B_s)/s]\bar W+o(1).
$$
By (N1), excess deployment cost tends to $C$ in conditional probability.

The expectation also converges. Indeed the excess is nonnegative and bounded above by mean stock, hence by $(1/\alpha+L)\widehat\mu$. Conditional on a positive count $k$, the empirical mean is bounded above by an average of $k$ independent copies of $Y$. These averages are uniformly integrable. For instance, by convexity the expectation of their positive part above $M$ is at most $\mathbb E(Y-M)^+$ for every $k$. This also covers the conditional mixture, including $s=1$. Multiplying the conditional limit by the tail probability proves (N2).

### The integer correction

Put $\delta_n=1-\{n\alpha\}$, where braces denote fractional part. Define
$$
 H=\alpha\log(\alpha/r)+(1-\alpha)\log((1-\alpha)/(1-r)).
$$
Stirling's formula at the first admissible count $n\alpha+\delta_n$ and the adjacent probability ratio give
$$
 E_n\sim
 \frac{C\exp(-nH)\rho^{\delta_n}}{(1-\rho)\sqrt{2\pi n\alpha(1-\alpha)}}. \tag{N5}
$$
Indeed each additional fixed count multiplies the mass asymptotically by $\rho$, and the products are bounded by a geometric sequence with that ratio. Taking successive ratios gives the two limits. The floor increments have limiting mean $\alpha$ and can only be zero or one. $\square$

## 2. How much randomization removes the increases?

Before seeing the data, independently choose $J$ from a **fixed** finite set of nonnegative integers, with probabilities $w_j$. Fit on the first $n-J$ observations. Denote the expected excess by $F_n=\sum_j w_j E_{n-j}$ for $n>\max J$. We ask for a single rule working for each $0<r<\alpha$, allowing the onset of monotonicity to depend on $r$, $Y$ and $L$.

**Theorem 26.** If $\alpha=a/b$ in lowest terms, taking $J$ uniform on $0,\ldots,b-1$ gives eventual strict decrease of $F_n$ for every such demand law. Any fixed finite rule giving eventual nonincrease for every such law must put probability $1/b$ in each residue class modulo $b$. Consequently the minimum support size is $b$, and the unique rule minimizing the mean number set aside has mean $(b-1)/2$ and is the uniform rule just described. For irrational $\alpha$ no fixed finite rule works for every such law.

This is a restriction on independent bounded choices of training size. It is not an optimality assertion among all possible learning algorithms.

*Proof.* For the uniform rule,
$$
 F_{n+1}-F_n=(E_{n+1}-E_{n+1-b})/b.
$$
By (N5) the two terms on the right have ratio tending to $\exp(-bH)<1$. For necessity, write $u_n=\{n\alpha\}$, $d(u)=1-\{u\}$ and
$$
 f(u)=\sum_j w_j d(u-j\alpha).
$$
Up to the positive factor $C\exp(-nH)/[(1-\rho)\sqrt{2\pi n\alpha(1-\alpha)}]$, (N5) gives $F_{n+1}-F_n$ equal to
$$
 \sum_j w_j e^{jH}\big[e^{-H}\rho^{d(u_n+(1-j)\alpha)}
           -\rho^{d(u_n-j\alpha)}\big]+o(1). \tag{N6}
$$
Here the error tends to zero for each fixed $r$. As $r\uparrow\alpha$, $H=O((\alpha-r)^2)$ and $\log\rho=-(\alpha-r)/[\alpha(1-\alpha)]+O((\alpha-r)^2)$. The sum, without its $o(1)$, equals
$$
 \log\rho\, [f(u_n+\alpha)-f(u_n)]+O((\alpha-r)^2)
$$
uniformly in phase since the support is finite and $d$ is bounded. If the bracket is bounded strictly below zero infinitely often along one subsequence, choose $r$ sufficiently close to $\alpha$ and **then** take large $n$ on that subsequence. Equation (N6) is positive infinitely often, even for $Y=1$.

For rational $\alpha$, $f(u_n)$ is periodic. Unless constant it has a negative increment on a recurrent phase. Constancy requires
$$
 0=-\alpha+\sum_j w_j\,\mathbf1_{\{\{u_n-j\alpha\}\ge1-\alpha\}}
$$
at all $b$ phases. Each window of $a$ consecutive points on the $b$-point circle therefore carries weight $a/b$ under the distribution of $\{J\alpha\}$. Subtract adjacent window sums. Weights $a$ places apart agree, and coprimality forces uniformity. The map from $J\bmod b$ to circle points is a permutation. Placing each residue's weight at its least nonnegative representative uniquely minimizes the mean.

For irrational $\alpha$, $f(u+\alpha)-f(u)$ is piecewise constant with integral zero on the circle. If $j_0$ is the smallest support point, the jump of $f(u+\alpha)$ at $u=\{(j_0-1)\alpha\}$ is uncancelled since no support point has that phase. Thus the difference is nonzero on an open interval and negative on some open interval. Density of the irrational rotation gives infinitely many visits, proving impossibility. $\square$

The residue condition alone is insufficient for arbitrary delayed rules. For $\alpha=1/2$, $r=1/10$ and $J$ equally likely to be zero or three, each residue has mass $1/2$. At odd $n$, (N2) and its adjacent ratios give $E_n/E_{n-3}\to81/125$ and $(F_{n+1}-F_n)/E_{n-3}\to88/625>0$.

For the full class $0<r<\alpha$ at rational $\alpha$, the uniform rule on the first $b$ delays also eventually has strictly lower expected excess than **each other fixed rule** with the universal guarantee. Compare weights residue by residue. Any positive weight at $j+kb$ with $0\le j<b$ and $k>0$ can be moved to $j$ to reduce expected excess eventually, since $E_{n-j-kb}/E_{n-j}\to e^{kbH}>1$. This comparison is for each fixed law and comparator, with no uniform onset.

For example, $p=1$ gives $\alpha=1/2$. A fair choice between all observations and dropping the last one removes eventual increases for each fixed $0<r<1/2$. At $p=4$ the minimum mean number set aside is two. The rule addresses monotonicity of expectation over training and randomization. It does not minimize cost at every individual sample size.

## Comparisons and checks

[Besbes and Mouchtaki, Section 3.2.2](https://arxiv.org/abs/2107.02742v3) discuss nonmonotonicity for the sample average newsvendor decision and develop randomization over order statistics in the same paper. [Bousquet and coauthors](https://arxiv.org/abs/2202.05246v3) study monotone learning in a broader statistical setting. Recurring increases caused by changes in the probability of choosing a high-risk solution also appear in the two-solution regression example of [Chen, Loog and Krijthe](https://doi.org/10.1007/978-3-031-39144-6_2). [Patil, Du and Kuchibhotla, Theorem 4.1](https://arxiv.org/abs/2210.11445v3) use cross-validation to choose subsample sizes for bagging in a proportional asymptotic regime. Here one independent draw fixes the training size for a single policy. The binomial tail and its integer correction are classical. See [Györfi, Harremoës and Tusnády, Section 3](https://arxiv.org/abs/1205.1005v1) for lattice sums and the weak binomial threshold. Equation (N5) uses a strict cutoff, including when $n\alpha$ is an integer. The question here is the leading excess after operating a **fitted positive-lead feedback rule**, and what an independent finite random reduction in its training size can guarantee.

The [arithmetic checks](scripts/size.py) test the phase argument, both binomial tail ratios and the forecast and stock balance used for (N2). They use [constructed inputs](evidence/size.json). The proof of the asymptotic equivalence is analytical. Neither the tail probabilities nor their smoothed versions are substituted for exact finite-sample policy costs.

Three follow-ups separate the effects of [knowing the training count](PHASE_RULE.md), [restricting the possible demand laws](MARGIN.md) and [limiting the average discard](PRICE_OF_SMOOTHING.md). These results concern eventual expected excess cost under the stated fitting rule. They do not justify routinely discarding training data.
