# Dominance under a strictly increasing failure rate without an exponential upper tail

This supplement uses the setting of the [projection analysis](VARIATION.md). It gives a class of non-memoryless laws with a strict sign at every positive lead. The comparison concerns a matched target, and the price ratio plays no role in the sign.

[Van Jaarsveld and Arts, Section 4](https://arxiv.org/abs/2101.07519v4) give the exponential-demand comparison. The two-phase calculation below uses their policy and the general bias framework discussed there in Section 7.4. A sum of two exponentials and a random mixture of them can behave differently. See the [mixture counterexample](HYPER.md).

**Theorem 12.** Let demand be the sum of two independent exponential random variables of means $a$ and $m$, with independent draws each period. Fix a constant order $r$ with
$$
 0<4a\le r\le m/4 .
$$
Set $U=r+H(r)$. Then for all positive costs $h,p$ and every positive integer lead $L$,
$$
 C_{\rm COP}(r,L)>C_{\rm PIL}(U,L).
$$
The gain has order $\Theta(s_L)$ in the notation of Theorem 8. If $p/h=H'(r)$, the same order holds for the best constant order versus the infimum over all fixed projection targets by Theorem 7.

The density $(e^{-x/m}-e^{-x/a})/(m-a)$ is smooth and positive for $x>0$. Its failure rate
$$
 \frac{1-\exp[-(1/a-1/m)x]}{m-a\exp[-(1/a-1/m)x]}
$$
is strictly increasing, so no interval extending to infinity has an exponential residual distribution. We prove a sufficient condition for this family. No general claim about all increasing failure rates is made.

## Proof

Scale quantities to make $m=1$. Write $H=H(r)$, $c=1+a-r$, and use $h=1$, $p=H'(r)$ for now. As in (V7), the matched policy's excess cost at any other fixed prices scales in direct proportion to $h+p$, by the mean order identity. All limits below take the horizon to infinity at fixed lead first.

### Bias for two consecutive phases

Let $\zeta$ be the unique solution of
$$
 (1-a\zeta)(1-\zeta)=e^{-r\zeta},\qquad \zeta>1/a,
$$
where the left side increases from zero and the right side decreases. Put $\beta=a+1-1/\zeta$, $\eta=-e^{-r\zeta}/\zeta$ and $R=\mathbb E e^{-\zeta B}$. For the survival sum $u$ and expected cost plus bias $\mathcal A$ of (V8)–(V9),
$$
 1+u(y)=\frac{y+\beta-\eta e^{-\zeta y}}c,\qquad
 c\mathcal A'(x)=x-U-\eta(e^{-\zeta(x-r)}-R).
\tag{I1}
$$
To verify this, integrate the proposed $1+u(x-D)$ on $D<x$ using the two exponential densities with signed coefficients $-a/(1-a)$ and $1/(1-a)$. For each mean $j=a,1$, the coefficient $j-\beta+\eta/(1-j\zeta)$ vanishes. The remaining term uses
$$
 \frac{-a/(1-a)}{1-a\zeta}+\frac{1/(1-a)}{1-\zeta}
 = e^{r\zeta}.
$$
At $x=y+r$ this gives the survival recursion for $u$. Iterating it gives uniqueness among functions of at most linear growth, since survival to $n$ has exponentially small probability at fixed $y$ and the surviving stock is at most $y+nr$. Use $p=\mathbb E u(B)$ and the derivative formula before (V9) to get (I1).

Write $d_t=q_t-r$, $R_t=\mathbb E[e^{-\zeta J_t}\mid\mathcal F_{t-L}]$ and $f(d)=(e^{-\zeta d}-1+\zeta d)/\zeta\ge0$. Here $\eta<0$. Integrate (I1) as in (V10) using $\mathbb E[J_t+q_t\mid\mathcal F_{t-L}]=U$. For $\Delta_n=C_n^{\rm PIL}-C_{\rm COP}$ this gives
$$
 c\Delta_n=-\tfrac12[d^2]_n+\eta[R_t f(d_t)-d_t(R_t-R)]_n+o_n(1)
 \le-\tfrac12[d^2]_n+|\eta|\sqrt{[d^2]_n[(R_t-R)^2]_n}+o_n(1).
\tag{I2}
$$
The stock bound at fixed lead after (V6) makes the terminal bias negligible.

### Uniform comparison of stock forecasts

Use $B$ for stationary stock at order $r$ and $P$ for its kernel. Put $G=P^L\mathrm{id}-H$, $Q=\mathbb E G(B)^2$ and $p_0=\Pr(D<r)$. Since demand dominates a mean-one exponential, $B$ is dominated by its exponential-demand counterpart. Thus $\pi_0=\Pr(B=0)\ge1-r\ge3/4$ and
$$
 U\le r+\frac{r^2}{2(1-r)}\le7r/6
$$
by the exponential example of Theorem 7. In particular $|d_t|\le r$. Conditioning on the short phase gives
$\Pr(D<x)\ge (1-x/2)(x-a)$ for $a<x\le r$, using $1-e^{-v}\ge v(1-v/2)$ on the positive part of the remaining interval. Consequently $p_0\ge0.65r$ and $\Pr(D<r/2)\ge15r/64$. As in (V3), $G(y)-G(0)\ge y p_0^L$. The mass at zero and the one-step lower bound on stock then yield
$$
 Q\ge\pi_0\mathbb E B^2 p_0^{2L}
 \ge0.04r^3(0.65r)^{2L}.
\tag{I3}
$$

Set $g(y)=\mathbb E e^{-\zeta(y-D)^+}$. This function is 1-Lipschitz since the density is bounded by one and $\int_0^y \zeta e^{-\zeta(y-x)}dx\le1$. By contrast, $P\mathrm{id}$ has slope at least $p_0$. Thus $P\mathrm{id}/p_0\pm g(\cdot+r)$ are nondecreasing. Apply $P^{L-1}$, which preserves monotonicity, and take independent copies of $B$ to obtain
$$
 \|P^L(e^{-\zeta\,\cdot})(B)-R\|_2\le \sqrt Q/p_0 .
\tag{I4}
$$

### A weighted estimate uniform in the lead

Couple the actual stock $J_t$ and comparison $B_t$ below a stationary stock $W_t$ at constant order $7r/6$ on common demands. Write $\psi_*(t)=\mathbb E\exp(t(7r/6-D))\le e^{7rt/6}/(1+t)$. For $\xi_*=7/(4r)$, $\psi_*(\xi_*)\le e^{49/24}/8<1$, so $\Pr(W_t>y)\le e^{-\xi_* y}$ for $y\ge0$. Also $\psi_*(1/4)<0.861$.

Let $\|X\|$ denote the square root of the limit of $[X^2]_n$ on a subsequence attaining the limsup cost and refined so the finitely many needed second moments converge. Their boundedness follows from the tail of $W$. Put
$$
 A_t=J_t-B_t,\quad S_t^*=A_t+d_t,\quad
 N=\|e^{W/8}S^*\|,\quad D_*=\|d\|.
$$
A discrepancy at the next update requires $W_t+7r/6-D_t>0$, in which case the magnitude is at most $|S_t^*|$ and $W_{t+1}=W_t+7r/6-D_t$. Conditional expectation gives
$$
 \|e^{W/8}A\|\le\sqrt{0.861}\,N<0.928N
$$
whenever $N>0$. By (V5), $\sqrt Q\le D_*+0.928 N$.

For the order term, condition at placement. As in (V4) the exponential moment of $W_t$ at $1/4$ is bounded conditionally by $28/27+e^{W_{t-L}/4}(0.861)^L$. Split at $W_{t-L}=3+0.55L$. Below that threshold use $0.861 e^{0.55/4}<1$. On the complement integrate the tail using $|d_t|\le r$. Thus
$$
 \mathbb E[e^{W_t/4}d_t^2]\le (28/27+e^{3/4})\mathbb E d_t^2+
 \frac{28}{27}r^2 e^{-3\kappa}(0.861 e^{-0.55\kappa})^L,
 \qquad \kappa=\frac{7}{4r}-\frac14 .
$$
The last term is at most $0.0005^2Q$ by (I3). Indeed $e^{-3\kappa}/r$ and $e^{-0.55\kappa}/r^2$ are increasing on $0<r\le1/4$ by differentiation. At $r=1/4$, $(28/27)e^{-3\kappa}/(0.04 r)<0.0005^2$ and $0.861 e^{-0.55\kappa}/(0.65r)^2<1$.

Taking norms gives $N\le0.928N+1.78 D_*+0.0005\sqrt Q$. With the bound on $\sqrt Q$ this implies $N\le25D_*$ and $\sqrt Q\le25D_*$. In particular $D_*>0$ by (I3). Subtract the forecast of $e^{-\zeta B_t}$ from the actual forecast at placement. Condition first at $t-1$ and use the Lipschitz bound on $g$, since the previous available stocks differ by $S_{t-1}^*$. Then use (I4) to get
$$
 \|R_t-R\|\le N+\sqrt Q/p_0
 \le25(1+1/(0.65r))D_*.
$$
Finally $|\eta|<a e^{-r/a}\le r e^{-4}/4$, so the second term of (I2) has limiting upper bound
$$
 \frac{25e^{-4}}4\big(1/4+1/0.65\big)D_*^2<0.21D_*^2.
$$
Thus $c\limsup_n\Delta_n\le-0.29D_*^2<0$. Since $D_*^2\ge Q/625$ and $Q\asymp s_L$ by (V3), this also gives the lower order bound. The opposite order bound follows from (V2) and bounded density. Transfer prices as explained above. $\square$

The [rational checks](scripts/ifr.py) and [record](evidence/ifr.json) verify the uniform numerical estimates and selected identities for the two-phase bias.
