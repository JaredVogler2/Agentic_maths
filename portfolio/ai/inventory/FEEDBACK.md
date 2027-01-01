# Exact local regret on every fixed order grid

Use the finite-horizon model of [Theorem 21](GRID.md). Demand is binary, the grid has $g$ ticks per unit, the delivery lead $L$ is positive, and the retailer observes sales. Hold both integers $g,L$ fixed while $T\to\infty$. Write $\alpha=1/(1+p)$, $\sigma^2=\alpha(1-\alpha)$, $\beta=1/(1+L\alpha)$ and $A=\sigma\beta/\alpha$. We take $N=n+T$, $n/N\to\kappa$ and $r=\alpha+\sigma x/\sqrt N$ for $|x|\le K$, with $K>0$ fixed.

We first describe the tradeoff between two quantities. One is how often a manager learns whether demand occurred. The other is how much stock the manager exposes to demand. For fractional orders, these differ. A finite set of balance equations captures their feasible averages. In the limiting experiment the manager chooses a pair of averages, receives a noisy observation determined by the first, and pays a loss determined by the second.

## 1. A finite calculation for any grid and lead

Count stock in ticks. A state $s=(w,u_1,\ldots,u_{L-1})$ records the stock before demand and the pending orders. For this calculation restrict the state sum to at most $g$. Choose a nonnegative integer order $q$ so that the position after ordering
$$
 P=w+\sum_i u_i+q
$$
is also at most $g$. Write $(a_1,\ldots,a_L)=(u_1,\ldots,u_{L-1},q)$. The successor after demand $D\in\{0,1\}$ is
$$
 T_D(s,q)=((1-D)w+a_1,a_2,\ldots,a_L).
$$
For $L=1$ the sole coordinate is $(1-D)w+q$. Denote the transition probabilities at demand probability $\alpha$ by $p_\alpha(s'|s,q)$.

Use nonnegative weights $m(s,q)$ restricted to these feasible pairs, with total mass one. Impose stationary balance
$$
 \sum_q m(s',q)=\sum_{s,q}m(s,q)p_\alpha(s'|s,q)
 \quad\text{for every }s'.
$$
Let $\mathcal F$ be the polygon, possibly a segment, of all resulting pairs
$$
 c=\Pr_m(w>0),\qquad z=\frac{\mathbb E_m w}{g\beta}.
 \tag{F1}
$$
Here $c$ is the fraction of dates with a demand reading. The normalized exposure $z$ also equals $\mathbb E_m P/g$. Indeed the mean order equals $\alpha\mathbb E_m w$ by flow balance, and each pending order has the same mean. In particular $0\le z\le1$ and $c/g\le\beta z\le c$. The polygon includes $(0,0)$ and $(\beta,1)$ by zero ordering and unit base-stock operation.

**Proposition 27a.** The sharp upper bound on the long-run observation fraction compatible with uniformly bounded scaled local regret is
$$
 C_{L,g}=\max_{(c,z)\in\mathcal F} c.
$$
More precisely, writing $K_s$ for the number of positive-stock dates before $s$, every such sequence of policies satisfies
$$
 \max_{s\le T}(K_s-C_{L,g}s)^+=o_{\mathbb P}(T)
$$
uniformly over the local family. A policy achieving $K_T/T\to C_{L,g}$ in probability is available without knowing $x$. Furthermore
$$
 C_{1,g}=\frac1{1+\alpha(1-\alpha)^{g-1}},\qquad
 C_{L,g}<C_{1,g}\quad(L>1).
 \tag{F2}
$$
At $g=1$ the polygon is precisely the segment from $(0,0)$ to $(\beta,1)$, giving $C_{L,1}=\beta$. The information bound strengthens the testing lower bound of Theorem 21 to $A J(C_{L,g})$.

Here and below the letter $P$ denotes a position **in ticks** in this calculation. In the original process orders need not respect a position bound.

## 2. An experiment with finitely many decisions

Fix an integer $d\ge1$. Receive one initial normal observation with mean $x\sqrt\kappa$ and variance one. For each stage $j=1,\ldots,d$, choose $(c_j,z_j)\in\mathcal F$ using the previous observations and independent randomization. Then receive a fresh normal observation of variance one with conditional mean
$$
 x\sqrt{(1-\kappa)c_j/d}.
$$
With $\bar z=d^{-1}\sum_j z_j$ define the minimax value
$$
 B_d=\inf_{\text{rules}}\sup_{|x|\le K}
 \{x^+-x\,\mathbb E_x\bar z\}.
$$
The mean-zero observations when $\kappa=0$ or $c_j=0$ only supply independent randomization.

**Theorem 27.** For every fixed positive lead and every fixed integer subdivision,
$$
 \lim\frac{\sqrt N\,V_{n,T}}{A}
   =B_{L,g}:=\inf_{d\ge1} B_d=\lim_{d\to\infty} B_d .
 \tag{F3}
$$
In fact $0\le B_d-B_{L,g}\le C/\sqrt d$ for a finite constant depending on the fixed model parameters. Here $V_{n,T}$ is the minimum worst-case regret per period as an infimum over all sales-based policies. Equation (F3) is an exact characterization by decision problems of increasing size. It does not give a closed formula for their optimal decisions. The [lead-one frontier](ONE_GRID.md) has exactly $2g$ vertices in closed form. The [integer-order stopping experiment](STOPPING.md) gives a simpler description at $g=1$. The [refinement result](REFINEMENT.md) evaluates the first-order cost of a fine grid. The [joint expansion](JOINT_GRID.md) gives the corresponding premium over full demand observation when the horizon and grid grow together. [Finite checks](FEEDBACK_TESTS.md) and a [literature comparison](FEEDBACK_SOURCES.md) accompany the proofs.

## 3. Why stationary balance suffices

Use $Y_t=\min(W_t,1)$, $H_t=(W_t-1)^+$ as in the original units. By the exact regret formula [(L4)](GRID.md), uniformly over $|x|\le K$,
$$
 \frac{\sqrt N}{A}\operatorname{Regret}_x
 =x^+-x\,\mathbb E_x\!\left[\frac{1}{T\beta}\sum_{t<T}Y_t\right]
  +\frac{\sqrt N}{A}\mathbb E_x\!\left[\frac1T\sum_{t<T}H_t\right]+o(1).
 \tag{F4}
$$
Restrict lower bounds to policies with bounded worst scaled regret, since ordering zero already attains this order. Then $\mathbb E\sum H_t=O(T/\sqrt N)$ uniformly.

Call a date invalid if the actual position after ordering exceeds one unit. Apart from the final $L$ dates, at each such date a string of $L$ zeros forces excess stock at least $1/g$ upon delivery. These future demands are independent of the current position. The expected number of invalid dates is therefore at most
$$
 L+g(1-r)^{-L}\mathbb E\sum H_t=o(T).
$$
Divide operation into $d$ consecutive blocks with endpoints $\lfloor jT/d\rfloor$ and lengths $m_j$. Within a fixed block, collect empirical frequencies of valid state-action pairs, dividing by the full block length. Their mass is $1-o_{\mathbb P}(1)$. To check each balance equation, subtract the realized next-state indicator from the current-state indicator and sum. The discrepancy telescopes up to the two endpoints and omitted dates. Replacing realized next-state indicators on valid dates by their conditional probabilities at $r$ introduces a sum of bounded martingale differences with second moment at most $m_j$. Replacing $r$ by $\alpha$ then costs at most $m_j|r-\alpha|$. There are finitely many equations.

Consequently for fixed $d$ the pair
$$
 \widehat c_j=\frac{K_{\lfloor jT/d\rfloor}-K_{\lfloor(j-1)T/d\rfloor}}{m_j},
 \qquad
 \widehat z_j=\frac{\sum_{t\text{ in block }j}Y_t}{\beta m_j}
$$
has distance $o_{\mathbb P}(1)$ from $\mathcal F$ uniformly in $x$. This uses compactness, since any limiting frequency vector of mass one with vanishing residuals is feasible. Invalid dates affect either bounded statistic by $o_{\mathbb P}(1)$. The same error holds in mean. Taking maxima over block endpoints and allowing one additional block for a partial prefix proves the upper bound on $K_s$ in Proposition 27a by letting $d$ increase after $T$.

**Implementing a chosen pair.** Conversely, for any $(c,z)\in\mathcal F$, any block of length $m$, and any feasible starting state, a policy respecting the position bound achieves
$$
 \mathbb E\left[|K_{\rm block}-mc|+
       \left|\sum_{\rm block}Y_t/\beta-mz\right|\right]
 \le C_0(\sqrt m+m/\sqrt N+1).
 \tag{F5}
$$
Here $K_{\rm block}$ counts observations in the block. The constant is uniform in the choice of pair, state and local parameter.

To prove this, use the finitely many vertices of the balance polytope in the weights $m(s,q)$. Each is the stationary distribution of a deterministic policy on one recurrent class. Indeed normalizing the weights conditional on each visited state gives a randomized policy with the prescribed stationary distribution. Multiple recurrent classes would decompose the weights. With $k$ occupied states, transitions on the support stay within them. Thus at most $k$ independent equations remain, including normalization. More than $k$ positive weights would allow a nonzero two-sided perturbation, contradicting extremality. There must be one action at each occupied state.

Allocate time to these policies in the proportions giving $(c,z)$, rounding block lengths with bounded total error. The proportions can be chosen measurably, for example by triangulating the polygon and using barycentric coordinates. At the start of each allotted segment, order zero until empty. Each $L$-date attempt succeeds with probability at least $r$ since a unit demand on its last date clears all remaining stock. From empty any prescribed feasible state is reached in $L$ dates by ordering its coordinates in sequence. The expected time spent reaching the designated class, truncated at the segment end, is uniformly bounded.

On that class let $f$ be either reward $1_{\{w>0\}}$ or $w/(g\beta)$, and let $\bar f$ be its stationary mean at $\alpha$. Solve $h-p_\alpha h=f-\bar f$ for the fixed policy. A bounded solution exists since the class is finite and irreducible. In detail the only harmonic functions are constants by the maximum principle, so the range of $I-p_\alpha$ is exactly the vectors of stationary mean zero. The reward sum minus its stationary prediction then consists of a bounded endpoint difference, a bounded-increment martingale sum and a drift bounded by $2\|h\|_\infty m|r-\alpha|$. The same decomposition applies when starting on the first visit to the class during the segment. There are only finitely many policies used. This proves (F5). Taking a maximizing pair and a single block proves attainability in Proposition 27a since $H_t=0$.

## 4. Exact comparison of the experiments

For fixed $d$ use an intermediate experiment with $n$ initial Bernoulli draws and, after each pair is chosen, exactly $k_j=\lfloor c_j m_j\rfloor$ new independent Bernoulli draws. All have probability $r$. The loss remains $x^+-x\mathbb E_x\bar z$.

Its minimax value converges to $B_d$ uniformly in the sense that any rule in either experiment can be simulated in the other with worst-case error $o(1)$ in expected loss. Here is the detail for counts depending on the past. For $\ell$ draws of order at least $\sqrt N$, jitter the binomial total $S_\ell$ by an independent uniform $U$ on $[-1/2,1/2)$. Then
$$
 (S_\ell+U-\ell\alpha)/(\sigma\sqrt\ell)
$$
is within $o(1)$ in total variation of a unit-variance normal with mean $x\sqrt{\ell/N}$, uniformly for $\sqrt N\le\ell\le N$. Indeed the [binomial density calculation](STOPPING.md) by Stirling's formula has relative error $O_C(\ell^{-1/2})$ within $C\sqrt\ell$ of $\ell r$ and the standardized variance $r(1-r)/\sigma^2$ tends to one. The tails are uniformly tight. Rounding recovers the count with outer values clipped to the possible range, and a uniform permutation recovers the ordered sample. For $\ell<\sqrt N$, replacing $r$ by $\alpha$ changes the sample law by $O(\sqrt{\ell/N})$ in total variation by the Bernoulli relative entropy bound. The corresponding normal can likewise be replaced by pure noise. In both cases $\ell/N$ differs from $\kappa$ for the initial draw count, or $(1-\kappa)c_j/d$ for a stage, by $o(1)$ uniformly. The resulting normal mean error is $o(1)$. These transformations work conditionally on every past history. Summing the errors over $d+1$ observations proves the comparison, since the loss is bounded.

**Inventory implementation.** To implement the intermediate experiment, run the inventory policies of (F5). At a block end give the statistical decision rule the first $k_j$ observed outcomes, ignoring any extra. If there are too few, fill the missing positions with independent draws at $\alpha$. Conditional on any past the resulting sample differs by $o(1)$ in total variation from the requested law. Indeed the observation count in a block is a stopping time in an independent stream of Bernoulli outcomes, with the inventory rule's seed supplied separately. At zero stock the sales and state update are known without a draw. Filling any shortfall by fresh draws at $r$ would therefore give exactly the desired law. The conditional total variation error for filling $h$ positions at $\alpha$ is at most $C\sqrt{h/N}$. By (F5) the expected shortfall is $O(\sqrt{m_j}+m_j/\sqrt N+1)$ uniformly, proving the assertion by Jensen's inequality. The previous block's actual ending inventory can be used to start the next implementation. The bound is uniform in that state.

Use only the supplied samples and the statistical rule's independent seed to choose later pairs. The sum of errors over the fixed number of stages is $o(1)$. Equation (F5) controls the exposure term in (F4), while all excess stock is zero. Thus
$$
 \limsup\sqrt N\,V_{n,T}/A\le B_d .
 \tag{F6}
$$

**Simulating any inventory rule.** The reverse direction must account for adaptation *within* a block. A pair chosen before a block cannot directly use what the inventory manager would learn during it. Instead supply an initial reserve of $b=2\max_j m_j$ independent artificial observations at $\alpha$. This uses only the statistical rule's seed, independent of its simulated inventory seed. Maintain an ordered list, initially these $b$ observations. Before choosing the pair in stage $j$, simulate the entire next inventory block using observations from the front of the list whenever stock is positive. Project its realized pair $(\widehat c_j,\widehat z_j)$ onto the closed convex polygon $\mathcal F$ by Euclidean distance. Request the resulting $k_j$ trials and append them to the list. If the list ever runs out before the simulation can finish a block, switch to a fixed feasible pair for the rest of the experiment.

First analyze a hypothetical reserve of $b$ observations drawn at $r$. Until exhaustion the simulated policy has the law of the actual policy, using successive draws from an independent stream. Couple to the same stream continued indefinitely. For each completed block the change in the list length is
$$
 k_j-m_j\widehat c_j=o_{\mathbb P}(T)
$$
by Section 3 for this unrestricted simulation. For fixed $d$, the initial reserve exceeds the largest possible one-block requirement by at least $T/d$, so the probability of exhaustion is $o(1)$. Projection changes mean exposure by $o(1)$, and replacing the block weights $m_j/T$ by $1/d$ also costs $o(1)$. All bounds are uniform in $x$.

Finally, drawing the reserve at $\alpha$ as required changes its law by at most $C\sqrt{b/N}$ in total variation. Every subsequent operation, including adaptive requests for trials at $r$, is the same conditional transformation at any fixed $x$. Thus for fixed $d$ the asymptotic effect on expected loss is at most $C'/\sqrt d$ with a constant independent of $d$. Dropping the nonnegative excess term in (F4) proves
$$
 \liminf\sqrt N\,V_{n,T}/A\ge B_d-C'/\sqrt d .
$$
Together with (F6) for every $d$, this proves (F3) and the stated convergence bound. $\square$

## 5. A sharp bound on observation rates

Put $t=1-\alpha$ and $C=(1+\alpha t^{g-1})^{-1}$. Define $f(0)=0$ and
$$
 f(w)=(1-C)/\alpha+C(1-t^{g-w}),\qquad 1\le w\le g.
$$
Then $f(1)=C$ and $f$ strictly decreases over the positive states. For each next arrival $k$ with $w+k\le g$, direct substitution gives
$$
 1_{\{w>0\}}+\alpha f(k)+t f(w+k)\le C+f(w).
 \tag{F7}
$$
Equality holds precisely for $k=1$ at $w<g$ and for $k=0$ at $w=g$. For instance for $0<w<g$ the slack at $k=0$ equals $\alpha C(1-t^{g-w})$, and choices above one are dominated by one. Averaging (F7) under stationary balance gives $c\le C$. At lead one the equality action is feasible. With a longer lead, equality would force the same action almost surely. Under this action the state $w=g$ has positive probability because $g$ consecutive zeros reach it from any state. At $w=g$ the next arrival must be zero, so the next stock is either $g$ or zero according to current demand. For $L>1$ the arrival two dates ahead is already determined before this demand, so it cannot realize both required choices. This proves the strict inequality in (F2) by compactness. For $g=1$, $c=\beta z$ by (F1), proving the stated segment result. The testing bound follows by using the prefix bound in Section 3 of [Theorem 21](GRID.md). $\square$

### An explicit change of decision at lead two

For $L=g=2$ put $a=\alpha$. At state $(0,1)$ there is one half-unit in transit and room to order another. To maximize the rate of observations, **wait** at this state if $a<1/2$ and order one tick if $a>1/2$. At $(0,0)$ and $(1,0)$ order one tick. At full position there is no room. The sharp rate is
$$
 C_{2,2}=
 \begin{cases}
 1/(1+2a-3a^2+2a^3),&a\le1/2,\\
 (1+a^2)/(1+2a-a^2+a^3),&a\ge1/2.
 \end{cases}
$$
This concerns observation rates alone. A decision maximizing observations need not minimize regret.

Here is a six-state certificate. Let $D$ be the denominator on the applicable branch and $N$ its numerator. The following potentials are multiplied by $D$.

| State | $a\le1/2$ | $a\ge1/2$ |
|:--|--:|--:|
| $(0,0)$ | 0 | 0 |
| $(0,1)$ | 1 | $1+a^2$ |
| $(1,0)$ | 2 | $2+a$ |
| $(1,1)$ | $2-a+2a^2$ | $2+2a^2$ |
| $(2,0)$ | $2-3a+2a^2$ | $2-2a+a^2$ |
| $(0,2)$ | $(a-1)(2a-1)$ | $1-2a$ |

For the displayed action the scaled current reward $D1_{\{w>0\}}$ plus the expected next table entry equals $N$ plus the current entry. At $(0,1)$ the advantage of ordering over waiting is $a(2a-1)$ on either branch. At $(1,0)$ ordering has advantage $a^2(3-2a)$ or $a^2(3-a)$ over waiting. At $(0,0)$ the entry at $(0,1)$ exceeds both entries at $(0,0)$ and $(0,2)$. All other states have a unique feasible action. Averaging proves the bounds and their attainment.

## 6. Fast recovery of observations and slower recovery of performance

The quantity $C_{L,g}$ can be computed using only zero and one-tick orders. Indeed run a virtual policy satisfying the position cap and replace every positive order by a single tick. This can only reduce the position. The positive-stock indicators remain identical since each demand of one clears all stock in both systems and arrivals retain the same positivity indicators. The needed virtual sales are therefore available. Apply this transformation to a policy attaining the maximum in Proposition 27a. The resulting empirical frequencies have feasible limit points with the same information rate, by the balance argument in Section 3. This permits a linear program with at most $(g+1)2^{L-1}$ states, since all pending orders have at most one tick. This reduction optimizes $c$ alone.

In particular, with $t=1-\alpha$, for $g>L$,
$$
 \frac{\alpha t^{g-1}}{1+\alpha t^{g-1}}
 \le 1-C_{L,g}\le t^{g-L}.
$$
The left inequality is (F2). For the right one apply the one-tick reserve policy in [Theorem 21](GRID.md) with the entire $g$ ticks as reserve. Zero stock requires at least $g-L$ preceding zeros. Thus at fixed lead the best attainable fraction of blind dates decays exponentially in $g$.

By contrast, at full normalized exposure $z=1$ the only possible information fraction is $\beta$, for every $g$. Indeed $P=g$ with probability one in the stationary calculation. A string of $L$ zeros then reaches the state with all $g$ ticks on hand and no pending arrivals. Thereafter all orders are either zero or $g$ ticks, replenishing precisely what was sold. Such strings occur almost surely, so stationarity concentrates on this unit policy, with $c=\beta$. At the same information fraction $\beta$ a policy keeping just one tick in the position has $z=1/g$. The [logarithmic correction](REFINEMENT.md) quantifies the cost of needing **both** high exposure on some histories and high information across histories.

## 7. How many ticks must be kept free?

For a required reading fraction $1-\varepsilon$, $0<\varepsilon<1$, let
$$
 S_*(\varepsilon)=g\min\{1-z:(c,z)\in\mathcal F,\ c\ge1-\varepsilon\},
$$
when the constraint is feasible. This is minimum mean unused position capacity, measured in ticks, among the stationary frequencies providing the specified information. With $\lambda=-\log(1-\alpha)$,
$$
 \frac{\log(\alpha/\varepsilon)}{\lambda}-\frac1\alpha
 \ \le\ S_*(\varepsilon)\
 \le\ L+\left\lceil\frac{\log(1/\varepsilon)}{\lambda}\right\rceil .
 \tag{F8}
$$
The difference between the two bounds is bounded independently of both $g$ and $\varepsilon$. Thus achieving a very high reading fraction while exposing as much stock as possible requires $\log(1/\varepsilon)/\lambda$ free ticks up to an additive constant at fixed lead and demand probability.

For the upper bound use a reserve of the displayed size whenever it fits, operating the rest of the position by the unit base-stock rule scaled to the remainder. The proof of (R2) in [the refinement argument](REFINEMENT.md) gives at most $\varepsilon$ probability of missing a reading, and only the reserve can have free space. If the displayed size exceeds $g$, the bound follows from feasibility.

Here is a lower bound that also strengthens the estimate used to prove (R4). In a stationary realization of the balance weights let $S_i=g-P_i$ be free ticks after ordering at date $i$, let $Q_i$ denote the order **placed** on that date, and write $\pi_0=\Pr(Q_i=0)$. Put $t=1-\alpha$. Let $A_i$ count immediately preceding consecutive zeros, so $\Pr(A_i=j)=\alpha t^j$. One may realize the stationary finite chain and its fresh independent demand draws on all integer dates. Equivalently each event $A_i=j$ uses only $j+1$ preceding draws. Define
$$
 u_j=\mathbb E[t^{S_i}\mathbf1_{\{A_i=j\}}].
$$
When $A_i=j$ and $D_i=0$, the next age is $j+1$ and $S_{i+1}=S_i-Q_{i+1}$. Thus $t^{S_{i+1}}\ge t^{S_i-1}$ unless $Q_{i+1}=0$, in which case the shortfall is at most $\alpha/t$. Since $D_i$ is independent of $(A_i,S_i)$, this gives
$$
 u_{j+1}\ge u_j-\frac{\alpha}{t}\Pr(A_{i+1}=j+1,\ Q_{i+1}=0).
$$
Sum from $j$ onward, using $u_j\le\alpha t^j\to0$. The events in the last term are disjoint by age. Therefore $u_j\le\alpha\pi_0/t$, and $\pi_0>0$. Conditional Jensen gives
$$
 t^{\mathbb E[S_i\mid A_i=j]}
 \le\mathbb E[t^{S_i}\mid A_i=j]\le \pi_0/t^{j+1}.
$$
Taking logarithms and averaging over $j$, with $\mathbb E(A_i+1)=1/\alpha$, yields
$$
 g(1-z)=\mathbb E S_i\ge \frac{\log(1/\pi_0)}{\lambda}-\frac1\alpha .
$$
Finally any zero arrival after a unit demand causes zero stock, and arrivals were determined before the preceding demand. Thus $1-c\ge\alpha\pi_0$. Equivalently every feasible pair satisfies
$$
 1-c\ge\alpha(1-\alpha)^{g(1-z)+1/\alpha},
 \tag{F9}
$$
proving the other half of (F8). $\square$
