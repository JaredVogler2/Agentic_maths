# The cheaper optimized policy can switch twice as the penalty rises

Consider the [three-point example](REVISIT.md) of [Yuan, Guan and Jiang, Section 6](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7442398). Each period demand is independently $0,1/2,3$ with probabilities $1/4,1/2,1/4$. The mean and unit holding cost are one. The benchmark penalty is $p=5$. We also vary the penalty, optimizing the constant-order policy (COP) and the projected inventory-level policy (PIL) separately at each price, with all real orders and targets allowed. We retain the empty start and the timing of the [main paper](paper.md). Positive signed differences indicate that projection costs more.

**Theorem 14.** At every penalty $p$ in $[2.31,3.53]$ the unique best constant order is $1/2$. Let $\Delta_L(p)$ be the minimum PIL cost minus the minimum COP cost for lead $L$. Within that price interval, each of $\Delta_1$ and $\Delta_2$ vanishes exactly twice. The two zeros lie in the following open intervals.

| Lead | Lower zero | Upper zero |
|:--:|:--:|:--:|
| 1 | $(2.629,2.630)$ | $(3.109,3.111)$ |
| 2 | $(2.341,2.345)$ | $(3.205,3.207)$ |

The constant order strictly beats **every** fixed projection target between the two zeros. The optimized projection strictly wins outside the two zeros in the indicated price interval. Thus the prices favoring constant orders at lead one form a proper subinterval of those favoring constant orders at lead two. In particular at $p=5/2$ the optimized projection saves $0.7931$ to $0.7948$ percent at lead one and costs $0.7907$ to $0.8083$ percent more at lead two. At $p=2.8$ the excess at lead two exceeds two percent. The result makes no claim about the number of crossings at other prices or at larger leads.

**Benchmark at $p=5$.** With this penalty the optimized projection wins at both leads. At lead one [Theorem 13](REVISIT.md) gives the optimized saving of about $17.8543\%$. At lead two the saving is between $10.4692$ and $10.4748$ percent. In cost units,
$$
 2.6039854061\ \le\ \min_U C_2(U)\ \le\ 2.6041429223.
$$
Target $69/32$ suffices for the upper bound. Every optimizer belongs to $[2.1519641169,2.1572679476]$. We do not identify an exact optimizer for lead two.

The next table compares the three original fixed targets at lead two with their matched constant orders, where the latter solve $r+H_C(r)=U$ for mean constant-policy carry $H_C$. The last column divides the signed difference by the matched cost.

| Target $U$ | PIL cost bounds | Relative difference, percent |
|:--:|:--:|:--:|
| $1/2$ | $[3.5544048169,3.5544705115]$ | $[-0.6186271,-0.6167902]$ |
| $1$ | $[3.0938619896,3.0940850919]$ | $[2.0406915,2.0480498]$ |
| $2$ | $[2.6301646310,2.6305550267]$ | $[-10.9444609,-10.9312422]$ |

At target one the matched disadvantage strictly increases from about $1.52614\%$ at lead one. Yuan, Guan and Jiang explicitly kept both parameters untuned. They reported the same increase in sign and direction with estimates $1.56\%$ and $2.09\%$ from finite simulations. The bounds here concern the long-run expectations under exact matching. See [the placement window bound](POSITION.md) for the distinction between sampling and initialization errors.

## Proof of the constant-order claims

As in [Theorem 13](REVISIT.md), write $S_i$ for total demand over $i$ periods. The [running maximum identity](https://doi.org/10.1090/S0002-9947-1956-0079851-X) gives
$$
 H_C(r)=\sum_{i\ge1}i^{-1}\mathbb E(ir-S_i)^+,
 \qquad C_{\mathrm{COP}}(r)=H_C(r)+p(1-r)
$$
for $r<1$. Its left and right carry slopes sum the probabilities of $S_i<ir$ and $S_i\le ir$, respectively. Here is an independent rational check. For a fixed $i$ let $c_k$ be the coefficient of $z^k$ in $(1+2z+z^6)^i$. Thus $\Pr(2S_i=k)=4^{-i}c_k$. Differentiating that polynomial and multiplying by $1+2z+z^6$ gives, for $k\ge1$,
$$
 kc_k=2(i-k+1)c_{k-1}+(6i-k+6)c_{k-6}
$$
with $c_0=1$ and negative subscripts zero. All evaluations use $r\le27/40$. Taking $s=6/5$ gives
$$
 \Pr(S_i\le ir)\le
 \left[(1+2/s+s^{-6})s^{27/20}/4\right]^i < (24/25)^i.
$$
Raising the bracket comparison to power 20 makes it rational. The tails after 920 terms in either slope and in the level are below $10^{-14}$. Thus termwise one-sided differentiation is valid at the rates of interest. The rational check gives

| Order | Left slope of $H_C$ | Right slope of $H_C$ |
|:--:|:--:|:--:|
| $1/2$ | $[2.306082889752,2.306082889753]$ | $[3.533639590667,3.533639590668]$ |
| $37/60$ | $[4.996017189581,4.996017189582]$ | $[5.002979773718,5.002979773719]$ |

The supporting slopes straddle the desired penalty strictly in each case. Convexity gives uniqueness against all stable orders. At the demand mean the walk has mean zero and positive variance, so the expected carry diverges by the central limit theorem applied to its positive displacement. Above the mean divergence follows by positive drift. The level at $1/2$ lies in $[0.517626080809,0.517626080810]$. At $p=5$ the optimized constant cost lies in $[2.908659055430,2.908659055431]$. For the three matches the computation brackets $r$ using opposite strict signs of $r+H_C(r)-U$ and uses $U+5-6r$ for cost.

## Certifying the projection over a continuum of real targets

Write $V$ for a free target and $u$ for a particular target used to construct a certificate. For lead two let $s=(x,v)$ denote stock before demand and the next scheduled order. Put $g(x)=\mathbb E(x-D)^+$ and
$$
 F(x,v)=\mathbb E\,g((x-D)^++v),\qquad
 T_d(s,V)=((x-d)^++v,V-F(x,v)).
$$
For lead one use $s=x$, $F(x)=g(x)$ and $T_d(x,V)=(x-d)^++V-F(x)$. The [state and target argument](POSITION.md) proves that $H_L(V)$, the limiting mean of the forecast $F$, equals the limiting mean carry and that
$$
 C_L(V)=p(1-V)+(1+p)H_L(V).
$$
At either lead a genuine state is nonnegative and the sum of its coordinates does not exceed $V+L$.

**Upper bound at $u$.** Use $M$ ticks per unit with $M$ even and $Mu$ integral. Starting from zero, enumerate the reachable graph at $u$ after replacing each order by a lottery on the two adjacent ticks with the same conditional mean. Formula (P7) in [the auxiliary proof](POSITION.md) bounds the true cumulative forecast from above by the expected sum on this graph. At node $j$ with state $s_j$ write $w_{jdk}$ for the probability of demand $d$ and next node $k$. Find numbers $b_j$ and check
$$
 F(s_j)+\sum_{d,k}w_{jdk}b_k-b_j\le \gamma.
$$
As the graph is finite, telescoping proves $H_L(u)\le\gamma$. The auxiliary lottery is only used to evaluate an upper bound. The target $u$ corresponds to the usual policy with exact real orders.

**Lower bound for all $V$.** Associate an affine function $P_j$ with each node and put
$$
 P_j(x,v,V)=a_jx+b'_jv+c_j+e_jV,\qquad P=\max_j P_j.
$$
At lead two require $a_j\ge0$ and $0\le b'_j\le1$. At lead one drop $v$ and require $0\le a_j\le1$. For each $j$ we lower bound the expression
$$
 F(s)+\mathbb E P(T_D(s,V),V)-P_j(s,V). \tag{R1}
$$
Use $P_k$ for the continuation under weights $w_{jdk}$. This is valid at every $s,V$ because these weights have the correct demand marginal and each selected plane is evaluated at the **true** successor from $s,V$. No rounding of that successor is used here. At lead two the terms before subtracting $P_j$ now read
$$
 \left(1-\sum_{d,k}w_{jdk}b'_k\right)F(x,v)
 +\sum_{d,k}w_{jdk}
 \big[a_k((x-d)^++v)+c_k+(b'_k+e_k)V\big].
$$
At lead one replace $b'_k$ by $a_k$ and omit $v$. The coefficients of the forecast and all positive parts are nonnegative. Replace each by a supporting affine function at $s_j$. For $F$ this is done from the inside out, using the same rule for both positive parts. At a tie either zero or one is a valid slope. After subtracting $P_j$ the result is affine,
$$
 c_j^*+A_jx+B_jv+E_jV.
$$
With $m_j=\min(0,A_j,B_j)$ the expression is at least
$$
 c_j^*+Lm_j+(E_j+m_j)V
$$
on the entire genuine domain. Use $B_j=0$ at lead one. Choose $\alpha=\min_j(c_j^*+Lm_j)$ and $\beta=\min_j(E_j+m_j)$. Because $V\ge0$, (R1) is at least $\alpha+\beta V$ for every $j$, including a maximizer of $P_j(s,V)$. Telescope this last inequality along the unrounded policy. $P$ is bounded on the feasible states for each fixed $V$. Thus
$$
 H_L(V)\ge\alpha+\beta V \qquad\text{for every } V\ge0. \tag{R2}
$$
This certificate uses only finite rational arithmetic and the stated domain bound. In particular a numerical error in finding a good candidate plane could weaken the bound without invalidating the verification.

**Construction and checks.** The [checker](scripts/price_turns.py) generates planes by 50 passes starting at zero. For the upper bound, substitute the current node values into the one-step forecast plus expected continuation. For the lower bound apply the affine replacements above to the same update with the current continuation planes. Store the plane value at its own node and target together with its slopes. At each pass the generator rounds the values in ticks and the slopes to multiples of $2^{-40}$. Convergence of these passes is unnecessary. A separate step translates the resulting planes to uncentered coordinates and recomputes the residuals in (R1) and the upper inequalities with exact integers. In tick coordinates $16F$ and its supporting slopes scaled by 16 are integral, and $64w_{jdk}$ is integral. Thus $1024\cdot2^{40}$ is a common denominator for the uncentered lower residuals in ticks. The checker verifies the slope restrictions, demand and rounding probabilities by construction, mean preservation and all claimed inequalities. The 13 main calculations use 43,981 nodes in total. Three extra graphs retest the lead-one matched comparisons with this different method.

**Second verification.** The [alternative checker](scripts/price_audit.py) shares the proposed plane coefficients. It reconstructs the transitions from the state values, takes active affine pieces directly from the maximum over suffixes and substitutes the planes in their original centered form. At $V=0$ the state simplex has vertices at the origin and at $L$ times each coordinate vector. As $V$ increases, those vertices move along the corresponding rays with speed zero or one. A linear function reaches its minimum on each such simplex at a vertex. Evaluating each vertex at $V=0$ and $V=1$ gives the intercept and slope along that ray. The minima of these intercepts and slopes recover (R2) exactly on all 13 graphs. The [counts](evidence/price_audit.json) include 129,203 vertices and the same number of rays. This cross-check concerns the inequalities, with no separate search for candidate planes.

**Optimization.** Each row $(u,\alpha,\beta,\gamma)$ supplies a cost upper bound at $u$ and a cost lower bound at every target,
$$
 C_L(u)\le p(1-u)+(1+p)\gamma,\qquad
 C_L(V)\ge p+(1+p)\alpha+[(1+p)\beta-p]V .
$$
Take the least available upper bound. For the lower bound take any two lower lines of opposite slopes and average with weights canceling the slope. The resulting constant is a lower bound for every target. A line with nonnegative slope also contributes its intercept. Taking the largest such bound and zero yields a valid lower endpoint for the optimized cost. Each optimizer must satisfy every lower line at or below the best upper endpoint. Intersecting these half-lines with $0\le V\le1+\min_u\{\text{upper cost at }u\}$ gives the stated target enclosure, since cost is at least $V-1$.

The [exact calculation record](evidence/price_turns.json) lists the input grids, rational lines and upper bounds. Here are outward enclosures, in units of $10^{-6}$ cost, obtained by subtracting the constant cost interval from the optimized projection interval.

| Lead | Penalty | Lower bound | Upper bound |
|:--:|--:|--:|--:|
| 1 | 2.629 | $-91$ | $-65$ |
| 1 | 2.630 | $17$ | $43$ |
| 1 | 3.109 | $226$ | $268$ |
| 1 | 3.111 | $-272$ | $-241$ |
| 2 | 2.341 | $-276$ | $-89$ |
| 2 | 2.345 | $83$ | $274$ |
| 2 | 3.205 | $133$ | $321$ |
| 2 | 3.207 | $-208$ | $-17$ |

For each target the cost is affine in $p$. Taking its infimum over all targets gives a concave function. It is finite for $p>0$ and hence continuous there. Throughout $[2.31,3.53]$ the optimized constant cost is affine because the same order remains optimal. Thus $\Delta_L$ is continuous and concave on this interval. The four strict signs for each row of Theorem 14 give a zero on each side of a strictly positive region. Three distinct zeros are impossible because concavity would force the function to be affine between the outermost two, whereas the two sign brackets enclose a strictly positive probe. Equivalently, the secant from a left zero to a positive interior probe has positive slope and forces strict negativity further left, and similarly on the right. This proves the crossing and sign assertions. The same enclosures at $p=5/2,2.8,5$ give the other comparisons. $\square$

## A sharp range of prices for the lead-one target $5/2$

The elementary one-sided estimates in [Theorem 13](REVISIT.md) give a sufficient interval of penalties. The following computation locates both endpoints of the full interval.

**Proposition.** At lead one, $U_0=5/2$ is optimal exactly for penalties $p\in[p_-,p_+]$, with
$$
 \begin{aligned}
 3.59257934188 &\le p_-\le 3.59257934189,\\
 6.02476451307 &\le p_+\le 6.02476451308 .
 \end{aligned}
$$
It is the unique optimizer at every interior penalty. The assertion at either endpoint allows possible ties.

*Proof.* Consider the lead-one transition $X'=U+(X-D)^+-g(X)$. For $2.4\le U\le2.6$ three consecutive zeros give $X=U+1$ after the third, from any genuine initial state. Indeed the first zero leaves at least $U$ and the second at least $2.4+1/4+2.4/4>3$. At stock at least three the next zero gives $U+1$. With a common two-sided independent demand sequence, use the last completed block of three zeros to define a stationary state for all these targets at once. Such a block occurs almost surely at a finite distance in the past by independence on disjoint triples. The same reset couples the empty-start process to this construction in finite time almost surely. Bounded stocks then give $H_1(U)=\mathbb E g(X)$ under the stationary construction.

Each fixed-demand transition is continuous piecewise affine, with absolute stock slope at most $3/4$ on $X\ge0$. The stationary state, as a function of target, is a finite composition after its most recent reset, with Lipschitz constant at most four. The left and right derivatives $v$ of this state at $U_0$ therefore exist pathwise and satisfy $|v|\le4$. Dominated convergence permits differentiation of $\mathbb E g(X)$ from each side.

At $U_0$ the state is in $[1/2,7/2]$. For $1/2\le x\le3$ the three next states in demand order are
$$
 (11+x)/4,\qquad (9+x)/4,\qquad (11-3x)/4 .
$$
For $x\ge3$ they are $7/2,3,1/2$. Below $1/2$ the formulas are $5/2+3x/4$ and twice $5/2-x/4$. They agree at the boundaries. For a branch $x'=(ax+b)/4$ the tangent evolves by $v'=1+av/4$.

To select the correct branches at the two kinks, all stocks from the reset are dyadic. They never equal one since the only possible predecessor for one in the invariant interval is $7/3$. Thus a transition **to** three can only be a middle demand from stock at least three. From above three both tangents become one. Repeated middle demands at three give left tangents $1+v/4\le4/3$ and right tangents one. Hence both are positive there. A transition **to** $1/2$ requires a high demand from stock at least three. From three the new left tangent is $1-3v/4\ge0$, and from above three it is one. The right tangent is one in either case. Consequently when $x=1/2$ or $3$, use the left stock slope for the left target derivative and the right stock slope for the right target derivative. A zero tangent gives the same answer on both branches. These checks justify
$$
 H'_{1,\pm}(U_0)=\mathbb E[g'_\pm(X)v_\pm]
$$
for the corresponding stationary tangents $v_\pm$.

**Rational enclosure.** Propagate the two terminal functions $g(x)$ and $g'_\pm(x)v$ backwards under the joint transition for 43 steps. Each is represented on each open stock interval by $A+Bx$ and $C+Dv$, respectively. Keep the atom cells $x=1/2,3$ separately and include $7/2$ in the last interval. Initially split at $1/2,1,3,7/2$. At each step split the middle region further at the preimages
$$
 4r-11,\qquad 4r-9,\qquad (11-4r)/3
$$
of each current breakpoint $r$ whenever strictly between $1/2$ and three. Every interior breakpoint other than one in this middle region has reduced denominator divisible by three, a fact verified for each new cut. These breakpoints and one are unreachable from reset. On each new cell, the three branch substitutions followed by weights $1/4,1/2,1/4$ give the next two affine expressions. They admit a common denominator which increases by a factor of 16 at each step. The [checker](scripts/kink_prices.py) verifies endpoint images against their enclosing destination cells at each pullback. The last partition has 509 intervals and two separate atoms on each side.

As the stock and tangent are jointly stationary, the extrema of the two pulled-back functions enclose the desired expectations. Use the two stock endpoints of each interval, allowing limiting values, and $-4,4$ for tangent endpoints except at ties, where $0,4$ suffice. The [record](evidence/kink_prices.json) gives
$$
 \begin{aligned}
 0.782257436277 &\le H'_{1,-}(U_0)\le 0.782257436278,\\
 0.857646473680 &\le H'_{1,+}(U_0)\le 0.857646473681 .
 \end{aligned}
$$
The same calculation at $p=5$ places the cost in $[2.38933859525,2.38933859526]$. A separate forward check compares the branch formulas and one-sided tangents against exact rational perturbations on 31,854 transitions, including exact hits at both kinks.

By convexity, $U_0$ minimizes cost exactly when
$$
 H'_{1,-}(U_0)\le p/(1+p)\le H'_{1,+}(U_0).
$$
Strict inequalities give uniqueness. Applying $y\mapsto y/(1-y)$ to the unrounded slope bounds gives the stated endpoint intervals. $\square$

## Reproduction

Run the following scripts with Python 3.10 or later, keeping assertions enabled. They read no external data. The first uses integer certificates with rational postprocessing, the second uses a different backward calculation, and the third tests the underlying pathwise and rounding inequalities. The last two recheck the planes using vertices and rays and the long-lead constant-order calculation separately.

~~~sh
python3 scripts/price_turns.py
python3 scripts/kink_prices.py
python3 scripts/position_check.py
python3 scripts/price_audit.py
python3 scripts/cop_rate_audit.py
~~~

The JSON outputs should match the corresponding files in the evidence directory. The price examples reuse the cited work's law. The crossing calculation, all-target bounds, sharp lead-one price endpoints and finite-window argument are proposed analytical additions. The deterministic checks establish claims about these policies under the specified model. They do not test empirical demand fit or identify the unrestricted optimal policy.
