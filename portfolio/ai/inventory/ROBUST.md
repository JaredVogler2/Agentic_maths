# Sharp forecast sensitivity after optimizing the policy

A forecast can affect both the order placed at a given state and the policy selected in the first place. We study two benchmarks in the [lost-sales model](paper.md). One optimizes the target of a projected inventory level (PIL) policy. The other optimizes over **all nonanticipating orders**. Both values obey the sharp direction-dependent bound of [Theorem 15](FORECAST.md). We also obtain a sharper measure of forecast error, a policy for the unrestricted benchmark that carries its guarantee into service and a simple test for when serving all demand is optimal.

[Learning from a finite sample](LEARNING.md) gives an algorithm on a finite grid. [An exact minimax problem](MINIMAX.md) treats demand that can depend on history. In a two-period example a single policy costs at most $9/10$ against every allowed process. Every fixed PIL target, even with the freedom to choose a different independent-demand forecast, costs at least $9/10+1/170$ against one common member of that class. These are mathematical examples. No retail data are used.

## Model and statements

The lead is an integer $L\ge1$. Put $N=L+1$ and $\Lambda=p+hN$ for positive holding and lost-unit costs $h,p$. An order placed at $t$ arrives at $t+L$. The controller acts before observing the demand at $t$. The system starts empty. The pre-demand state $s=(x,v_1,\ldots,v_{L-1})$ gives current available stock $x$ and the next scheduled receipts. After ordering $z\ge0$ and observing $d\ge0$ the cost and successor are
$$
 g(x,d)=h(x-d)^++p(d-x)^+,\qquad
 T_d(s,z)=\big((x-d)^++v_1,v_2,\ldots,v_{L-1},z\big).
$$
At $L=1$ the successor is $(x-d)^++z$. Costs are limsup expected time averages. Orders are real, with no setup or purchase cost. The basic model has no capacity limit. The unrestricted benchmark permits independent private randomization and full past demand observations. The policies constructed below need only stock, scheduled orders and sales in service.

For an independent identically distributed demand law $P$ on $[0,\infty)$ of finite mean $\mu_P$, write $O(P)$ for the unrestricted infimum. Write $V(P)=\min_{u\ge0} C_P(u)$ for the optimal fixed target with correct forecasts. Here $C_P(u)$ is the cost of ordering $u-F_P(s)$, where $F_P$ is expected carry after the next $L$ demands before the new order arrives. The [state inequalities](POSITION.md) give nonnegative orders on every nonnegative demand path and attainment of the minimum. For the point mass at zero, target zero suffices.

Given a second such law $Q$, let
$$
 \begin{aligned}
 \Delta&=\mu_P-\mu_Q,\\
 D(y)&=\mathbb E_P(y-X)^+-\mathbb E_Q(y-Y)^+,\\
 m_*&=\inf_{y\ge0}D(y),\qquad M_*=\sup_{y\ge0}D(y),\qquad
 \omega(P,Q)=M_*-m_* .
 \end{aligned}
$$
We take $X\sim P$ and $Y\sim Q$. In particular $m_*\le0\le M_*$. Write
$$
 I(P,Q)=[\,p\Delta+\Lambda m_*,\ p\Delta+\Lambda M_*\,].
$$

**Theorem A.** Both optimized values satisfy
$$
 V(P)-V(Q)\in I(P,Q),\qquad O(P)-O(Q)\in I(P,Q). \tag{A1}
$$
For each $Q$ there is a deterministic stationary policy $\pi_Q$ optimal for $O(Q)$ such that, simultaneously for every $P$,
$$
 C_P(\pi_Q)-O(Q)\in I(P,Q). \tag{A2}
$$
For every fixed PIL target $u$, its cost with forecast $Q$ satisfies
$$
 C_{P\mid Q}(u)-C_Q(u)\in I(P,Q). \tag{A3}
$$
The unrestricted comparisons for $O$ and $\pi_Q$ also hold with the same fixed post-order inventory-position cap $\sum_j s_j+z\le C$ under both laws, for any $0<C<\infty$. In that case unrestricted means all policies respecting the cap. The PIL comparisons assume no binding external cap. The two deployment statements include the liminf expected average. Equation (A2) selects a policy. It makes no promise for arbitrary modifications of an optimizer at states that its own model never visits.

If $C_Q(u_Q)\le V(Q)+\eta$, subtracting the corresponding endpoints gives
$$
 \begin{aligned}
 0\le C_P(\pi_Q)-O(P)&\le \Lambda\omega(P,Q),\\
 C_{P\mid Q}(u_Q)-V(P)&\le \eta+\Lambda\omega(P,Q).
 \end{aligned}\tag{A4}
$$
The second comparison need not be nonnegative. The policy on its left uses a different forecast from those in its benchmark.

By integration $D(y)=\int_0^y(F_X(t)-F_Y(t))\,dt$, where $F_X,F_Y$ are distribution functions. Thus $\omega(P,Q)\le W_1(P,Q)$. More specifically, write $a=\mathbb E(X-Y)^+$ and $b=\mathbb E(Y-X)^+$ in the increasing quantile coupling. The negative and positive variations of $D$ are $a,b$, and $\Delta=a-b$. Consequently
$$
 I(P,Q)\subseteq[-hNa-pb,\ pa+hNb]. \tag{A5}
$$
The coefficients in (A5) are sharp for the two values and the two deployment statements, even at nominal optima. The absolute Lipschitz constant for each optimized value is $\max(p,hN)$. We do not assert sharpness of the excess-cost constants in (A4).

For (A4) the coefficient of $W_1$ improves from $(h+p)(L+1)$ in (F5) to $p+h(L+1)$. The use of the range can be more important. If $P$ has masses $1/4,1/2,1/4$ at $0,2,4$ and $Q$ has equal masses at $1,3$, then $W_1=1$ but $\omega=1/4$. If $P$ is smaller in convex order than $Q$, their means are equal and $M_*=0$. In that case the cost in service of either policy in (A2) or (A3) cannot exceed its own nominal cost. The corresponding ordering of unrestricted optimal values is already known from [Zipkin](https://doi.org/10.1287/opre.1070.0482).

## A common comparison

A convex nonincreasing function $k$ on $[0,\infty)$ with Lipschitz constant $c$ that is constant for large arguments satisfies
$$
 c m_*\le\mathbb E_P k(X)-\mathbb E_Q k(Y)\le c M_* . \tag{A6}
$$
Indeed $k$ is a constant plus a nonnegative mixture of the hinges $(y-d)^+$ in its argument $d$. The total mass of the mixture is at most $c$. One can take the increments of the right derivative as the mixing measure, or first interpolate linearly on successively finer grids. Every use of (A6) below has a finite flat tail at a fixed state.

## Projection policies

In (F2) replace one demand at a time, keeping the forecast rule $Q$ throughout. For a fixed prefix and fixed later demands, the sum of subsequent forecasts is convex, nonincreasing and 1-Lipschitz in the replaced demand. The first coordinate of the next state is a constant plus $(x-d)^+$, and (P1) gives convexity, monotonicity and the unit coordinate bound for the continuation. The function is constant when $d\ge x$. Therefore (A6) replaces the endpoints $-a,b$ in (F2) by $m_*,M_*$. Similarly terminal carry with $L$ demands and fixed scheduled arrivals is a maximum of zero and affine suffix excesses. It has the same properties in each demand. In particular
$$
 Lm_*\le F_P(s)-F_Q(s)\le LM_* . \tag{A7}
$$
Substitution in (F4) proves (A3).

For the optimized value, compare a target $u$ under $Q$ with the **shifted target** $u+LM_*$ under $P$. On a common actual demand path, change the forecast rule and target one placement at a time, from the beginning forward. At a changed placement the difference of forecasts is $e=F_P(s)-F_Q(s)\le LM_*$. The order increases by $LM_*-e\ge0$. Both continuations still use the old model and target. By the signed state bound in (P1), the resulting increase in their entire remaining sum of forecasts is at most $LM_*-e$. Thus the direct change plus all later changes are at most $LM_*$ per replacement. Signed continuations here are only a comparison device.

Apply this comparison on actual $P$ paths. Changing the actual paths with the $Q$ rule fixed adds at most $M_*$ per placement in expectation. Passing to the limits in (P4) gives
$$
 H_P(u+LM_*)-H_Q(u)\le NM_* .
$$
Here $H$ is limiting mean carry at the indicated target under correct modeling. The cost formula in (P4) now gives
$$
 C_P(u+LM_*)-C_Q(u)
 \le p(\Delta-LM_*)+(h+p)NM_*=p\Delta+\Lambda M_* .
$$
Minimize in $u$, then interchange $P,Q$ to obtain (A1) for $V$. This target adjustment uses the unknown true law to compare two optimal values. It is unnecessary in the deployed rule.

## Unrestricted policies

The key is a bias function whose slope in current stock lies in $[-p,hL]$ uniformly over states. We give the construction to make explicit the roles of positive lead time, nonnegative actual orders and decisions at off-model states. [Yuan, Section 4.3 and Appendix EC.3.2](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7475899) already proves Wasserstein transfer and learning guarantees for bounded independent demand with a positive lower mean bound and a finite stock-position limit. That proof withholds nonnegative orders until an initial stock discrepancy clears. Here a signed auxiliary problem lets us repay the difference on a prescribed date. The resulting bias need only certify the chosen policy from empty. In particular we do not assert the same state slopes for the physical optimum at arbitrary initial states. The cumulative coordinates, lattice inequalities and vanishing discount method build on established lost-sales inventory theory. See the [source discussion](ROBUST_SOURCES.md).

### A signed comparison

Temporarily let states and new orders be signed. If a position cap $C$ is specified, retain $\sum_j s_j+z\le C$ even for signed inputs. Use exactly $g,T$ above even at negative stock. This is an auxiliary optimization problem. A negative arrival can create a penalty in its own right.

For discount $0<\beta<1$ let $V_n$ be its minimum expected discounted cost over $n$ dates under $Q$, starting with $V_0=0$. For $c\ge0$ and coordinate $j=0,\ldots,L-1$ we have
$$
 -pc\le V_n(s+c e_j)-V_n(s)\le h(L-j)c . \tag{A8}
$$
For the lower bound, replay the orders of the larger system in the smaller one, using the same demands. Extra stock $c$ at date $j$ weakly increases each holding and reduces cumulative lost units by at most $c$. The same conclusion for discounted losses follows by summing the prefix inequalities with nonnegative weights.

For the upper bound, replay the smaller system's orders in the larger one, decreasing only the first order placed, by $c$. The extra $c$ at $j$ is thus repaid at $L$. Before repayment the residual stock difference is in $[0,c]$. If it equals $r$ just before repayment, the cumulative saving of lost units is $c-r$. Repayment leaves a deficit of $c-r$ in available stock. All subsequent excess lost units total at most that deficit, and all subsequent holdings are weakly smaller. Thus cumulative excess lost units are nonpositive at every prefix. The holding increase costs at most $hc$ per date from $j$ through $L-1$. Truncating the comparison at any horizon is valid. These path comparisons use only the positive-part formula and work with signed inputs.

Both replays preserve an optional position cap. Just after any order, position is cumulative receipts through its arrival minus all sales to date before current demand. Treat initial coordinates as the first $L$ receipts. Sales here mean demand minus lost units, even at signed states. In the first comparison the smaller system's cumulative receipts are lower by $c$ and its cumulative sales are lower by at most $c$. In the second comparison cumulative receipts are equal because repayment is already scheduled, and cumulative sales in the larger system are weakly higher. Thus a replay never has higher post-order position than the policy being replayed.

The finite-horizon Bellman minimizations are well defined. If the current order cannot arrive in time, it has no effect. Otherwise its own arrival cost is coercive in it, since the carry just before arrival is independent of that order and has finite mean. The continuation objectives are continuous by (A8), and measurable choices can be made using the least minimizer when coercive. Zero orders give a finite upper bound at zero state. The coordinate comparisons in (A8) extend a finite bound to every fixed signed start, uniformly in the finite horizon for fixed discount. Thus $V_n$ increases to a finite $V_\beta$. The limit solves the discounted Bellman equation. For a fixed initial state the coercive arrival bound confines the minimizers to a common compact interval once the order reaches the horizon. Take a convergent subsequence of these minimizers and use (A8) to replace the actions by their limit in the continuations, then monotone convergence. The reverse inequality follows by comparing with any fixed action.

### Directed sensitivity of an optimal order

Use cumulative coordinates $y,z_0,\ldots,z_{L-1}$ with differences $s=(z_0-y,z_1-z_0,\ldots,z_{L-1}-z_{L-2})$. Write $\bar V_n$ for $V_n$ in these coordinates. Introduce a post-order coordinate $z_L$, so the order is $z_L-z_{L-1}$. At fixed demand $d$, the Bellman expression before minimization is
$$
 h z_0+p(y+d)
 +\beta\bar V_n(r,z_1,\ldots,z_L)-(h+p)r,\qquad r=\min(z_0,y+d). \tag{A9}
$$
The last two terms together are nonincreasing in $r$ by (A8). Inductively the expression is convex and submodular in all its cumulative coordinates. Submodularity means $f(a\wedge b)+f(a\vee b)\le f(a)+f(b)$ for componentwise minima and maxima. To check the substitution, $r$ is concave, preserves the minimum of two vectors and takes their maximum to at least the larger of their two $r$ values. These facts and the monotonicity in $r$ give both assertions. Expectation and partial minimization preserve them, the latter by using the two minimizing last coordinates and their minimum and maximum. The optional constraint $z_L\le y+C$ is convex and preserved by both lattice operations. Begin at zero and pass to the discounted limit.

Let $a(y,z_0,\ldots,z_{L-1})$ be the least minimizing $z_L$ of the expected discounted expression. It is nondecreasing in each input. Indeed if two ordered inputs had strictly reversed least minimizers, the submodular inequality would also make the smaller action optimal at the smaller input. Adding a common constant to the inputs adds that constant to $a$ by translation invariance. Hence its increase between two inputs is at most the largest positive coordinate increase, counting zero as an option. Subtracting $z_{L-1}$ gives the signed order $\phi_\beta(s)$ and, with the suffix function $\sigma$ from (P1),
$$
 \phi_\beta(s')-\phi_\beta(s)\le \sigma(s-s'). \tag{A10}
$$
The map is continuous. Its discounted optimality follows by telescoping the Bellman equality and using nonnegative costs and the finite-horizon lower bounds.

A negative first order from zero is impossible, even with a position cap. Indeed, at a componentwise nonpositive state with order $z=\phi_\beta(s)\le0$, the next state is nonpositive and $\sigma(s-T_d(s,z))\le-z$. By (A10) the next order is again nonpositive. A negative first order would therefore generate only nonpositive receipts, increasing penalties strictly at its arrival compared with zero orders forever. At a nonnegative state let $z=\phi_\beta(s)\ge0$. Every suffix sum of $T_d(s,z)-s$ is at most $z$ for $d\ge0$, because it drops a nonnegative coordinate or the sale at the front. Equation (A10) gives $\phi_\beta(T_d(s,z))\ge0$. Thus this signed optimizer uses only nonnegative orders from empty, **on every nonnegative demand path**.

### Uniform stock bounds and a limiting policy

Write $S=\sum_j s_j$. An imposed position cap already bounds positions on all paths from empty. Without one, for all sufficiently large $\beta$ there is a common finite bound $B_Q$ on $S+\phi_\beta(s)$ at nonnegative states with $\phi_\beta(s)>0$. For a law supported on $[0,B]$ take $B_Q=NB$. If the post-order sum exceeded this number, a small positive part of the order could be deferred one period. Even after $N$ maximum demands this much would still be left at the end of its original arrival date. Deferral saves holding cost there and preserves all later stocks. This also respects any larger imposed cap because the deferred amount simply rejoins the next order.

For an arbitrary finite mean, take an integer $k>4p/h$, require $\beta^k\ge1/2$, and put $B_Q=2(L+k)\mu_Q$. The next $L+k$ demands sum to at most $B_Q$ with probability at least $1/2$, including the case $\mu_Q=0$. If the bound were violated, decrease the order by $c>0$ small enough to leave at least $B_Q$ in post-order position. Replay all later original orders. They are nonnegative by (A10). On the stated event the decrease saves $hc$ for $k$ dates starting at arrival. On all paths the excess lost units from arrival total at most $c$, and holding never increases. In arrival-date discounted units the expected saving is at least $(hk/4-p)c>0$, a contradiction.

Position never increases in a period with a zero order. Thus the bound holds along every path from empty. Normalize $b_\beta=V_\beta-V_\beta(0)$ and take a sequence $\beta\uparrow1$. By (A8), (A10), the action bound at zero and $0\le (1-\beta)V_\beta(0)\le p\mu_Q$, a subsequence converges to $b,\phi,\rho$, respectively, with the function limits uniform on compact sets. This is the usual compactness argument for equicontinuous functions on successively larger boxes. The bounds and pathwise feasibility persist. For bounded states and actions the next state is bounded independently of nonnegative demand. Passing to the limit gives
$$
 \rho+b(s)=\mathbb E_Q [g(x,Y)+b(T_Y(s,\phi(s)))]
 \le\mathbb E_Q[g(x,Y)+b(T_Y(s,z))]\qquad(z\text{ feasible}). \tag{A11}
$$
Here any real order is feasible unless an imposed cap requires $S+z\le C$. In particular the signed bias is convex and obeys (A8).

Under $Q$ the policy attains limiting expected average $\rho$ by telescoping on its bounded state set. No unrestricted policy starting empty can do better. For each discount its expected discounted cost is at least $V_\beta(0)$. A normalized discounted sum is a weighted average of the expected prefix averages, with weights $n(1-\beta)^2\beta^{n-1}$ for $n\ge1$. The weight of each fixed finite collection tends to zero. Hence limsup average cost is at least $\rho$. This proves $O(Q)=\rho$ and defines the selected $\pi_Q=\phi$ on the states reached from empty. It may be clipped at zero for other physical initial states without changing any assertions from empty.

### Why stationarity matters

The preceding feasibility proof uses the **same** order function at consecutive dates. Signed and physical optima need not agree on a finite horizon. At $L=2$, $h=1$, $p=11$, with demands $0,2,3$ of probabilities $1/2,1/4,1/4$, the nine-date undiscounted minima from empty are
$$
 \text{signed }52989/1024,\qquad \text{physical }52991/1024 .
$$
The signed optimum is lower by $1/512$. Along four initial zero demands a least optimal signed recursion places $3,2,1,1$, reaches $(6,1)$ with five dates left and orders $-1$. The auxiliary order at that date is strictly better for the signed problem than zero. These values use no imposed position cap.

Here is a finite verification procedure. At each state compute $\ell,r$, the minimum and maximum carry just before the new order arrives, by running two demands of three or two demands of zero. When the order arrives within the horizon, enumerate integers from $-r$ to $3-\ell$ for the signed recursion and from zero to $\max(0,3-\ell)$ for the physical recursion. A lower signed order can be raised to $-r$ while retaining zero carry at arrival and reducing penalties. Excess above the upper limit can be deferred by one period without changing any sales. Orders arriving outside the horizon may be set to zero. The [cumulative rounding argument](LEARNING.md) preserves expected costs on integer demand, even with signed orders, so real actions cannot improve either search. Recursively minimize the one-date cost plus the continuation expectation. The [exact checker](scripts/robust.py) performs these calculations. Thus the signed argument is a route to an average-cost certificate and a stationary discounted policy. It would give an incorrect answer if substituted directly for physical finite-horizon planning.

### Transporting the bias

For a fixed state and order write $s_z$ for the successor with zero residual stock after the current demand. With $w=(x-d)^+$,
$$
 g(x,d)+b(T_d(s,z))=p(d-x)+(p+h)w+b(s_z+w e_0).
$$
The last two terms together are convex nondecreasing in $w$, with slopes between $h$ and $\Lambda$, by (A8). As a function of $d$ they satisfy (A6) with constant $\Lambda$. Thus changing the law in the equality of (A11) changes its right side by an element of $I(P,Q)$ at every state. Telescope along $\pi_Q$ under $P$, using boundedness on every path, to obtain (A2). Optimality under $P$ and the reverse comparison under $Q$ give (A1) for $O$.

### Conditional demand errors

For a demand process with uniformly bounded first moments, let $P_t$ be its law at date $t$ given past demands. In the upper estimates for (A2) and (A3) one may replace $p\Delta+\Lambda M_*$ by the limsup average of the expectations of the corresponding upper endpoints for $P_t,Q$. Use the liminf average of the lower endpoints for the lower estimates. For (A2) simply condition the bias comparison at each date. For (A3) replace nominal draws from the start forward with the **actual prefix** followed by independent nominal draws in each hybrid. At the changed date (A6) applies given the prefix and independent suffix. The sum over each future $L$-period carry window uses the same argument, giving the sum of that window's expected $m_*$ or $M_*$. Each interior date occurs $L$ times. The finitely many boundary terms vanish after division by horizon. Marginal distributions alone do not suffice, as the Markov example in [the original forecast comparison](FORECAST.md) illustrates.

## A penalty threshold and exact sharpness examples

Here there is no external cap, or it permits position $Nm$. Suppose the demand law has finite upper endpoint $m>0$, mean $\mu$ and atom $r=\Pr(D=m)$, possibly zero. Define
$$
 T_N(r)=\sum_{j=1}^N(r^{-j}-1),\qquad T_N(0)=+\infty .
$$

**Theorem B.** The full-service cost $hN(m-\mu)$ equals the unrestricted optimum if and only if
$$
 p/h\ge T_N(r). \tag{A12}
$$
A base-stock rule ordering up to position $Nm$ has this average cost. The correctly forecast PIL target $u_0=m+L(m-\mu)$ also has this average cost for every $p>0$. When (A12) fails a slightly smaller base-stock position strictly improves on full service. We do not infer a necessary condition for optimality *within* the PIL family from that perturbation. The average lower bound is also related to selecting disjoint intervals in [Dai, Section 3.1](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7829962), as detailed in the [source discussion](ROBUST_SOURCES.md).

**Lower bound.** Let $q_i$ be the arrival at $i$, $J_i$ stock carried in before it and $\ell_i=(D_i-J_i-q_i)^+$. The first $L$ demands are necessarily lost. For $t\ge L$ put $a=\max(L,t-L)$ and $n=t-a+1$. All receipts through $t$ have already been chosen before demand $D_a$. Thus the shortage of planned stock relative to $n$ maximum demands,
$$
 \xi_t=nm-J_a-\sum_{i=a}^t q_i ,
$$
is independent of the demands from $a$ through $t$. Flow balance gives
$$
 J_{t+1}=\sum_{i=a}^t(m-D_i)-\xi_t+\sum_{i=a}^t\ell_i . \tag{A13}
$$
For $r>0$ condition this equality on all $n$ demands being $m$. In the conditional expectation of $\ell_{a+j-1}$, only the first $j$ of those demands matter. The expectation is
$$
 r^{-j}\mathbb E[\ell_{a+j-1}\mathbf 1_{\{D_a=\cdots=D_{a+j-1}=m\}}].
$$
Use nonnegative terminal stock to upper bound $\mathbb E\xi_t$ and substitute back into the unconditional identity. We obtain
$$
 \mathbb E J_{t+1}\ge n(m-\mu)-
 \sum_{j=1}^n(r^{-j}-1)\mathbb E\ell_{a+j-1}. \tag{A14}
$$
All expectations here are finite for a policy of finite expected cost on each finite horizon. A loss at $i\ge L$ occurs in at most $N$ windows, at dates $t=i,\ldots,i+L$. Its index $j$ in the window ending at $t$ is at most $N-(t-i)$. The total coefficient is therefore at most $T_N(r)$, including the shortened initial windows. The bound also applies relative to the loss date's weight in a discounted sum, since later weights are no larger.

Under (A12) a policy attaining the holding term $n(m-\mu)$ and zero lost units at every $t\ge L$ is optimal on every finite horizon and at every discount. Such a policy orders $m$ at each of the first $L$ placements and then orders up to position $Nm$. Indeed the first $N$ arrivals after startup are $m$, thereafter it replaces sales, and all demand from $L$ onward is filled. Equation (A13) has $\xi_t=0$ throughout those windows. The usual base-stock rule from the start also fills all demand after startup, with the same limiting expected average. For the PIL target $u_0$, compare with the constant law at $m$ and target $m$ in the shifted-target proof. Here $M_*=m-\mu$ and the resulting upper bound is $hN(m-\mu)$. The lower bound $C(u_0)\ge h(u_0-\mu)$ from (P4) agrees.

**Necessity.** Lower the base-stock position to $Nm-\delta$ with $0<\delta<m$. For $t\ge2L$, (A13) has $n=N$ and $\xi_t=\delta$. Write $K_t=\sum_{i=t-L}^t(m-D_i)$. Then
$$
 \ell_t=\left(\delta-K_t-\sum_{i=t-L}^{t-1}\ell_i\right)^+\le\delta.
$$
For $t\ge3L$ the preceding $L$ losses sum to at most $\delta$. If any is positive, apply the last display to the last positive one. Thus $J_{t+1}=0$ on the all-maximum event. For $r>0$ condition (A13) again on this event. Any positive $\ell_i$ in the window requires each of its own last $N$ demands to exceed $m-\delta$. Dropping the prefix indicators in the preceding conditional formula therefore yields, for $R=\sum_{j=1}^N r^{-j}$,
$$
 \delta\le\sum_{j=1}^N r^{-j}\mathbb E\ell_{t-N+j}
 \le \delta+R N\delta\,\Pr(m-\delta<D<m).
$$
The last error is $o(\delta)$ uniformly in $t$ for fixed $N,r$. After averaging, the limsup mean loss is $\delta/R+o(\delta)$. By (A13) the change in cost from full service is
$$
 \delta\big[(p+hN)/R-h\big]+o(\delta).
$$
It is strictly negative if (A12) fails. For $r=0$, $\mathbb E\ell_t\le\delta\Pr(D>m-\delta)=o(\delta)$ after startup, which gives the same strict improvement for finite $p$. This proves necessity. If there is a positive gap below the top atom, the error for small $\delta$ is zero. At equality in (A12) a whole interval of base-stock positions then ties for the optimum.

**Sharpness.** Fix $m>c>0$, choosing $Nm$ below the cap if one is imposed, and start with the nominal law $\delta_m$. Insert probability $\epsilon>0$ of demand $m+c$, keeping the rest at $m$. When $\epsilon<h/(p+h)$, serving $m$ at every date after startup minimizes the expected one-date cost over all available stocks. Ordering $m$ each date attains that bound, also as a correctly modeled PIL at target $m$. Both optimized values have increased by exactly $p\epsilon c$.

Instead insert probability $\epsilon$ of demand $m-c$. For small enough positive $\epsilon$, $T_N(1-\epsilon)<p/h$. Theorem B gives the increase $hN\epsilon c$ for both optimized values. In each example $W_1=\epsilon c$. The optimized lower bounds follow by swapping the laws. The deployed upper bounds are attained too, since the true unrestricted optimum already equals the upper endpoint above zero nominal cost.

For the deployed lower bounds take the two perturbed laws as forecasts with constant actual demand $m$. The selected adaptive rule costs zero in either case. In the rare high case every discounted optimum from empty must attain the strict one-date minimum after startup. In the rare low case strict (A12) forces zero losses after startup and equality in (A14) at each such date for a discounted optimum. In particular terminal carry is zero on each all-maximum window. Every finite constant-$m$ prefix has positive probability in the corresponding nominal model. The discounted optimal trajectories therefore have stock $m$ before demand at every date from $L$ on along this path. The same holds in the selected limit by continuity.

For PIL the rare high case again orders $m$ throughout. In the rare low case use $u_0$. Under constant actual demand $m$, the state with every coordinate $m$ is fixed and orders $m$. By (P1) cumulative orders from empty are at least those from this fixed state. Thus cumulative losses are bounded by $Lm$ plus bounded terminal stock. Also $S+q_{t+L}\le u_0+L\mu=Nm$ at every placement by the lower bound on the forecast. Applying (A13) with actual demands all $m$ gives $J_{t+1}\le\sum_{i=t-L}^t\ell_i$ after startup. Mean holding and lost units both vanish. This attains the other endpoints in (A5).

## Verification and scope

The [exact tests](scripts/robust.py) and [record](evidence/robust.json) check the signed comparisons, shifted targets, the threshold and extremal cases on small rational inputs. The bounds are distributional, with no assumption about a learned model's architecture. Moving targets, disposal, caps on individual order quantities, quantity discounts and lead-time randomness would alter the arguments. The two directions of sharpness concern forecast and optimal-value differences. They do not establish a minimax statistical rate.

