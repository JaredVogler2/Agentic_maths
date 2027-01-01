# When one more observation hurts on average

A fifth observation need not improve performance, even on average over **all** histories. The example uses a one-period delivery lead and unit orders of demand. Increasing the penalty can reverse the sign of the effect.

**Experiment.** In every period, demand is one with probability $r$ and zero otherwise. Observe $n$ independent, uncensored draws. Fit their empirical law, optimize the long-run expected cost under that law and deploy the rule forever on a fresh independent sequence from the true law. Orders are real, holding costs one per unit per period and each lost unit costs $p$. Refit both the forecast and the policy parameter when changing $n$. Write $R_n(r,p)$ for the expected deployed long-run cost, averaged over all $2^n$ training strings.

Fit a projected inventory level policy (PIL). The results are unchanged if one optimizes over PIL and constant orders together, breaking ties in favor of PIL. This follows from [Theorem 19](BINARY.md) for nondegenerate fitted laws. The tie rule matters on an all-ones history. Under that forecast a constant order of one also fits perfectly, but incurs unbounded average holding cost under any $r<1$.

**Theorem 20.** Let $0<r<1$. Put $G=R_5-R_4$.

- If $5.04\le p\le5.06$, there are exactly two zeros of $G$ in $r$, one in $(0.100,0.101)$ and one in $(0.561,0.562)$. Going from low to high $r$, its signs are $+,-,+$. For every such $p$, $R_5>1.05R_4$ throughout $(0,0.05]$ and $[0.69,0.85]$.
- If $8.90\le p\le9.05$, there is just one zero, in $(0.151,0.156)$. The sign is positive below it and negative above it.

The bands were chosen after exploring examples. These are exact statements about the specified fitted rule, not estimates of effects in a population of stores.

| True unit probability | Penalty | Four observations | Five observations | Change |
|---:|---:|---:|---:|---:|
| 0.05 | 5.05 | 0.38821 | 0.40805 | +5.11% |
| 0.50 | 5.05 | 1.17171 | 1.13630 | $-3.02\%$ |
| 0.75 | 5.05 | 0.58371 | 0.62055 | +6.31% |
| 0.75 | 9 | 0.65581 | 0.54812 | $-16.42\%$ |

This calculation does not condition on four special observations as in [the lead-two service example](FIFTH_SERVICE.md). Even the adverse case at $r=0.75$ comes from rare training counts. At $p=5.05$ a fitted probability of $1/2$ calls for full coverage. With five observations, two successes instead give $2/5$ and a lower target. At $p=9$, the latter case also calls for full coverage.

## 1. Evaluate a fitted policy under the true law

Write $s$ for the fitted probability, $t=1-s$, $U$ for the target, $X$ for stock immediately before demand and $m=\min(X,1)$. Regardless of the true law the forecast is computed with $s$. By (B1), for current demand $D$ the next stock is $X'=U+(s-D)m$. This recursion is valid from empty even on an unforeseen sequence by the pathwise nonnegativity argument in the [main paper](paper.md). For $0<s<1$ both maps have Lipschitz constants at most $\max(s,t)<1$ on the reachable set. Driving two copies with identical demands contracts their distance geometrically. Iteration from the remote past converges by boundedness and contraction, giving the stationary averages from empty.

Put $M=\mathbb E_r m$. Independence gives mean stock $U+(s-r)M$ and mean sales $rM$. The deployed cost in excess of ordering zero is
$$
 g_s=U+[s-(p+2)r]M. \tag{S1}
$$
In particular the full target $U=2-s$ gives $M=1$ after startup and $g_s=Z=2-(p+2)r$. This also holds at $s=1$ by direct iteration. When $s=0$, fitting gives $U=0$ and $g_0=0$.

For each exceptional case below, choose an integer $j\ge1$ and put
$$
 A_i=\sum_{\ell=0}^i s^\ell,\qquad U_j=\frac{1+t s^j}{A_j}.
$$
The table entries satisfy $t<U_j$, $U_j A_{j-1}<1<U_j A_j$. If the last unit demand is followed by $i<j$ zeros, the new clipped stock is $U_j A_i-t s^i m_*$, where $m_*$ was the clipped stock just before that unit. At $j$ zeros, $U_j A_j-t s^j=1$ ensures saturation for every $m_*\le1$, which then persists through further zeros. Under the true law, the age $i$ has probability $r(1-r)^i$ and, given this string, $\mathbb E m_*=M$. Thus with $w=1-r$,
$$
 M=\frac{w^j+r U_j \sum_{i<j}w^i A_i}
          {1+r t\sum_{i<j}(ws)^i}. \tag{S2}
$$

## 2. Verify every fitted decision

The table specifies $j$ by penalty band. A zero denotes the full target $2-s$. The only other fitted probability is zero.

| Fitted $s$ | $1/5$ | $1/4$ | $2/5$ | $1/2$ | $3/5$ | $3/4$ | $4/5$ | $1$ |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| Lower band | 8 | 4 | 1 | 0 | 0 | 0 | 0 | 0 |
| Higher band | 3 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |

Under the fitted law, cost is $ps+U-(1+p)s M$. Conditioning on the last demand and bounding clipped stock by one after a zero, and by actual stock after a unit, gives
$$
 M\le t+s(U-tM),\qquad M\le1 .
$$
The two affine bounds meet at $U=2-s$ and are attained there. Whenever $(1+p)s^2>1+st$, the implied lower bound on cost decreases strictly up to this point and increases strictly after. This covers all full entries. At $s=1$ the fitted stock is just $U$ after startup.

For an exceptional entry, replace $U_j$ in (S2) by a variable $U$, and set $r=s$. This gives an upper bound for $M$ at every $U$, since clipping can only reduce subsequent stock along a string of zeros and the tail was bounded by one. The bound is exact at $U_j$. Just below $U_j$ we can subtract an additional
$$
 s\,t^{2j+1} A_j(U_j-U)
$$
from the numerator. Indeed, on the event of $j+1$ zeros, one unit and $j$ zeros immediately preceding the observation, the first zeros force $m_*=1$ since $U A_j>1$. The final zeros leave clipped stock at most $U A_j-t s^j=1-A_j(U_j-U)$.

Put $C=1+st\sum_{i<j}(st)^i$ and $B=\sum_{i<j}t^i A_i$. For each entry with $j>0$ and band endpoints $l,h$, direct rational substitution shows
$$
 (1+h)s^2 B<C<(1+l)s^2(B+t^{2j+1}A_j).
$$
These strict slopes give a strict local minimum. Convexity in $U$ by [Lemma 16a](FIFTH.md) makes it the unique global minimum. The smallest left-side ratio $C/[(1+h)s^2B]$ exceeds 1.001, and every right-side expression divided by $C$ exceeds 1.0009. The exact values are recorded in [the certificate](evidence/sample.json).

## 3. Locate all reversals

Sum (S1) over the binomial training counts. The full-coverage cost increment $Z$ is the same for all full entries, so most terms cancel. We obtain
$$
 \begin{aligned}
 R_4&=pr+(1-w^4)Z+4rw^3(g_{1/4}-Z),\\
 G&=rw^3[5w g_{1/5}+10r g_{2/5}-4g_{1/4}-6rZ].
 \end{aligned} \tag{S3}
$$
Multiply the bracket by the product of the denominators of (S2), taking a denominator of one for a full entry, to obtain a polynomial $P(r)$. The multiplier is positive. For degree $d$ and interval $[a,b]$ use the coefficients in ascending powers of $x$ of
$$
 (1+x)^d P\left(\frac{a+bx}{1+x}\right).
$$
For $[0,1]$, the signs are the following at **both** endpoints of each penalty band.

| Band | Degree | Consecutive coefficient signs |
|:---|---:|:---|
| Lower | 15 | 2 positive, 8 negative, 6 positive |
| Higher | 7 | 1 positive, 7 negative |

The coefficients are affine in $p$, so this holds throughout each band. Descartes' rule of signs bounds the number of interior roots by two and one respectively. At the four lower-band bracket endpoints listed in the theorem, direct substitution gives signs $+,-,-,+$ in that order. The higher-band pair gives $+,-$. These signs hold at both penalty endpoints and hence throughout each band. Continuity proves the root counts and signs. For the percentage assertion repeat the transform for $(20G-R_4)/r$ multiplied by the same positive denominator. All 19 coefficients on **each** stated interval are positive at both prices. This proves the strict margin. $\square$

The [first calculation](scripts/sample.py) expands the rational expressions. An [independent implementation](scripts/sample_retest.py) solves balance equations for the stock moments by age, enumerates all 48 training strings across the two sample sizes, then interpolates the eight polynomials at interior rational points. It checks 124 coefficient signs and 16 additional evaluations.

## Scope

More data can hurt a fitted decision. [Besbes and Mouchtaki, Section 3.2.2](https://arxiv.org/abs/2107.02742v3) already show such behavior for the data-driven newsvendor. The narrower question here is the average cost of operating a feedback policy indefinitely, using an estimated forecast inside the order recursion at a positive lead. There is no claim that more information hurts an optimal decision maker, who could ignore an observation. The [large-sample result](SIZE.md) gives a separate test for whether the effect must disappear as the sample grows.

A [third derivation](SAMPLE_AUDIT.md) gives exact one-sided derivatives at each selected target and checks both price bands with Sturm sequences.
