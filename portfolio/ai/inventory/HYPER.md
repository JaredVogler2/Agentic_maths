# A smooth decreasing density for which every fixed projection target loses

This supplement to the [inventory paper](paper.md) gives an explicit counterexample without atoms, jumps in the demand density or a large-parameter existence argument. The demand law and prices are fixed for **all positive integer leads**. The density is analytic, strictly positive and strictly decreasing on the positive half-line. We use the notation and the bias identity in the [projection analysis](VARIATION.md) and the optimal adaptation result in [Theorem 7](SMOOTH.md).

[Van Jaarsveld and Arts, Section 4](https://arxiv.org/abs/2101.07519v4) prove dominance by a projected target for exponential demand. [Moradi, Arts and Drent, Section 4](https://arxiv.org/abs/2504.10132v5) report simulations under mixed Erlang demand, including a setting where a specified projection target costs slightly more. The question here concerns a lower bound over **all** fixed targets on a single two-component mixture.

## The instance and result

Take independent demands from a mixture of two exponential laws with means and weights
$$
 a=1/3,\quad m=200,\quad w=1/10,\quad s=1-w=9/10.
$$
Thus for $x\ge0$,
$$
 \Pr(D>x)=w e^{-x/a}+s e^{-x/m}.
$$
Use unit holding cost and lost-sales penalty $p=H'(1)$, where $H(r)$ is the mean stationary stock at constant order $r$. Explicit formulas below give $p\approx0.11238341226$. Use the exact price in the theorem. The last section shows that the same demand law also works with integer holding and penalty costs $h=9$, $p=1$ and a different best constant order.

Use the same empty initialization, real nonnegative orders and limsup expected average cost as in Theorem 8. Let $B$ be the stationary stock at constant order one, $H=H(1)$ its mean and $P$ its transition kernel. Write $U=1+H$ and
$$
 G_L(y)=P^L\mathrm{id}(y)-H,\qquad Q_L=\mathbb E G_L(B)^2.
$$
Here $\mathrm{id}(y)=y$. Write $C_1=C_{\rm COP}(1,L)$.

**Theorem 11.** The unique best constant order is one. For every $L\ge1$,
$$
 \inf_{V\ge0} C_{\rm PIL}(V,L)-C_1 \ \ge\ Q_L/40000>0 .
\tag{H1}
$$
Let $\psi(t)=e^t(w/(1+at)+s/(1+mt))$ and let $\tau$ minimize $\psi$ on $t\ge0$. With $\rho=\psi(\tau)^2\approx0.019880$, both
$$
 \inf_{V\ge0} C_{\rm PIL}(V,L)-C_1
 \quad\text{and}\quad C_1-{\rm OPT}(L)
$$
have order $\Theta(\rho^L L^{-3})$ as $L\to\infty$. The factor $1/40000$ is a proof bound. This example concerns a low-service regime and gives no estimate of commercial savings.

The price and density meet the conditions of Theorem 7. Since $\psi'(1)>0$ and $\psi(2)<1$, its power is three. It gives the best constant order and the second rate. By (V2)–(V3), $Q_L\asymp \rho^L L^{-3}$ and the matched projection $V=U$ has absolute gap $O(Q_L)$. Thus the main task is the uniform **lower** comparison (H1).

## 1. A bias with an exponential correction

Put $\mu=wa+sm$, $c=\mu-1$, $k=wm+sa$ and
$$
 F(t)=(1-at)(1-mt)-e^{-t}(1-kt).
$$
Take $\zeta$ to be the root of $F$ between $2.9848368$ and $2.9848369$ and put
$$
 \beta=a+m-1/\zeta,\qquad \eta=(1-a\zeta)(m-1/\zeta),\qquad
 R=\mathbb E e^{-\zeta B}.
$$
The [rational checks](scripts/hyper.py) enclose the root, prove uniqueness on this interval and verify the numerical inequalities below with rational bounds on exponentials.

The stopped-walk survival sum $u$ and one-period expected cost plus bias $\mathcal A$ of (V8)–(V9) satisfy
$$
 1+u(y)=\frac{y+\beta-\eta e^{-\zeta y}}{c},\qquad
 1+p=\frac{H+\beta-\eta R}{c},\qquad
 c\mathcal A'(x)=x-U-\eta(e^{-\zeta(x-1)}-R).
\tag{H2}
$$
Indeed, substitute the proposed $u$ into $\mathbb E[\mathbf1_{\{D<x\}}(1+u(x-D))]$. For each component of mean $j=a,m$ the coefficient of $e^{-x/j}$ cancels by $j-\beta+\eta/(1-\zeta j)=0$. The remaining exponential uses $w/(1-a\zeta)+s/(1-m\zeta)=e^\zeta$. At $x=y+1$ this gives the survival recursion exactly. The solution is unique among functions of at most linear growth by iterating the recursion. On survival to $n$ the position is at most $y+n$ and the survival probability decays exponentially at each $y$. Averaging $u$ under stationarity gives $H'(1)$ by the argument following (S2). The derivative formula before (V9) yields (H2).

For explicit stock moments put $\pi_0=\Pr(B=0)$, $U_a=w\mathbb E e^{-(1+B)/a}$ and $U_m=s\mathbb E e^{-(1+B)/m}$. Mean lost demand is $c=a U_a+m U_m$ and $\pi_0=U_a+U_m$. Integrating the reflected exponential components gives
$$
 F(t)\mathbb E e^{-tB}=-t(c-tam\pi_0).
$$
Use the root and then differentiate there. This yields
$$
 \pi_0=c/(\zeta am),\qquad R=c/F'(\zeta).
$$
Unmet demand has second and third moments $2c\beta$ and $6c((a+m)\beta-am)$ by the same two components. Subtract the stationary second and third stock moments in the reflection update to get
$$
 H=\frac{\mathbb E(1-D)^2}{2c}-\beta,\qquad
 3c\,\mathbb E B^2=3H\mathbb E(1-D)^2+\mathbb E(1-D)^3+6c((a+m)\beta-am).
$$
In particular $0.078<H<0.080$, $0.112<p<0.113$, $\eta>1$, $0.899<\pi_0<0.900$ and $0.074<\mathbb E B^2<0.075$.

For any target $V\ge0$ use exact projection from empty and put
$$
 b=V-U,\qquad d_t=q_t-1,\qquad
 R_t=\mathbb E[e^{-\zeta J_t}\mid\mathcal F_{t-L}],\qquad
 f(d)=\frac{e^{-\zeta d}-1+\zeta d}{\zeta}.
$$
Thus $\mathbb E[J_t+q_t\mid\mathcal F_{t-L}]=V$ and the order change $d_t$ is known at placement. Use $[X]_n=n^{-1}\sum_{t=L}^{n-1}\mathbb E X_t$. Integrate (H2) between $J_t+1$ and $J_t+q_t$ and apply (V10). With $\Delta_n=C_n^{\rm PIL}(V)-C_1$,
$$
 c\Delta_n=b[d]_n-\tfrac12[d^2]_n+\eta[R_t f(d_t)-d_t(R_t-R)]_n+o_n(1).
$$
Since $\Delta_n=b-(1+p)[d]_n+o_n(1)$ by exact projection and stock balance,
$$
 \left(c+\frac b{1+p}\right)\Delta_n
 =\frac{b^2}{1+p}-\tfrac12[d^2]_n+
 \eta[R_t f(d_t)-d_t(R_t-R)]_n+o_n(1).
\tag{H3}
$$
For fixed lead and target the stock and outstanding orders are bounded by $V+L\mu$, so the terminal bias has vanishing average. No stationary initialization for the projected policy is assumed.

## 2. Sensitivity of two different forecasts

Put $p_0=\Pr(D<1)>0.099$, $G=G_L$, $Q=Q_L$ and $T_L(y)=P^L(e^{-\zeta\,\cdot})(y)-R$. We will use
$$
 0.06\,p_0^{2L}\le Q<0.0015,\qquad
 \|T_L(B)\|_2\le0.30\sqrt Q .
\tag{H4}
$$
The same-increment coupling in (V3) gives $G(y)-G(0)\ge y p_0^L$ from the event of $L$ demands below one. The atom at zero then gives $Q\ge\pi_0\mathbb E B^2 p_0^{2L}$ by Cauchy–Schwarz on $\{B>0\}$. For the upper bound $Q\le Q_1$ by conditional Jensen and stationarity. The slope at $x$ of $\mathbb E(x-D)^+$ is at most $w+sx/m$. Hence
$$
 \sqrt{Q_1}\le(w+s/m)\sqrt{\mathbb E B^2}+(s/m)\sqrt{\mathbb E B^4}.
$$
Use $\Pr(B>y)\le e^{-2y}$ by $\psi(2)<1$, giving $\mathbb E B^4\le24/16$.

Let $g_j(x)=\mathbb E e^{-\zeta(x-D)^+}$ for exponential demand of mean $j$, and let $g=wg_a+sg_m$. Integrating the derivatives gives
$$
 |g_a'(x)|\le\zeta(x/a)e^{-\zeta x}\le1/(ae),\qquad
 |g_m'(x)|\le1/m,\qquad \|g'\|_\infty<0.115 .
\tag{H5}
$$
For lead one, $g_a$ is decreasing, $g_a(1)\le(1+1/a)e^{-\zeta}$ and $G_1$ has slope at least $p_0$. Subtract $g_a(1)$ for the first variance bound and use independent copies for the Lipschitz bounds. Then
$$
 \frac{\|T_1(B)\|_2}{\sqrt{Q_1}}\le
 \frac{w(1+1/a)e^{-\zeta}\sqrt{(1-\pi_0)/\operatorname{Var} B}+s/m}{p_0}<0.30 .
$$

For two steps starting at $y$ let $E$ denote that the unreflected stock stays positive for both updates. Write $S_2=2-D_1-D_2$. By coupling and differentiating away from null ties,
$$
 G_2'(y)=\Pr(E),\qquad |T_2'(y)|=\zeta\mathbb E[e^{-\zeta(y+S_2)}\mathbf1_E].
$$
In the numerator, two small-mean components contribute at most $w^2\zeta(2+y)^2e^{-\zeta(2+y)}/(2a^2)$ by integrating over $D_1+D_2<2+y$ and using $1/a>\zeta$. This is largest at $y=0$. A large-mean first component and a small-mean second contribute at most $w s e^{-\zeta}(1+1/\zeta)/(ma)$ by bounding the first density by $1/m$ and integrating the bound in (H5) at $1+z$ over intermediate stocks $z\ge0$. A large-mean final component contributes at most $(s/m)\Pr(D_1<1+y)$ by (H5). Divide by $\Pr(E)\ge p_0\Pr(D_1<1+y)\ge p_0^2$ to obtain
$$
 \frac{|T_2'(y)|}{G_2'(y)}
 \le\frac{2w^2\zeta e^{-2\zeta}/a^2+w s e^{-\zeta}(1+1/\zeta)/(ma)}{p_0^2}
 +\frac{s}{m p_0}<0.20.
$$
Thus $0.20\, G_2\pm T_2$ are nondecreasing. Applying the monotonicity-preserving kernel $P^{L-2}$ and taking independent copies proves (H4) for all $L\ge2$.

## 3. Uniform control for arbitrary targets below $4/3$

Write $\ell(y)=\mathbb E[(y-D)^++p(D-y)^+]$. Direct integration gives
$$
 \ell(4/3)-C_1>0.00005,\qquad
 \ell(y)=y-\mu+(1+p)(wa e^{-y/a}+sm e^{-y/m}).
$$
Since $\ell(U)\le C_1$ and $U<4/3$, convexity and $\mathbb E(J_t+q_t)=V$ exclude every $V\ge4/3$ from violating (H1). For the rest of the proof assume $0\le V\le4/3$. Then $|d_t|\le1$.

Couple $J_t,B_t$ and a stationary comparison stock $W_t$ at constant order $4/3$ using the same demands and common comparison prehistory. Thus $J_t,B_t\le W_t$. Set $A_t=J_t-B_t$ and $S_t^*=A_t+d_t$. Along any subsequence on which the average costs approach their limsup take a further subsequence with the necessary squared averages converging. Write $\|X\|$ for the square root of the corresponding limit of $[X^2]_n$, and put
$$
 D_*=\|d\|,\qquad N=\|e^{W/20}S^*\|,\qquad Y=\sqrt{Q+b^2}.
$$
These limits are finite because $\Pr(W_t>y)\le e^{-2y}$, using $\psi_*(t)=e^{t/3}\psi(t)$ and $\psi_*(2)<1$. Only finitely many limits are used. Shifting any average by a fixed number of dates preserves its limit.

The projection identity and a conditional last-step bound give
$$
 Y\le D_*+0.106N .
\tag{H6}
$$
Indeed $b-G(B_{t-L})=d_t+\mathbb E[A_t\mid\mathcal F_{t-L}]$. A discrepancy can survive the previous update only if $W_t>0$. Given $\mathcal F_{t-1}$, this has probability at most $w+s(W_{t-1}+4/3)/m\le0.106e^{W_{t-1}/20}$. Its magnitude is at most $|S_{t-1}^*|$. Apply the tower property and conditional Jensen. The same projection identity and reflection give $D_*\le2Y$ by (V6) with $G$ replaced by $G-b$.

For the weighted norm, use $\psi_*(0.1)<0.16$. On the survival event $W_{t+1}=W_t+4/3-D_t$, so
$$
 \|e^{W/20}A\|\le0.4N.
$$
For the order contribution, condition at placement and use the suffix formula as in (V4). Since $\mathbb E e^{0.1W}\le20/19$,
$$
 \mathbb E[e^{0.1W_t}d_t^2]
 \le1.41\mathbb E d_t^2+\tfrac{20}{19}(0.16e^{-15.2})^L .
$$
Indeed, the conditional moment is bounded by $20/19+e^{0.1W_{t-L}}\psi_*(0.1)^L$. Below $W_{t-L}=8L$ use $20/19+0.16e^{0.8}<1.41$. Above this threshold use $d_t^2\le1$ and integrate the exponential tail. By (H4) the last term is below $0.009^2Q$ for every positive lead. Thus
$$
 N\le0.4N+1.19D_*+0.009\sqrt Q .
$$
Substitute (H6) to get $N\le2.01D_*$, $Y\le1.22D_*$ and $\|S^*\|\le D_*+0.4N\le1.81D_*$.

Finally, subtract the forecast of $e^{-\zeta B_t}$ conditional on placement from that of $e^{-\zeta J_t}$. Condition first at $t-1$ and use (H5) on the available stocks, which differ by $S_{t-1}^*$. Together with (H4) this yields
$$
 \|R_t-R\|\le0.115\|S^*\|+0.30\sqrt Q\le0.575D_*.
\tag{H7}
$$

## 4. A positive cost balance

Conditional on $\mathcal F_{t-L}$, the mean of $J_t$ is $V-q_t\le V$. If $y$ is the previous available stock, $\mathbb E(y-D)^+\ge w(y-a)$. Thus the conditional mean of that previous available stock is at most $V/w+a$. The high-mean exponential component alone and Jensen give
$$
 R_t\ge\Pr(J_t=0\mid\mathcal F_{t-L})\ge s\exp[-(V/w+a)/m]>0.84.
$$
The function $f(d)/d^2=\zeta\int_0^1(1-u)e^{-\zeta u d}\,du$ with its continuous extension at zero is decreasing. It exceeds $1.29$ for $d\le0.15$ and $1.099$ for $d\le1/3$.

For $V\le1.15$ every $d_t\le0.15$. Use (H7), Cauchy–Schwarz and $\eta>1$ in (H3). The right side in the limit is at least
$$
 \big(0.84\cdot1.29-0.575-1/2\big)D_*^2>0.008D_*^2.
$$
For $1.15\le V\le4/3$ every $d_t\le1/3$, while $b>0.07$. Since $D_*\le2Y$, the right side divided by $D_*^2$ is at least
$$
 \frac{0.07^2}{4\cdot1.113(0.0015+0.07^2)}
 +0.84\cdot1.099-0.575-1/2>0.008 .
$$
In either case $Y\le1.22D_*$ and $0<c+b/(1+p)<180$ give (H1). $\square$

## Adding deterministic demand

A guaranteed base of $t\ge0$ units of demand can be added in each period. Replace the constant order by $t+1$ and shift each target $V$ to $t+V$. From empty, the forecast and stock dynamics after the first delivery are then identical, with all orders increased by $t$. This follows by induction from attainability of each unshifted projection. Targets below $t$ leave no stock and cost at least $p\mu>C_1$ since $p>H$. Thus the all-target sign persists. The density of the **unshifted** example is analytic on the entire positive half-line. The shifted density starts at the new deterministic floor.

The [rational audit](scripts/hyper.py) and [output](evidence/hyper.json) check the price, moment formulas and inequalities with explicit exponential enclosures. An additional 198 two-point forecast calculations compare the integrated bias against direct stock integrals. The forecast laws need not all be reachable. They use constructed demand laws. The argument for every lead is analytic.


## The same law with integer holding and penalty costs

The example can also use **$h=9$ and $p=1$**, keeping the original means $1/3$ and $200$ and weights $1/10$ and $9/10$. In the original units the optimal constant order $r_*$ now satisfies
$$
 0.9473134304787<r_*<0.9473134304788.
$$
Both strict cost comparisons and the power three persist. The exponential base now uses $e^{tr_*}\mathbb E e^{-tD}$ in place of $\psi(t)$.

Here are the changes needed to verify this assertion. Express inventory in units of a candidate order $r$ and cost in units of $9r$. The normalized comparison order is then one, and the normalized component means in (H2) are $a=1/(3r)$, $m=200/r$. The derivative of the original mean stock at $r$ equals the derivative of normalized mean stock at one. The [endpoint checks](scripts/hyper_price.py) give values strictly below and above $1/9$, respectively, at the two endpoints displayed above. By convexity, differentiability and strict local convexity this determines the unique order $r_*$. Set $r=r_*$ in the normalization. The enclosed root $\zeta$ now lies between $2.82508812107$ and $2.82508812109$. No use of a rounded price or order is required.

The same [check and record](evidence/hyper_price.json) bound all constants over the enclosing interval. In the proof use $H<0.08$, $\eta>1.24$, $0.900<\pi_0<0.901$, $0.072<\mathbb E B^2<0.073$ and $p_0>0.098$. In (H4) replace $0.30$ by $0.327$, with the two-step derivative bound $0.220$ replacing $0.20$. In (H5) use $0.109$ in place of $0.115$. The estimates through (H6), including $N\le2.01D_*$, are unchanged. Thus (H7) holds with $0.597$ replacing $0.575$. The two lower bounds on $f(d)/d^2$ become $1.232$ and $1.056$. The final lower bounds after division by $D_*^2$ are at least
$$
 1.24(0.84\cdot1.232-0.597)-1/2>0.042,\qquad
 \frac{0.07^2}{4\cdot1.113(0.0015+0.07^2)}
 +1.24(0.84\cdot1.056-0.597)-1/2>0.031 .
$$
The coefficient multiplying the cost gap in (H3) is now below $190$. This proves (H1) in normalized quantities. Multiply the resulting cost gap by $9r_*$ to return to the original units.


The strict inequalities for the integer-cost variant also persist throughout some open neighborhood of the component means, mixing weight and price ratio. Indeed the stock slope given by (H2) is continuous in these parameters and the candidate order near $r_*$, since the enclosed root of $F$ is simple. This slope is strictly increasing in the order by the first summand of the running-maximum formula in Theorem 7. The optimal order therefore varies continuously by bracketing. After normalization, the bounds used in the integer-cost comparison have strict margins, including $w+s(4/3)/m<0.106$. A finite intersection of these neighborhoods suffices for all leads. No radius of robustness is claimed.


## Size of the effect in a numerical check

For lead one, set $A(y)=\mathbb E(y-D)^+$. For a target $V>0$ the transition in available stock is
$$
 Y'=V+(Y-D)^+-A(Y),\quad 0\le Y\le y_{\max},\qquad A(y_{\max})=V .
$$
This interval is invariant since $y-A(y)$ is nondecreasing. The common-demand coupling contracts expected absolute distance by a factor at most $1/2$. For starting points a distance $t$ apart the next difference is a variable on $[0,t]$ minus its mean. Its variance is at most $t^2/4$.

The [optional calculation](scripts/phase_numeric.py) uses NumPy 2.3.5 and SciPy 1.17.0. It estimates the constant-order stock and slope with the partial-sum series and checks them against (H2). It computes the projection cost on Chebyshev nodes by integrating the transition, including its atom, with 65 iterations. It checks 40 and 64 nodes at two targets, the matched one and a numerical choice found by a grid search and bounded local search. The [output](evidence/phase_numeric.json) includes the [sum example](IFR.md) too. Run from the study folder with a single BLAS thread.

~~~sh
python -B scripts/phase_numeric.py
~~~

| Demand and constant order | Ratio $p/h$ | Cost difference divided by constant cost |
|:--|--:|--:|
| Mixture, 1 | 0.11238341 | $+1.61\cdot10^{-7}$ |
| Mixture, $r_*$ | $1/9$ | $+1.71\cdot10^{-7}$ |
| Sum, $a=1/16$, $m=1$, $r=1/4$ | 0.26155971 | $-6.13\cdot10^{-4}$ |

These are floating-point estimates for the searched targets. The bounds for the truncated partial-sum series do not bound interpolation or optimization error. In particular the second row is a mathematically strict comparison with a tiny numerical effect. The best constant order there supplies about 0.53 percent of mean demand. Neither the low service rate nor the size of the penalty should be generalized.
