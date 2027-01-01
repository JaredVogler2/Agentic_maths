# How order size affects the value of observing lost demand

## A local comparison with replenishment delay

When sales are recorded but lost sales are invisible, a positive stock level reveals whether a unit was requested. At zero stock the same sales record is consistent with both outcomes. A retailer can use a small order to avoid losing information. Does the smallest admissible order have to shrink at a particular rate?

For independent zero-or-one demand the answer changes sharply with the grid of allowed quantities. At any fixed positive lead time, every fixed grid incurs a strictly larger local minimax cost than observing all demands. **Any** diverging number of subdivisions per unit recovers the full-information constant. This includes extremely slow refinement. The result uses a finite operating horizon, permits learning during operation and compares with a manager who knows the demand probability. It concerns a neighborhood of a decision threshold. The benchmark and scope differ from the other [inventory results](README.md).

### Model

At each date $t=0,\ldots,T-1$ a demand $D_t$ equals one with probability $r$ and zero otherwise, independently. An initial sample contains $n$ independent uncensored observations, independent of these demands. At $t$ the stock before demand is $W_t$. A new order is placed for arrival at $t+L$, with fixed integer $L\ge1$, **before** seeing the current demand. Start empty, including the first $L$ arrivals. For arrivals $q_i\ge0$ the dynamics and charge are
$$
 W_{t+1}=(W_t-D_t)^++q_{t+1},\qquad
 (W_t-D_t)^+ + p(D_t-W_t)^+ .
$$
There is no terminal salvage or replenishment cost. Policies can be randomized. They see their own orders and sales. In the full-information experiment, they also see every demand. Allowed quantities are either unrestricted nonnegative reals or nonnegative multiples of $1/g$, where $g$ is a positive integer. All grids include one. Cost means expected cost per period. Regret is cost less the minimum for the same horizon and initial state with $r$ known.

Write
$$
 \alpha=\frac{1}{1+p},\quad \sigma=\sqrt{\alpha(1-\alpha)},\quad
 \beta=\frac{1}{1+L\alpha},\quad N=n+T.
$$
Take $T\to\infty$, $n/N\to\kappa\in[0,1]$. The planner knows $p>0$, a fixed $K>0$ and the local family
$$
 r=\alpha+\frac{\sigma x}{\sqrt N},\qquad -K\le x\le K,
$$
but does not know $x$. For large $N$ all these probabilities are interior. Let $V_{n,T}$ be the infimum over policies of the maximum regret on this family. With $\Phi$ the standard normal distribution function define
$$
 J(c)=\max_{0\le x\le K} x\int_0^1
       \Phi\!\left(-x\sqrt{\kappa+c(1-\kappa)u}\right)\,du,\qquad
 A=\frac{\sigma\beta}{\alpha}.
$$

**Theorem 21.** For the model above the following conclusions hold.

1. With every demand observed, $\sqrt N V_{n,T}\to A J(1)$ on **every** grid.
2. With only sales observed, the same limit holds for real orders and for *every* sequence $g\to\infty$.
3. With only sales observed and a fixed $g$, put $c_g=1-\alpha(1-\alpha)^g/(g+1)$. Then
$$
 \liminf\sqrt N V_{n,T}\ \ge\ A J(c_g).
$$
If $\kappa<1$, this is strictly larger than $A J(1)$. In particular, for a sequence of grids to attain the full-information limit when $\kappa<1$, it is necessary and sufficient that $g\to\infty$.
4. If $\kappa=1$, the full-information limit is achievable even with integer orders and only sales observed.

The bound in part 3 need not be sharp. For $g=1$, [the stopping result](STOPPING.md) gives the exact limiting optimization problem and a stronger lower bound. The distinction between observing all demand and observing only sales presumes exact recording. Price rounding, noisy counts and order charges could change the conclusion.

## 1. An exact benchmark

Put $Y_t=\min(1,W_t)$, $H_t=(W_t-1)^+$ and $\Delta=(r-\alpha)/\alpha$. Mean cost at $t$ is
$$
 pr-\Delta\,\mathbb E Y_t+\mathbb E H_t. \tag{L1}
$$
The post-order inventory position before demand at $s$ is $P_s=W_s+\sum_{i=1}^L q_{s+i}$. For $t=s+L<T$ we have
$$
 P_s=W_t+\sum_{i=s}^{t-1}D_iY_i,\qquad
 \mathbb E H_t\ge b_r\,\mathbb E(P_s-1)^+,\qquad b_r=(1-r)^L. \tag{L2}
$$
For the second inequality use the event of $L$ successive zero demands starting at $s$, independent of $P_s$. Denote $\mathbb E Y_t,\mathbb E H_t$ by $y_t,h_t$. Then
$$
 y_t+r\sum_{i=t-L}^{t-1} y_i\le 1+(b_r^{-1}-1)h_t. \tag{L3}
$$
This uses $\mathbb E P_s\le1+\mathbb E(P_s-1)^+$.

The unit base-stock policy replenishes the position to one each period. It is feasible because no sale increases position. Starting empty it never exceeds one and (L3) holds with equality, $h_t=0$ and $y_t=0$ before $L$. Its sequence from $L$ onward is
$$
 z_k=1-r\sum_{i=\max(0,k-L)}^{k-1}z_i,\qquad k\ge0.
$$
The policy interpretation gives $0\le z_k\le1$. For $r\le\alpha$, ordering zero is optimal by (L1). For $r>\alpha$, multiply (L3) for $L\le t<T$ by $z_{T-1-t}$ and sum. The coefficient on each $y_t$ for $t\ge L$ is exactly one. Thus
$$
 \sum_t y_t\le T d_T(r)+(b_r^{-1}-1)\sum_t h_t,\qquad
 d_T(r)=T^{-1}\sum_{k=0}^{T-1-L}z_k.
$$
If $\Delta(b_r^{-1}-1)\le1$, the unit policy is optimal even among real orders with full information. This covers the entire local family above the threshold eventually. In fact for $T\ge2L+1$ the condition is necessary above the threshold. At $s=T-1-L$ there is positive probability of one unit on hand and no pending orders under the unit policy. On this event order one extra unit for the last date. That unit causes one extra holding charge if all $L$ intervening demands vanish and gains $\Delta$ in expectation otherwise. The improvement is strict exactly when $\Delta(b_r^{-1}-1)>1$.

Summing the unit-policy equalities without weights shows $d_T(r)=(1+Lr)^{-1}+O_L(1/T)$. In particular $d_T(r)=\beta+o(1)$ uniformly here. For any policy the exact regret for all large $N$ is
$$
 \Delta^+ d_T(r)-\Delta\,\mathbb E\bar Y+\mathbb E\bar H , \tag{L4}
$$
where a bar denotes a time average. Consequently ordering zero gives worst regret $O(N^{-1/2})$. In lower bounds we may restrict attention to sequences with that worst-case rate. By $0\le Y_t\le1$ their $\mathbb E\bar H$ is $O(N^{-1/2})$ uniformly.

**A distinction for the infinite horizon.** The unit policy minimizes long-run average cost for $r>\alpha$ exactly when
$$
 \Delta(b_r^{-1}-1)\le1+Lr. \tag{L5}
$$
Indeed, summing (L3) unweighted and discarding at most $L^2$ boundary terms gives
$(1+Lr)\mathbb E\bar Y\le1+(b_r^{-1}-1)\mathbb E\bar H+O_L(1/T)$.
For necessity, replenish to one whenever the pre-order position is zero. If the pre-order position is one and all of it is on hand, order an extra unit. Otherwise order nothing. Inductively $P_s$ is one or two, and whenever two, at least one unit is on hand. The latter follows because a sale reduces position by one whenever stock is positive. Conditional on $P_s=2$, the stock $W_{s+L}$ exceeds one exactly on the event of $L$ zeros, so (L3) is always equality. Position two has positive limiting lower frequency in expectation. A string of $L+1$ zeros suffices to reach it from any reachable state. Thus $\mathbb E\bar H$ has positive liminf, proving strict improvement if (L5) fails. The average and finite-horizon conditions differ because a last-period opportunity has no subsequent inventory effects.

## 2. Reduction of the lower bound to testing

Divide operation into consecutive blocks of length $m=\lfloor\sqrt T\rfloor$ and a possible shorter last block. Its vanishing weight can be ignored in bounded $Y$ terms. Fix $0<x\le K$ and compare the two local probabilities corresponding to $+x,-x$. At a block start, condition on an observable history $h$ including the policy's independent randomization, which can all be drawn in advance. Denote conditional expected block averages by $a_\pm(h)$ for $Y$ and $e_\pm(h)$ for $H$.

Uniformly over reachable histories, $|a_+-a_-|=o(1)$. The two laws of the next $m$ independent demands have total variation distance $O(\sqrt{m/N})$ by the binary relative entropy bound and Pinsker's inequality. The statistic lies in $[0,1]$ and is the same function of the history and those demands. Further, summing (L3) within a block gives
$$
 a_+(h)\le\beta+C e_+(h)+O_L(m^{-1}+N^{-1/2}).
$$
For this conditional use of (L3), omit the first $L$ dates, bound them by one in $Y$ and charge only a bounded number of missing terms at both ends. All future zero-demand events used in (L2) then start inside the block. $C$ may be chosen uniformly for large $N$.

Set $Z(h)=\min(1,a_-(h)/\beta)$. This is a randomized decision probability for classifying the history as $+$. We have
$$
 a_-\ge\beta Z,\qquad a_+\le\beta Z+C e_++o(1).
$$
In the equally weighted average of the two regrets, the cost of the $C e_+$ term is absorbed by the positive $H$ term for large $N$. Multiplying (L4) by $\sqrt N$ gives a lower bound of $Ax$ times the block-length-weighted mean of the testing errors
$$
 \frac{\mathbb E_- Z+\mathbb E_+(1-Z)}{2}
$$
up to $o(1)$. The supremum regret is at least this average.

If the tester is given $k$ independent Bernoulli observations, the minimum error for these equally weighted hypotheses tends to $\Phi(-x\sqrt v)$ whenever $k/N\to v\in[0,1]$. For $v>0$ the likelihood-ratio threshold per observation is $\alpha+O(N^{-1})$ by expanding the logarithms at $\alpha$, and the binomial central limit theorem applies. For $v=0$ the same total variation bound as above gives error tending to one half. The error approximation by $\Phi(-x\sqrt{k/N})$ is uniform in $0\le k\le N$ by subsequence compactness.

At a block starting at $s$, the entire history can be simulated from $n+s$ independent outcomes and independent randomization. Therefore even with perfect information feedback the limiting lower bound after taking a Riemann sum is $Ax\int_0^1\Phi(-x\sqrt{\kappa+(1-\kappa)u})\,du$. Maximizing in $x$ gives $AJ(1)$.

## 3. The information loss with a fixed grid

Let $K_s$ be the number of dates with positive stock strictly before $s$. Sales at positive stock reveal the binary demand. Histories can be generated by taking one new independent observation on each such date and none when stock is zero. We show, under either hypothesis and for each fixed $g$,
$$
 \max_{s\le T}(K_s-c_g s)^+=o_{\mathbb P}(T). \tag{L6}
$$

Partition time into disjoint groups of $g+1$ dates. In each group the first $g$ demands are all zero with probability $(1-r)^g$, independently across groups. On that event, if every arrival in the group is positive, total arrivals are at least $(g+1)/g$. The last date therefore has $H_t\ge1/g$. Since $\mathbb E\sum H_t=O(T/\sqrt N)$, the number of exceptions with this overflow is $o_{\mathbb P}(T)$. The maximal inequality for centered independent partial sums gives, simultaneously over all prefixes of size $s$, at least $(1-r)^g s/(g+1)-o_{\mathbb P}(T)$ zero arrivals.

For $t\ge1$ the event $q_t=0$ is decided before $D_{t-1}$ by the positive lead. The prefix sums of $\mathbf1_{\{q_t=0\}}(D_{t-1}-r)$ form a bounded-increment martingale. Their absolute maximum is $O_{\mathbb P}(\sqrt T)$ by the second-moment maximal inequality. A zero arrival following a unit demand implies zero stock unless $H_{t-1}>0$, which on this grid requires $H_{t-1}\ge1/g$. These exceptions again number $o_{\mathbb P}(T)$. Combining the counts proves (L6).

For any fixed $\varepsilon>0$, a tester can simulate the observable history up to $s$ with
$$
 n+\min(s,\lceil c_gs+\varepsilon T\rceil)
$$
observations, returning a default answer on exhaustion. By (L6) the error relative to the untruncated simulator is $o(1)$ uniformly at block starts under both hypotheses. Use this count in Section 2, pass to the limit and then let $\varepsilon\downarrow0$. This gives $AJ(c_g)$. If $\kappa<1$, evaluating at any maximizer of $J(1)$ gives strict improvement of the lower bound because that maximizer is positive and $c_g<1$. Any grid sequence failing to diverge contains a constant subsequence.

## 4. Policies attaining the full-information constant

With all demands observed, use the same blocks as above. At start $s$ use the unit base-stock policy for the entire block if
$$
 \sum_{i=1}^{n+s}(D_i^{\rm obs}-\alpha)>0
$$
over the concatenated observations to date, and order zero otherwise. Fairly randomize on exact equality. Position never exceeds one. Conditional on history, an active block has expected average $Y$ equal to $\beta+O_L(m^{-1}+N^{-1/2})$, by the equalities in (L3) inside the block. In an inactive block expected total sales are at most one by conservation, hence total expected $Y$ at most $1/r$.

For any sequence $x_N\to x$ in the local family and block starts $s/T\to u>0$, the sign rule has limiting probability of choosing the wrong side
$\Phi(-|x|\sqrt{\kappa+(1-\kappa)u})$ when $x\ne0$. This follows by the binomial central limit theorem. The first vanishing fraction of time contributes a vanishing error, and for $x=0$ the scaled regret vanishes regardless of the decision. Bounded convergence of the block sums and (L4) give the upper bound uniformly, by compactness. If $\kappa=1$, deciding once from the initial observations alone gives the same bound on every grid.

**Recovering the signal with small orders.** Suppose $g\to\infty$. For large $g$ let $R=\lfloor\sqrt g\rfloor>L$ and split the unit of position into a main part $1-R/g$ and a reserve of $R/g$. Operate the main part by the preceding block rule scaled by $1-R/g$. In the reserve, order $1/g$ whenever its position before ordering is below $R/g$, and zero otherwise. Total stock never exceeds one. At any unit demand all current stock vanishes, so sales and inventory suffice to update each part, even when both are empty.

If the reserve has no stock at $t\ge L$, its arrival at $t$ must be zero. Its position just before ordering at $t-L$ was therefore full. At that earlier date at least $(R-L+1)/g$ was on hand since at most $L-1$ pending arrivals of size $1/g$ were counted. This requires at least $R-L$ preceding consecutive zeros. If there are too few preceding dates the event is impossible, since the reserve starts empty. Hence the expected fraction of dates missing a demand observation is at most
$$
 L/T+(1-r)^{R-L}=o(1).
$$
In the sign test replace missing demands by $\alpha$. For the normalized sum divided by $\sqrt N$, the change from omitted centered terms $D_t-r$ vanishes in mean square by martingale orthogonality because stock is known before demand. The omitted drift terms have expected absolute contribution at most $\sigma K$ times the expected missing fraction. This proves the same sign limit at each positive time fraction. The reserve changes the average $Y$ relative to the unit-scale main decisions by at most $R/g=o(1)$, and $H$ remains zero. Formula (L4) proves the claimed upper bound, with no rate restriction tying $g$ to $N$. Real orders can use any such sequence of grids. $\square$

## Reading the result

The benefit comes from seeing **whether** a request occurred. It does not estimate the size of censored nonbinary requests. The fixed-grid lower bound uses both positive lead time and the fact that excess stock, if present, is at least one grid unit. There is no conclusion for zero lead, a minimum order with arbitrary fractional remainders, a moving lead time, or a fixed cost per order. The [calculation notes](GRID_CHECKS.md) test finite cases, and the [literature screen](GRID_SOURCES.md) distinguishes this local result from global regret guarantees.
