# What changes when both inventory policies are optimized?

This note reanalyzes a numerical example from a working paper. [Yuan, Guan and Jiang, September 2026 working paper, Section 6](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7442398) evaluate fixed projection targets against constant orders matched by mean stock upon replenishment. They explicitly say that neither policy was optimized in this experiment. We use their three-point law and lead one. Demand is independent over periods with
$$
 \Pr(D=0)=1/4,\quad \Pr(D=1/2)=1/2,\quad \Pr(D=3)=1/4.
$$
Its mean is one. Unless stated otherwise, holding cost is one and lost-sales penalty is five. We assume real orders, an empty initial state and the timing in the [main paper](paper.md). The demand and prices follow their specification. We used no original simulated paths.

**Theorem 13.** The unique best projection target is $U=5/2$. The unique best constant order is $r=37/60$. The optimized projection saves between **17.8542912 and 17.8542913 percent** of the optimal constant cost. By contrast, at target one the projection costs more than its matched constant. That direction is reversed at target two.

| Projection target | Projection cost | Matched constant cost | Difference vs matched | Difference vs best constant |
|:--|--:|--:|--:|--:|
| $1/2$ | $7/2$ | 3.57653020 | $-2.13979\%$ | $+20.33036\%$ |
| $1$ | $354/115$ | 3.03198846 | $+1.52614\%$ | $+5.83093\%$ |
| $2$ | 2.56727843 | 2.95339813 | $-13.07374\%$ | $-11.73670\%$ |
| $5/2$ | 2.38933860 | 3.12009527 | $-23.42097\%$ | $-17.85429\%$ |

The best constant costs between 2.9086590554 and 2.9086590555. Entries are rounded from rational bounds. In every column a positive difference means that the projection costs more. The matched comparisons at targets one and two have the same signs as the 1.56 and $-12.96$ percent estimates in the cited study, with different magnitudes. Those were finite simulations. Our figures bound long-run expectations at the specified parameter values. The first three rows use their original targets. The fourth uses the new target, which the supporting slopes identify as optimal.

## Convexity and one-sided slopes

Put $A(x)=\mathbb E(x-D)^+$, and let $X_t$ be available stock before demand. Start the count at the first arrival $X_1=U$. Projection gives
$$
 X_{t+1}=U+(X_t-D_t)^+-A(X_t).
 \tag{Y1}
$$
These stocks have expectation $U$. For $U>0$ the interval from zero to $x_*$ with $A(x_*)=U$ is invariant because $x-A(x)$ is nondecreasing. At $U=0$ stock stays zero. A common-demand coupling contracts expected absolute distance by a factor at most $1/2$. At starting points a distance $a$ apart the next difference is a variable in $[0,a]$ minus its mean. Its variance is at most $a^2/4$. In particular the expected Lipschitz costs converge and their averages have the same limit.

The convexity of projection cost in the target is established in [Van Jaarsveld and Arts, Theorem 5](https://arxiv.org/abs/2101.07519v4). We give a short proof for lead one to justify using finite-horizon supporting slopes. Let $F_j(U,x)$ be the expected sum of $A(X_t)$ over $j$ periods from stock $x$, extending (Y1) algebraically to all $x$. Start with $F_0=0$ and recurse
$$
 F_{j+1}(U,x)=A(x)+\mathbb E F_j(U,U+(x-D)^+-A(x)).
$$
Each $F_j$ is jointly convex and is nondecreasing and 1-Lipschitz in the second coordinate. To prove the last two statements, increase $x$ by $a\ge0$. For $b=A(x+a)-A(x)$ the next stock changes by a number in $[-b,a-b]$. By induction the next value function changes within the same bounds. Adding $b$ proves the claims.

For convexity mix two pairs $(U,x)$, using the same demand. Let $b$ now be the weighted average of the two immediate $A$ values minus $A$ at the mixture. This is nonnegative. The new next stock is at most the mixture of the two next stocks plus $b$, by convexity of the positive part. Monotonicity, the Lipschitz bound and joint convexity of $F_j$ give a future value at most the mixture of the future values plus $b$. The immediate term saves exactly $b$. This proves the induction.

Writing $p$ for the penalty with holding cost one, the mean cost over $j$ periods is therefore convex in $U$, since it is $(1+p)F_j(U,U)/j+p(1-U)$. It suffices to bound the left and right slopes at $U_0=5/2$ uniformly away from zero in opposite directions for large $j$. The supporting inequalities then pass to the average-cost limit. No differentiation of a stationary distribution is necessary.

## Why the best target is exactly $5/2$

At $U_0$ the reachable interval $[1/2,7/2]$ is invariant. There the three next stocks, in increasing demand order, are
$$
 11/4+z/4,\quad 9/4+z/4,\quad 11/4-3z/4,\qquad z=\min(x,3).
 \tag{Y2}
$$
At other targets use (Y1). For nonnegative $x$,
$$
 A(x)=3x/4-1/4+(1/2)(1/2-x)^++(1/4)(x-3)^+.
$$

Track on each finite demand history the one-sided derivative $v$ of the current stock with respect to $U$, starting from $v=1$. Each map is piecewise affine. At either side the derivative of the expectation is one since $\mathbb E X_t=U$. At a breakpoint use the slope on the side to which the stock moves. If $v=0$ the slope choice does not affect the next derivative.

**Right.** The right derivatives are in $[0,4/3]$. In fact the recursion on $1/2\le x<3$ gives $1+v/4$ or $1-3v/4$. At $x\ge3$ the new derivative is one. A derivative equal to zero at $1/2$ gives the same result by either branch. Thus the low hinge contributes zero on the right. Let $M_t=\mathbb E[v_t\mathbf1_{\{X_t\ge3\}}]$ on this side and $b_t=\Pr(X_t\ge3)$. A zero demand after $X_t\ge1$ or a middle demand after $X_t\ge3$ produces stock at least three and derivative at least one. For $t\ge2$, $\Pr(X_t\ge1)\ge3/4$ by (Y2). It follows that
$$
 M_{t+1}\ge b_{t+1}\ge 3/16+b_t/2.
$$
Every other contribution to $M$ is nonnegative and every stock of at least three comes from one of the two stated events. Hence $\liminf M_t\ge3/8$. The right slope of the expected carry has lower limit at least $3/4+(3/8)/4=27/32$.

**Left.** All derivatives lie in $[-5/16,7/4]$, with $v\le1$ at $x=1/2$. For the induction, on the interior below three use $1+v/4$ or $1-3v/4$. From $x>3$ the next derivative is one. At three, negative $v$ uses the constant branch of (Y2) when approaching from the left in $U$. Nonnegative $v$ uses its sloping branch. A next stock of $1/2$ requires the high demand at or above three, so its derivative is at most one. At $x=1/2$ and $v>0$ the left perturbation moves below $1/2$. There the recursions are $1+3v/4$ and $1-v/4$. These checks close the induction, and any arrival strictly above three has derivative at most $23/16$ since it follows a zero demand at $x>1$.

The low hinge's left derivative is nonpositive, and a tie at three cannot contribute positively to the left derivative of the high hinge. For $t\ge3$,
$$
 \Pr(X_t>1)\le13/16,\qquad \Pr(X_{t+1}>3)\le13/64.
$$
Indeed after a low or middle demand the stock is at least $19/8$, and a subsequent high demand brings it below one. A strict exceedance of three needs a zero demand after stock above one. Thus the upper limit for the left slope of expected carry is at most
$$
 3/4+(23/16)(13/64)/4=3371/4096.
$$

Consequently the two supporting slopes of average cost have strictly opposite signs whenever
$$
 \frac{3371}{725}<p<\frac{27}{5}.
 \tag{Y3}
$$
For example at $p=5$ the asymptotic upper bound for the left slope is $-127/2048$ and the lower bound for the right slope is $1/16$. For any fixed $U<U_0$ use the left supporting slope for the finite-period average and take a limit. For $U>U_0$ use the right slope. This proves strict optimality over every nonnegative target throughout (Y3).

## Optimizing the constant order

Write $S_k$ for cumulative demand over $k$ periods. For a stable constant order $r$ we use the [running-maximum identity](https://doi.org/10.1090/S0002-9947-1956-0079851-X),
$$
 H(r)=\sum_{k\ge1}\frac{1}{k}\mathbb E(kr-S_k)^+,\qquad
 C_{\rm COP}(r)=H(r)+5(1-r).
$$
The left and right derivatives of $H$ are the sums of $\Pr(S_k<kr)$ and $\Pr(S_k\le kr)$, respectively. For $0\le r\le0.73$,
$$
 \mathbb E e^{(r-D)/4}<0.972 .
$$
This follows by substitution, and the script checks it by bounding the positive exponential series through degree 13 and a geometric tail. Thus either derivative series after term 1,600 contributes less than $0.972^{1601}/(1-0.972)<10^{-17}$. The same bound works for $H$ itself since $r<1$. This also supplies the domination for termwise differentiation on the interior.

For $r=37/60$ direct summation using the coefficients of $(1+2z+z^6)^k/4^k$ gives
$$
 \begin{aligned}
 4.9960171895 &\le H'_-(r)\le 4.9960171896,\\
 5.0029797737 &\le H'_+(r)\le 5.0029797738 .
 \end{aligned}
$$
By convexity, the order is uniquely optimal. Stable orders above 0.73 are excluded by the same supporting inequality, and at or above the demand mean expected stock diverges. For each specified target solve $r+H(r)=U$ by bracketing this increasing function. The cost at a matched order is then $U+5-6r$. The [record](evidence/revisit.json) includes the rational brackets.

## Computing the projection values without simulation

The expected one-period cost given stock $x$ is $c(x)=6A(x)+5(1-x)$. Write $P_U$ for the kernel of (Y1). At targets $1/2$ and one the following table gives functions $B$ by linear interpolation. In each case,
$$
 c+P_U B-B=C
$$
throughout the invariant interval.

| Target | Knots | Values of $B$ in order | $C$ |
|:--|:--|:--|--:|
| $1/2$ | $0,1/2,1$ | $0,-3/2,-5/3$ | $7/2$ |
| $1$ | $0,1/2,1,5/3$ | $0,-389/230,-221/115,-125/69$ | $354/115$ |

Check the identity at the knots. Between consecutive knots each branch of (Y1) stays in one interpolation interval and is affine. This proves the identity everywhere. Telescope the bounded bias to obtain the exact cost.

For all four targets compute $P_U^{32} c$ as a continuous piecewise affine function. Starting with the kinks of $c$, split each demand branch interval at the preimages of the current knots and average the compositions. Use coefficients with a common denominator, multiplying it by 16 at every iteration. Endpoint values agree exactly between adjacent pieces. The minimum and maximum on the invariant interval bound every expected cost from 32 steps on by positivity of the kernel. Their spread is at most $5x_*/2^{32}$ by contraction, and we use the tighter actual extrema. For targets two and $5/2$ the last step uses 2,268 and 218 pieces, respectively.

The [rational checker](scripts/revisit.py) also compares the slopes at both sides with finite differences on 14,046 demand transitions through nine periods of the derivative calculation. These tests include exactly hitting the kinks. They are implementation checks. The proof of optimality uses the inequalities above for arbitrarily long horizons.

## Interpretation

The data-generating law and matched policy definition are those of the September working paper. The cost comparisons at the original targets are recalculations, with an infinite-horizon argument in place of simulation. The proposed additional findings concern the optimized comparison, the supporting slopes and the exact small-target identities. There is no disagreement with the exponential upper bounds as the lead time grows. The [opposite optimized sign](paper.md) in Theorem 1 uses a different three-point distribution and different prices.
