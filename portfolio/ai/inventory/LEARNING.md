# Learning against the unrestricted lost-sales optimum

The [sensitivity theorem](ROBUST.md) selects an optimal policy with control of its cost in service. A table fitted at integer stock levels is not automatically such a policy. In particular a solver need not do anything useful at states rarely visited under its fitted law. We give one finite algorithm and its guarantee on **real stocks and demands**.

Keep the timing, empty start and notation of [Theorem A](ROBUST.md). Assume true demand $P$ is independent over time, supported on $[0,B]$ with $B>0$. Training observations are independent of deployment. Demand need not have a density or positive mass at either endpoint. We compare with every nonanticipating policy allowing real orders, even those with full observations of past demand. This is an offline guarantee. The finite planning problem grows rapidly with lead time.

The statistical order in sample size and lead under bounded demand is already present in [Yuan, Theorem 6](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7475899). The aim here is a finite policy table with an explicit rule for real observations, signed sensitivity coefficients and no clearance-time or positive-mean assumption. See [related work](ROBUST_SOURCES.md).

## Algorithm

Choose an integer $K\ge1$, grid width $\delta=B/K$, a discount $0<\beta<1$ and a model $Q$ assigning **positive mass to each grid value** $0,\delta,\ldots,B$. Put $M=NB$ where $N=L+1$. Use the following discounted problem for training.

1. States are nonnegative grid vectors $s=(x,v_1,\ldots,v_{L-1})$ with coordinate sum $S\le M$. Actions are grid orders $z$ with $0\le z\le M-S$. Costs and transitions are $g,T$ in Theorem A.
2. Compute the optimal discounted value $v$ on these states. One option is to maximize $\sum_s v(s)$ subject to $v(s)\le\mathbb E_Q[g(x,Y)+\beta v(T_Y(s,z))]$ for each state and action. Discounted Bellman iteration shows that the optimal value vector is the componentwise largest feasible vector. At each state take the **least** action attaining equality, denoted by $q(s)$.
3. At a real state write $c_i=\sum_{j=0}^i s_j$ and $c_{-1}=0$. For $0\le a<1$ define
$$
 R_a(t)=\delta\lfloor t/\delta+a\rfloor,\qquad
 s^a_i=R_a(c_i)-R_a(c_{i-1}).
$$
Place the deterministic interpolated order
$$
 q^\circ(s)=\int_0^1 q(s^a)\,da . \tag{L1}
$$
Compute it by splitting the unit interval at the rounding changes of the $L$ cumulative coordinates. At most $L+1$ lookups suffice. No rounding is performed on actual stock, sales or demand. Because $\int s^a\,da=s$, the order lies in $[0,M-S]$.

The number of states is $\binom{NK+L}{L}$. Each has at most $NK+1$ actions and at most $K+1$ possible demands. The planning problem is a finite rational linear program for rational input. Its size is polynomial in $K$ for fixed $L$. Solving to a loose tolerance and treating nearly tied actions as exact would require separate error analysis.

## Guarantee

**Theorem C.** Write $O_T(P)$ for the minimum expected **total** cost over $T$ dates from empty, or its infimum. Put $G=(p+hL)NB$, $\Lambda=p+hN$. Then
$$
 \begin{aligned}
 C_P(q^\circ)-O(P)&\le \Lambda\omega(P,Q)+(1-\beta)G,\\
 \frac{\mathbb E_P\sum_{t=0}^{T-1}g(W_t,D_t)-O_T(P)}{T}
 &\le \Lambda\omega(P,Q)+(1-\beta+1/T)G .
 \end{aligned}\tag{L2}
$$
The expectation is conditional on the fitted model. These inequalities compare with the unrestricted optimal policy, including on the finite horizon. The second term on each right side accounts for discounting and, on the finite horizon, the two boundaries. There is no extra state-discretization term.

An imposed post-order position cap $C$ is also allowed when $\min(C,NB)$ is a grid multiple. Replace $M$ by $\min(C,NB)$ in the algorithm and use $G=(p+hL)M$. The state count becomes $\binom{M/\delta+L}{L}$. The comparison is then to all policies respecting the same cap.

For a data example, let $P_n$ be the empirical law of $n$ uncensored draws from $P$. Round each observation to the nearest grid point, breaking ties in a fixed way, then mix the resulting empirical law with weight $\lambda\in(0,1)$ on the discrete uniform distribution over the grid. For this model, with probability at least $1-\alpha$,
$$
 \omega(P,Q)\le W_1(P,Q)
 \le B\left(\sqrt{\frac{\log(2/\alpha)}{2n}}
                +\frac1{2K}+\lambda\right). \tag{L3}
$$
The [DKW inequality with Massart's constant](https://doi.org/10.1214/aop/1176990746) bounds the first term after integrating the distribution-function error. Rounding and mixing cost at most $\delta/2$ and $\lambda B$. Substitution in (L2) holds simultaneously for the choices of grid, mixing weight, discount and deployment horizon. For example take $K=\max(2,\lceil\sqrt n\rceil)$, $\lambda=1/K$ and $1-\beta=1/(NK)$. The infinite-horizon bound then scales as $(p+hN)B/\sqrt n$ at fixed confidence. We have not proved this dependence on lead or sample size is minimax optimal.

## Proof

### Why solving the finite grid is sufficient at the fitted law

Temporarily allow signed states and orders as in [the signed comparison](ROBUST.md). Let $V_\beta$ be that unrestricted discounted value for $Q$. It is convex, obeys (A8) and has a stationary optimizer that stays nonnegative and satisfies $S+z\le M$ on every path from empty.

Consider any real initial state and any signed real-order policy in the auxiliary model. Treat its initial state coordinates as the first $L$ receipts, with the first one including starting stock. Let $A_t$ be cumulative receipts and $Y_t$ cumulative sales through date $t$, with $Y_{-1}=0$. Even at signed states the algebra of the recursion gives
$$
 Y_t=\min(A_t,Y_{t-1}+D_t),\qquad
 J_{t+1}=A_t-Y_t,\qquad
 \ell_t=D_t-Y_t+Y_{t-1}.
$$
Here signed sales are only the difference $D_t-\ell_t$.

For a common offset $a$, replace all cumulative receipts by $R_a(A_t)$ and use their successive differences as receipts. Orders remain nonanticipating since the entire prefix of scheduled receipts is known when placing the last one. Since $D_t$ is on the grid, $R_a$ commutes with adding $D_t$ and with the minimum. Cumulative sales are therefore $R_a(Y_t)$. Averaging over the one offset preserves every holding and loss in expectation. The initial state in the rounded system is $s^a$. Applied to a signed optimizer, this proves $V_\beta(s)\ge\int V_\beta(s^a)\,da$. Convexity gives the reverse inequality, so
$$
 V_\beta(s)=\int_0^1 V_\beta(s^a)\,da . \tag{L4}
$$
On paths from empty, nonnegative orders stay nonnegative under this rounding. Also $A_{t+L}-Y_{t-1}\le M$ stays valid because $M$ is a grid multiple. Applying the comparison to the signed optimizer from empty yields a feasible randomized grid policy with the very same expected discounted cost. The finite grid optimum therefore equals the signed optimum at zero.

Take the stationary grid policy $q$ in the algorithm. The signed Bellman residual is nonnegative at every state and action. Under this policy its expected discounted sum from empty is zero, by the equality just proved and boundedness on the finite graph. Hence the signed Bellman equality holds for $q$ at every reachable grid state. Full support makes this true for **every finite string of grid demands**, including unusual ones.

### Why the real process stays among the certified states

Use cumulative grid coordinates $y\le z_0\le\cdots\le z_{L-1}\le y+M$ as in (A9). The post-order coordinate satisfies $z_{L-1}\le z_L\le y+M$. The grid value has the same lifted submodularity as in (A9). For clarity, the only directional estimate required in that proof is that lowering current stock by $c$ increases the value by at most $pc$. Replaying the larger system's orders in the smaller one respects the cap and proves this estimate on the grid. The cumulative feasibility constraints are closed under componentwise minima and maxima, including the post-order coordinate. So are the successor constraints. Thus the substitution of $\min(z_0,y+d)$ and partial minimization in (A9) preserve submodularity on this domain. Iterate from zero and pass to the discounted limit.

It follows that the least optimal post-order coordinate is nondecreasing in the input coordinates and increases by exactly one grid unit under a common shift by one grid unit. Consider the chain of rounded prefixes $R_a(c_0),\ldots,R_a(c_{L-1})$ as $a$ runs from zero to one. The corresponding post-order totals $R_a(S)+q(s^a)$ are nondecreasing and differ by at most one grid unit across the chain. To see the bound, dominate the larger cumulative input by shifting all coordinates of the smaller input, including the initial zero, by one unit. The totals have mean $S+q^\circ(s)$. A nondecreasing grid-valued function with this mean and range at most one grid unit agrees almost everywhere with $R_a(S+q^\circ(s))$.

For an actual $d\in[0,B]$, write $u=\min(x,d)$. The successor cumulative coordinates are $c_1-u,\ldots,c_{L-1}-u,S+q^\circ(s)-u$. For $a'=\{a+u/\delta\}$, with braces denoting fractional part,
$$
 R_{a'}(t-u)=R_a(t)-R_a(u),\qquad R_a(u)=\min(R_a(x),R_a(d)).
$$
The change of offset preserves uniform measure. Hence almost every rounded successor is precisely a successor of a rounded current state, under action $q(s^a)$ and grid demand $R_a(d)$. Starting from zero and inducting, almost every rounded vertex of every state encountered under $q^\circ$ is reachable in the certified grid graph.

The expected signed Bellman expression is jointly convex in state and order by (A9). Apply Jensen's inequality to the rounded states and their prescribed actions. By grid equality and (L4),
$$
 \mathbb E_Q[g(x,Y)+\beta V_\beta(T_Y(s,q^\circ(s)))]
 \le\int V_\beta(s^a)\,da=V_\beta(s)
$$
along every actual demand path. The opposite inequality holds by signed Bellman optimality. This is the reason for selecting the least tied action and using one common offset in interpolation.

### From discounted equality to service costs

Put $b=V_\beta-V_\beta(0)$ and $\rho_\beta=(1-\beta)V_\beta(0)$. On the capped nonnegative states,
$$
 -pM\le b(s)\le hLM
$$
by (A8). In the comparison (A6) replace the bias by $\beta b$. The slope bound $\Lambda$ still applies. The preceding equality on the fitted law therefore yields
$$
 \mathbb E_P[g+b(s')\mid s]-b(s)
 \le \rho_\beta+p\Delta+\Lambda M_*+(1-\beta)hLM ,
$$
where $M_*$ is the upper endpoint of the integrated distribution-function difference in [Theorem A](ROBUST.md). Apply the signed discounted Bellman inequality in the other direction to the average-optimal $Q$ policy in that theorem. It stays in the same cap and has expected average $O(Q)$, so telescoping gives $\rho_\beta\le O(Q)+(1-\beta)pM$. Summing from zero now yields
$$
 \mathbb E_P\sum_{t=0}^{T-1} g(W_t,D_t)
 \le T[O(Q)+p\Delta+\Lambda M_*+(1-\beta)G]+pM. \tag{L5}
$$
Subtract the lower value comparison in (A1) and take the long-run limit for the first assertion of (L2).

Finally an optimal finite-horizon comparison loses nothing by imposing the cap $M$ under $P$. Defer any excess over $M$ from the current order to the next, repeating at each placement. Before that order the position is at most $M$ by induction. At its arrival the deferred amount would still be left after demand, since there are only $N$ demands of size at most $B$ from placement through arrival. Deferral saves that holding and restores the same stock at the next arrival. This is a causal comparison, replaying the original orders from a virtual copy. It also works for a last receipt, with the deferred order beyond the horizon. If an imposed cap already gives $M$, no deferral is needed. Thus the average-cost Bellman inequality (A11) for $P$ gives $O_T(P)\ge T O(P)-hLM$ by telescoping. This and (L5) give the second assertion. $\square$

## An example where integration changes the certificate

Take $L=1$, $h=1$, $p=3$, $B=K=8$ and $\beta=9999/10000$. The true law $P$ puts probabilities $1/8,1/4,1/4,1/4,1/8$ at $0,2,4,6,8$. The fitted law $Q$ is a mixture with 99 percent weight on the uniform law on $1,3,5,7$ and one percent on the uniform law on all nine grid points. This is deliberately misspecified. Both means are four. The distribution functions alternate in order. Integrating them gives $\omega=1/8$ even though $W_1=179/180$.

The fitted policy first orders five. An average-optimal policy for $P$ first orders six. In long-run service under $P$ their costs are $100095/24959$ and $5921/1496$. Hence the observed excess in this constructed system is about $0.05249$. The guarantee (L2) bounds it by $0.6314$. Replacing $\omega$ by $W_1$ gives about $4.979$, larger than even the optimum. Thus the smaller certificate still leaves substantial slack.

The [replay](scripts/learning.py) solves the average-cost equations for each table separately, fixing the bias at zero stock to zero. Under $P$ it checks all alternative actions for the proposed optimum at each of 17 states. Capping position at 16 and using the cumulative rounding argument above shows that the comparison covers unrestricted real orders from empty.

## Exact checks and practical limits

The [finite checker](scripts/learning.py) and [record](evidence/learning.json) test grid optimality, ties, cumulative rounding, successor consistency and fractional-state deployment using rational arithmetic. They illustrate small systems. They do not time a production optimizer. The guarantee assumes independent training data, exact stock and pipeline information, real-valued orders, a fixed fitted law and a positive deterministic lead. It allows ordinary censored sales in deployment because (L1) only needs current state. It does not learn online from censored training data.

