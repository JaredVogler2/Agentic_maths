# Which fifth observation is worst, and when can it prevent a switch?

At a two-period lead the least favorable new observation for a projected target is **exactly twice the original increment above the minimum**. This holds on a one-sided interval ending at the price in [Theorem 16](FIFTH.md). Finding that observation gives a sharp threshold in the lost-sale penalty. A change from 2.50 to 2.48 can remove the universal switch.

Keep the four observations $a,a+d,a+d,a+6d$, $a\ge0$, $d>0$. Add a fifth value $y\ge0$ with the same weight as each of the first four, refit the forecast and optimize in each policy family. Use holding cost one. As in Theorem 16 put $z=(y-a)/d$, $b(z)=\max(0,-z)$ and
$$
 D(z)=(0,1,1,6,z)+b(z)\mathbf1 .
$$
Write $G_L(z,p)$ for the optimized long-run cost of the projected inventory level policy (PIL) minus the optimized constant-order cost (COP) at penalty $p$ for the normalized five-observation law $D(z)$. The cost difference for the actual list equals $dG_L(z,p)$. Below, a strict win for PIL means $G_L<0$.

**Theorem 17.** For every $2.48\le p\le 2.50$, the function $z\mapsto G_2(z,p)$ on $\mathbb R$ is uniquely maximized at $z=2$. In particular
$$
 -0.001506<G_2(2,2.50)<-0.001379,\qquad
 0.000334<G_2(2,2.48)<0.000433 .
$$
On the entire interval $2.48\le p\le2.75$ there is a single threshold $p_*$ for a strict PIL win at lead two **for every fifth observation**. It satisfies
$$
 2.4836<p_*<2.4848 .
$$

- For $p<p_*$ in this interval, $y=a+2d$ makes COP strictly cheaper and $y=a$ makes PIL strictly cheaper at lead two.
- At $p=p_*$ the only tie is at $y=a+2d$. Every other fifth observation favors PIL.
- For $p>p_*$ every fifth observation favors PIL.
- At lead one PIL wins for every fifth observation throughout $[2.48,2.75]$. For both leads throughout $[2.50,2.75]$ the upper bound $G_L<-0.0013$ holds uniformly.

The critical value $y=a+2d$ is feasible for every allowed $a,d$. By [Theorem 14](PRICE_TURNS.md), before a fifth value is added the lead-two winner is COP over this entire price interval. Moreover on $[2.63,2.75]$ the four-value winner is COP at **both** leads. On this last interval every possible fifth observation therefore reverses **both** decisions. The direction concerns strict within-model costs under an equally weighted empirical law. It is not a forecast of savings in service.

## 1. The interpolation test at three prices

Subtract the common affine term $p(8+z)/5$ from both costs. Write $K(z,p)$ for the adjusted COP optimum. Use the seven knots, fixed feasible PIL targets and rounded upper bounds on mean forecast $R$ from Theorem 16. Their adjusted upper bounds are
$$
 (1+p)R-p[U-b(z)].
$$
Between adjacent knots on the same side of zero interpolate the **same targets at all prices**. For $z=9+x$, $x\ge0$, keep the target at 9. For $z=-2-x$, increase the target at $-2$ by $x(1+L/5)$. Lemma 16a and the ray argument in Theorem 16 show that the adjusted upper bound is constant or increases by at most $x(3+p)/5$, respectively. For a fixed $z$ and target the cost is affine in $p$, since the target and state dynamics do not use $p$. The optimized COP cost is concave in $p$ as an infimum of affine functions over stable rates. Thus upper bounds on these cost differences at two prices interpolate throughout the price interval. This reasoning does not require a sign for the curvature of the difference of two optimized values.

For $p=2.50$ retain the eight lower lines from Theorem 16. At each of the other two prices use (T2)–(T3) again with total selected mass $p$. The table gives the sorting pivot $z_0$, threshold $r_0$ and order of the tie group. The last column of each triplet uses L for increasing $m/t$, H for decreasing $m/t$. The entry M takes $17/50$ of the L cut plus $33/50$ of the H cut. In the last row use only $m=0$.

| Range | $z_0$ at 2.48 | $r_0$ | Order | $z_0$ at 2.75 | $r_0$ | Order |
|:--|--:|--:|:--:|--:|--:|:--:|
| $z\le-2$ | $-3$ | $-3/14$ | L | $-3$ | $-2/13$ | L |
| $[-2,0]$ | $-1/2$ | $1/2$ | L | $-1/2$ | $1/2$ | L |
| $[0,1]$ | $1/2$ | $7/10$ | H | $1/2$ | $3/4$ | M |
| $[1,3/2]$ | 1 | $7/8$ | L | $3/2$ | 1 | H |
| $[3/2,2]$ | 2 | 1 | H | $8/5$ | 1 | L |
| $[2,4]$ | 2 | 1 | L | 2 | $20/19$ | L |
| $[4,9]$ | 6 | $8/5$ | L | 6 | $5/3$ | L |
| $z\ge9$ | — | $49/22$ | L | — | $17/7$ | L |


The [exact comparisons](scripts/fifth_interval.py) give three facts. All endpoint comparisons include both leads.

1. At both 2.50 and 2.75 every finite endpoint has a margin greater than $0.0013$ in favor of PIL. On the left ray the lower line increases by more than $(3+p)/5$ per unit distance at each of the three prices. On the right ray it is constant. Thus the uniform margin holds on $[2.50,2.75]$.
2. At both 2.48 and 2.50 every finite endpoint except $z=2$ at lead two has a margin greater than $0.0025$. Consequently for all $2.48\le p\le2.50$, $G_1(z,p)<-0.0025$ for all $z$ and $G_2(z,p)<-0.0025$ outside $(3/2,4)$.
3. On the two intervals adjacent to 2 the margins at $3/2$ and 4 exceed $0.006$ and $0.073$ respectively at both 2.48 and 2.50. For the endpoint at 2 the finite line alone does not determine the sign. To identify the worst observation we need an **exact supporting line there**.

## 2. Extending the finite cuts to exact contact

Use the unshifted list $(0,1,1,6,2)$ in this section. Let $S_t$ be a sum of $t$ independent draws from it and let
$$
 J_n=\sum_{t=1}^n \mathbb E(1-S_t/t)^+,\qquad J=\lim_{n\to\infty}J_n .
$$
At the stable constant order one the adjusted cost at $z=2$ is $J-p$ by the running maximum identity in Theorem 16. Put
$$
 \rho=\mathbb E(3/2)^{1-D}=\frac{2089}{2430},
 \qquad \epsilon=\frac{\rho^{65}}{1-\rho}<0.0004 ,
$$
where $D$ is one draw. Markov's inequality gives $\Pr(S_t\le t)\le\rho^t$. Thus both $J-J_{64}$ and the total mass of paths with $S_t<t$ at lengths above 64 are at most $\epsilon$.

For each adjacent cut at $p=2.48$ or $2.50$ the lower line $\ell(z)$ is exactly $J_{64}-p$ at 2. It charges every path with $S_t<t$ through length 64, then takes the remaining mass from $S_t=t$. The strict and weak cumulative masses through 64 are respectively less than $1.424$ and between $2.713$ and $2.714$, by integer convolution. Among the ties there is mass $2/5$ at $t=1,s=1,m=0$. At most $2.714-2.48$ tie mass was unused, so the selected portion of this group exceeds $\epsilon$. Ties with identical coefficients may be rearranged freely.

Now include all strict paths after length 64 and withdraw the same total mass from that single selected group. Every choice still satisfies the charge restrictions in (T3) with total $p$. In the notation $w_{tms}$ of Theorem 16, the new line is
$$
 \ell^\infty(z)=\ell(z)+J-J_{64}+(2-z)B,\qquad
 B=\sum_{\substack{t>64,\,s,m\\s+2m<t}}w_{tms}\frac{m}{t}
 \quad\text{with }0\le B\le\epsilon .
$$
Indeed a new charge earns $1-(s+mz)/t$ per unit relative to the charge it displaced. The selected tail converges absolutely for each fixed $z$ by the geometric bound. The untruncated positive-part sum dominates the resulting line for every constant order, even if that sum diverges.

At 2 the new lower line coincides with the cost of order one. Interpolating these lines in $p$ gives a valid lower bound on $K(z,p)$ for each $2.48\le p\le2.50$, by its concavity in $p$. The feasible constant rate one at 2 proves
$$
 K(2,p)=J-p
$$
throughout the interval. At $3/2$ the correction only increases the margin. At 4 it costs at most $2\epsilon<0.0008$. Both remaining endpoint margins thus exceed $0.006$.


## 3. Bounding the optimized projection at the contact law

At $z=2$ and lead two the mean demand is two. Let $H(U)$ denote limiting mean forecast. We use the plane certificate in [Theorem 14](PRICE_TURNS.md) for this five-observation law. At $M=32$ ticks per unit the [two graphs](scripts/fifth_planes.py) give lower bounds $H(U)\ge a_j+b_j U$ **for all targets**, and upper bounds $H(u_j/32)\le R_j$. The entries below show the scale of the coefficients. The [rational record](evidence/fifth_interval.json) contains the exact values used in all decisions.

| $u_j$ | States | $a_j$ | $b_j$ | $R_j$ |
|--:|--:|--:|--:|--:|
| 62 | 3,001 | -0.53386984 | 0.71263840 | 0.84689523 |
| 63 | 3,113 | -0.54096294 | 0.71629033 | 0.86925982 |

For clarity, the verification is as follows. In ticks let $F(X,V)$ be the forecast, $Z$ the target and $D$ a draw from $(0,32,32,192,64)$. At each graph node $i$ store an affine function
$$
 \phi_i(X,V,Z)=(aX+bV+c+eZ)/2^{40},\quad
 0\le a\le b\le 2^{40}.
$$
For that node and each demand, take the probability distribution of its **rounded** successor index $j$ using the anchor target. The affine function at this index is evaluated at the **true** successor, so a lower bound on the residual for the maximum of the planes uses
$$
 F(X,V)+\mathbb E\,\phi_j\big((X-D)^++V,\ Z-F(X,V),\ Z\big)
             -\phi_i(X,V,Z).
$$
The coefficients on the positive parts and on the combined forecast are nonnegative. Replace them by supporting planes at node $i$, using derivative zero at positive-part ties. If the resulting expression is $A+B X+C V+E Z$, use $X,V\ge0$ and $X+V\le Z+4M$ to lower bound it by
$$
 A+4M\min(0,B,C)+\big(E+\min(0,B,C)\big)Z .
$$
Take the minimum intercept and minimum slope separately over all nodes. At a maximizing current plane the expected next maximum dominates the selected next planes. Telescoping therefore proves the lower bound after conversion from ticks to physical units. This step is on bounded genuine states at each fixed target. A separate upper bias on the rounded graph gives $R_j$ as in Theorem 16. Forty-four updates propose the coefficients. The proof uses only the final verified inequalities.

Let $x=(a_2-a_1)/(b_1-b_2)$ and $w=a_1+b_1x$. The two slopes straddle $p/(1+p)$ throughout $[2.48,2.50]$. Thus minimizing the maximum of their two induced cost lines gives
$$
 p(1-x)+(1+p)w-J
 \ \le\ G_2(2,p)\
 \le p(1-62/32)+(1+p)R_1-J .
$$
Compute $J_{240}\le J\le J_{240}+\rho^{241}/(1-\rho)$. The resulting bounds, rounded outward, are

| $p$ | Lower bound | Upper bound |
|--:|--:|--:|
| 2.48 | 0.000334 | 0.000433 |
| 2.4836 | 0.000003 | 0.000107 |
| 2.4848 | -0.000108 | -0.000002 |
| 2.50 | -0.001506 | -0.001379 |

In particular $G_2(2,p)>-0.002$ throughout, since the lower bound is affine in $p$.


## 4. The unique worst observation and the price boundary

Fix $p\in[2.48,2.50]$. For $z$ between 2 and either $v=3/2$ or $v=4$, write $z=(1-\theta)2+\theta v$. Interpolate a **true optimal** PIL target at 2 with the feasible target at $v$. Lemma 16a bounds the adjusted projected cost by the corresponding chord. Subtract the corrected affine lower line for this side, which is exact at 2. Consequently
$$
 G_2(z,p)\le (1-\theta)G_2(2,p)-0.006\theta
          <G_2(2,p)\qquad(0<\theta\le1).
$$
All other $z$ have $G_2(z,p)<-0.0025<G_2(2,p)$. This proves uniqueness. No claim that the rounded target at 2 is exactly optimal is needed.

The function $G_2(2,p)$ is continuous and concave in $p$ on this interval. The optimized projected cost is an infimum of affine functions and the optimal constant cost is affine by Section 2. The signs in the table imply a zero between 2.4836 and 2.4848. Concavity and positivity at 2.48 force strict negativity beyond the first zero by the secant inequality. Thus there is exactly one. Section 1 covers higher prices up to 2.75. This proves the theorem. $\square$

## 5. What if the first four values are only approximately on the specified pattern?

For any positive lead, allow arbitrary nonnegative integrable demands $X,Y$ coupled on common labels, redrawn independently as a pair at each date. Let $G(X)$ denote the unadjusted difference of the two optimized policy costs for fixed $h,p>0$. If $\ell\le Y-X\le u$ almost surely, then
$$
 |G(Y)-G(X)|\le p(u-\ell). \tag{T4}
$$
There is no lead or holding-rate multiplier. Common changes of level cause no loss of precision.

To see this, let $C$ denote either optimized value. For PIL, $C$ is subadditive by Lemma 16a. For COP, choose constant rates for two separate items and use the sum of the rates for their sum. On every path from empty, each carry in the pooled system is at most the sum of the separate carries by subadditivity of the positive part. Cumulative lost sales equal cumulative demand minus receipts plus terminal carry, so their pooled total likewise cannot increase. Taking average costs and then infima gives subadditivity for COP. Also $C(W)\le p\mathbb E W$ for any nonnegative $W$, using zero orders.

Set $W=Y-X-\ell$. Then $X+W=Y-\ell\ge0$. Translation invariance from Lemma 16b gives $C(Y)=C(X+W)$ even for negative $\ell$, by translating the smaller law upward. Applying subadditivity, then exchanging $X,Y$ for the other direction, gives
$$
 p(\mathbb E[Y-X]-u)\le C(Y)-C(X)\le p(\mathbb E[Y-X]-\ell).
$$
The changes in the two values lie in the same interval, proving (T4).

In particular, perturb each of $a,a+d,a+d,a+6d$ by an error $e_i$ of either sign, leaving all observations nonnegative. If $\max_i e_i-\min_i e_i\le d/2000$, the strict signs of **all four** comparisons in Theorem 16 survive at $p=2.50$. This allows the repeated values to separate. Before the fifth observation this follows immediately from (T4). For an arbitrary new $y\ge0$, include any fifth error $e_5$ between the first four extremes. Compare against the ideal list with fifth entry $y-e_5$. Add a common nonnegative constant to both lists first if needed to make this ideal entry nonnegative, then apply Theorem 16 with the same increment $d$. The error in each gap is at most $0.00125d<0.0013d$. The conclusion is a local mathematical guarantee. It supplies no error model for the sales data.

## 6. Did the critical observation occur?

We looked for the theoretical worst value in the [reported sales](SALES.md) **after** finding the mathematical result. Among the twelve 2026 warehouse matches, one November value was exactly $a+2d$. Both the theorem and this follow-up were outside the [original protocol](FIELD_PLAN.md).

| Year and channel | Matched four-month lists | Usable November values | November equal to $a+2d$ |
|:--|--:|--:|--:|
| 2026 warehouse | 12 | 12 | 1 |
| 2026 retail | 3 | 3 | 0 |
| 2019 warehouse | 12 | 10 | 2 |
| 2019 retail | 2 | 2 | 0 |

Every other usable November value has $z\le1$ or $z\ge3$. For these values $G_2(z,p)<-0.0025$ throughout $[2.48,2.50]$. Indeed the only additional case beyond Section 1 is $3\le z<4$. In Section 4 we then have $\theta\ge1/2$. The upper line from Section 3 gives $G_2(2,p)<0.000433$ throughout, so the chord gives at most $(0.000433-0.006)/2<-0.0025$.

For the primary 2026 warehouse panel, the fitted two-period recommendation therefore switches for **11 of the 12** at 2.48 and **all 12** at 2.50. These are deterministic comparisons at assumed prices, conditional on the chosen empirical model. They do not tell us what those items actually cost to stock. The four panels can overlap.

## Reproduction and scope

Run from the study directory with Python 3.12 and assertions enabled. The [first script](scripts/fifth_interval.py) recomputes the exact record and imports [the projection check](scripts/fifth_planes.py). It uses the same [anchor file](evidence/fifth.json) as Theorem 16. The [second script](scripts/fifth_price_retest.py) checks the new supports by separately evaluating planes at vertices and along rays, reconstructs the contact-law coefficients by a generating function recurrence and checks the new lower cuts by prefix sums. The [sales check](scripts/fifth_observed.py) reads the frozen county extract and verifies the critical count for each panel.

~~~sh
python -B scripts/fifth_interval.py
python -B scripts/fifth_price_retest.py
python -B scripts/fifth_observed.py
~~~

The fifth-observation problem and the subsequent search over penalty values are exploratory mathematical follow-ups. We do not infer actual holding rates, shortage costs or a population frequency of policy switches from the reported sales. We have not characterized higher or lower price regions or the worst fifth value outside $[2.48,2.50]$.

