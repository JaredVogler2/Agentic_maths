# When a finer order grid stops helping for a while

A retailer orders in multiples of $1/g$ and sees only sales. With integer-valued demand, any increase in the integer $g$ can be used without raising expected cost, even when the new grid does not contain the old one. Yet changing from sevenths of a unit to twenty-ninths can provide **exactly zero** benefit in a six-period problem. At thirtieths, the cost of imperfect information starts falling again. We give the exact solution for every grid and show why real quantities may have an infimum but no optimal policy.

## 1. A rounding principle with sales feedback

Use the start, timing and pipeline in [the local analysis](GRID.md), now on any finite horizon $T$. Let demand take nonnegative integer values. It may follow any exogenous joint distribution. There is no disposal, fixed charge or capacity limit. Use holding cost one and penalty $p>0$ per lost unit. A policy can use independent randomization and observes the exact quantity sold each period.

**Theorem 23.** For integers $1\le g\le h$, any policy ordering in multiples of $1/g$ can be implemented on the $1/h$ grid with the same expected cost **on every fixed demand path**, averaging over the policy and a new random seed. With all demands observed, even a real-order policy has such an implementation on the integer grid. With sales alone, any real-order policy can be implemented on the $1/h$ grid with an increase in expected cost per period bounded above by
$$
 \frac{(T-L)^+((T-L)^++1)}{2hT}.
$$
In particular minimax regret against a common known-law oracle is nonincreasing in $g$ and converges to the real-order infimum whenever the risks are finite. For independent demands, the optimal known-law expected cost is the same on all grids even with only sales observed. With a known independent law, past unmet demand has no control value because the next stock is obtained from arrivals and sales and future demands are independent of past outcomes.

*Proof.* Run a virtual copy of the original policy. Write $Q_t$ for its cumulative arrivals up to $t$, with $Q_{-1}=0$. Keep one independent $\xi$ uniform on $[0,1)$ throughout. Round $Q_t$ to
$$
 \widehat Q_t=h^{-1}\lfloor h Q_t+\xi\rfloor .
$$
Implement differences of the rounded totals. They are nonnegative and are known when the corresponding orders have to be placed, since order and arrival sequences are in the same order. Stock satisfies
$$
 W_t=Q_t-\min_{0\le k\le t}\left(Q_{k-1}+\sum_{i=k}^{t-1}D_i\right).
$$
Rounding commutes with this minimum and the integer shifts. Therefore $\widehat W_t$ is the difference of rounded versions of $Q_t$ and $Q_t-W_t$. It is on one of the two nearest bracketing grid points and has conditional mean $W_t$ for a fixed virtual path. The one-period charge is affine between those points, since demand is an integer. This gives equality of expected costs if the original policy can be simulated.

With full observation this is immediate. With sales only and the original grid $1/g$, integer stock is unchanged. If $j<W_t<j+1$ for an integer $j$, then $W_t\ge j+1/g$, so $\widehat W_t\ge j+1/h$. Integer demands up to $j$ are seen exactly. Any larger demand produces a sale strictly above $j$, which determines the original sale $W_t$. The original record can thus be reconstructed by induction for every path and seed. In particular the virtual path does not depend on $\xi$.

For a real-order original policy with sales feedback, add an extra $1/h$ to **each** rounded order arriving before the horizon ends. The physical stock from date $L$ onward is at least $\widehat W_t+1/h$ and at most $\widehat W_t+(t-L+1)/h$ by monotonicity and the unit Lipschitz constant of carry. Thus it exceeds $\lfloor W_t\rfloor$ and again reveals the original sale. Before $L$ the sale is identically zero. The extra stock can increase cost by at most its own amount. Summation gives the stated bound. $\square$

For binary demands consider also a **delayed observation** experiment. The first $L$ demands are hidden and every later demand is revealed. Its integer-order optimum equals the real-order sales-only infimum for minimax cost or regret against a common known-law oracle. Indeed no policy starting empty sees the first $L$ demands through sales. Integer rounding works under delayed observation since the missing initial demands cannot affect stock. Conversely a delayed-observation policy can be reproduced with arbitrary precision by adding $1/h$ to each order, since every post-startup sale then reveals whether demand occurred. This distinction at startup matters at short horizons.

## 2. A six-period decision with a plateau

Take $T=6$, $L=1$, $p=1$, no initial training data and independent demand with unknown unit probability either $1/3$ or $2/3$. Each order is placed before the current demand. Write $V_g$ for the smallest worst-case regret **per period** with sales observations and orders in multiples of $1/g$. The known-law costs are $1/3$ and $707/1458$. For the latter use (L3) of [Theorem 21](GRID.md). The finite-horizon optimality condition holds, and the unit base-stock rule has $\sum y_t=265/81$.

**Theorem 24.** The exact values for the first six grids are
$$
 \begin{aligned}
 V_1&=13327/140697,& V_2&=90895/1008936,& V_3&=108385/1271376,\\
 V_4&=479/5832,& V_5&=235/2916,& V_6&=58/729 .
 \end{aligned}
$$
For every integer $g\ge7$,
$$
 V_g=\frac{38041+\min\{186,5565/g\}}{484056}. \tag{G1}
$$
The real-order infimum $38041/484056$ is **not attained**, even allowing randomization. The integer-order regret is about 20.53% above this infimum. This percentage concerns regret, not total holding and lost-sales cost. The example was identified by exploring small decision problems.

### Explicit strategies for the upper bounds

Let $w$ denote a random initial order, independent of demand. In the descriptions below orders occur at dates $0,2,4$ for delivery at $1,3,5$. All others are zero. Use a mixture of the two indicated choices of $w$ to give the stated mean.

- For $7\le g\le29$, use $w\in\{1/g,1\}$ with mean $49/332$. At date two order $D_1$. At date four order $D_3$ if $D_1=1$, and $D_2$ otherwise.
- For $g\ge30$, put $\delta=1/g$. Use $w\in\{\delta,1-\delta\}$ with mean $(67-153\delta)/332$. At date two order one if $D_1=1$, and $\delta$ otherwise. At date four order one precisely if $D_3=1$ and at least one of $D_1,D_2$ is one.

Both rules are implementable from sales. Demand at date one is observed. When $D_1=0$ stock remains positive at date two, and when $D_1=1$ the second demand is unnecessary. Date three always has stock for the finer rule and has stock whenever needed for the first. Neither policy exceeds unit stock.

Write $b=1-r$, $m=\mathbb E w$. By summing the six expected stocks, the two rules respectively have total expected exposure
$$
 \begin{aligned}
 Y_{\rm first}&=m(1+b+b^2+b^3+b^4)+r(2+b+b^2),\\
 Y_{\rm fine}&=m(1+b+b^2+b^3+b^4)+r(2+b)+\delta(b+b^2+b^3).
 \end{aligned}
$$
For instance date three in the finer rule has mean $r+b\delta+b^2m$, date four has $b$ times that value, and date five has $b$ times the fourth date's mean plus $r(1-b^2)$. At $r=1/3$ regret is $Y/18$, and at $r=2/3$ it is $(265/81-Y)/18$. The two expressions agree at the stated means and give (G1).

### Three Bayes checks

Give the higher demand probability prior weight $211/332$. Any Bayes regret under this prior is a lower bound for the worst-case regret of the same policy. The following are minimum Bayes regrets from finite backward recursion.

| Feedback | Order grid | Minimum Bayes regret |
|:---|:---|---:|
| Delayed observation | integer | $38041/484056$ |
| Sales | $1/29$ | $38227/484056$ |
| Sales | $1/30$ | $76453/968112$ |

Here is a precise specification of the check. In grid units, at date $t$ let current stock be $i$, and let $a,b$ be unnormalized likelihood weights for the lower and higher laws. Initialize them at $121,211$. Let $C_6=0$ and write
$$
 I_t(i,a,b)=3^{5-t}\big[(2a+b)i+(a+2b)|i-g|\big].
$$
If demand is observed, $C_t(i,a,b)$ equals $I_t$ plus the minimum over integer orders $0\le j\le(5-t)g$ of
$$
 C_{t+1}(i+j,2a,b)+C_{t+1}((i-g)^++j,a,2b).
$$
If demand is hidden, necessarily $i=0$, use $I_t$ plus $\min_j 3 C_{t+1}(j,a,b)$ instead. This follows by clearing denominators of the two Bernoulli laws. Quantities above the order cap can never be needed, since the capped order alone covers every remaining demand from arrival onward and reveals all of them. Divide $C_0(0,121,211)$ by $332\cdot6g\cdot3^6$ and subtract the weighted known-law costs.

By Theorem 23 the row for grid 29 gives the plateau lower bound all the way back to 7. For finer grids a little more than monotonicity is needed.

### Why two endpoint calculations cover every finer grid

Fix a deterministic sales policy on grid $\delta=1/g$ with $0<\delta\le1/30$. We may bound each order by the remaining demand count as in the recursion. The policy can be represented by a finite decision tree. In each path, record whether stock is zero, lies in $[\delta,1]$, or is at least one. Fix one category on boundary ties. The positive categories reveal binary demand and zero does not. When changing the policy, keep the same tree of observed binary events and the same stock categories. A new policy can remember its location in this tree and need not use the precise sale amounts of the original policy.

Use as variables the cumulative orders placed through each decision node at dates zero through four. Date zero's demand is hidden. Thus there are at most $1+1+2+4+8=16$ variables and a fixed zero root. Each order cap and monotonicity condition is a difference constraint between adjacent variables. On each path, stock is a difference of two variables plus an integer, since the categories specify whether a unit demand empties stock or subtracts one. This follows also by resetting the cumulative baseline to the current total when stock is emptied. Every category condition is therefore a difference constraint with right side an integer plus $0$, $\delta$ or $-\delta$ relative to that integer. The tree fixes each path's probability and makes the expected charge affine in the variables. The feasible polytope is bounded.

At a vertex choose independent tight constraints. The corresponding edges, counting the fixed root, form a spanning tree. A cycle would be dependent, and disconnected components away from the root would allow a free translation. Solving along this tree gives integer-affine coordinates in $\delta$. Each remaining slack is an integer plus an integer multiple of $\delta$, with coefficient of magnitude at most 17 by the tree path and the extra edge. Thus a vertex basis feasible at any one $0<\delta\le1/30$ remains feasible all the way to **both** endpoints $0$ and $1/30$. A nonzero integer intercept cannot change sign over this interval, and a zero intercept cannot change sign on its positive part.

At zero, a formerly positive state may be empty. The delayed-observation experiment can still execute the recorded decisions, ignoring unwanted observations. At $1/30$ every formerly positive state remains positive and the coordinates are on grid 30. Hence the prior-weighted regret at any vertex is bounded below by the linear interpolation of the first and third Bayes rows, namely $(38041+5565\delta)/484056$. This applies to every feasible point by affinity, then to randomized rules by averaging over their independent seeds. It proves the desired lower bound.

### Real-order nonattainment and the first six grids

Every deterministic real-order policy has finitely many nodes. If any stock is positive there is therefore a smallest positive stock on that tree. Choose a sufficiently fine grid so this stock is at least one grid unit. The common rounding argument in Theorem 23 then preserves the sales record needed for simulation and the expected cost on every path, even if the original stock is off grid. With no positive stock the same conclusion holds trivially. Consequently the minimum Bayes value at zero is strictly smaller than the Bayes regret of **each** deterministic real rule by the strictly positive lower bound for every sufficiently fine grid. A positive gap almost surely also has positive expectation, so randomization cannot attain the infimum. The explicit fine rules approach it.

For grids one through six, the two conditional risks of every deterministic policy give a line in the prior weight. Minimize the weighted total by the same recursion at the intersection of two candidate supporting lines of opposite slopes. If the minimum equals the intersection value, mixing the candidates to equate the two regrets attains the lower bound. Otherwise replace the candidate of the same slope sign as the new minimizer and repeat. A zero slope gives the solution directly. The [recorded certificate](evidence/grid_game.json) gives the supporting risks, mixtures and priors. The [first program](scripts/grid_game.py) finds these policies by propagating conditional costs. The [second program](scripts/grid_retest.py) recomputes all lower bounds using the scalar recursion above and tests the explicit rules on 3,072 weighted trajectories. $\square$

See [the related work](GRID_SOURCES.md), [long-horizon comparison](GRID.md) and [integer stopping experiment](STOPPING.md). The finite example and the asymptotic comparison use different demand families. The numerical values in the example are not estimates of the asymptotic constants.
