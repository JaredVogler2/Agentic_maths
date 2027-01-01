# When a projected target helps and when it hurts

This supplement uses the definitions, exact projection identity and Theorem 8 in the [projection analysis](VARIATION.md). Write $H=H(r)$, $c=\mu-r>0$ and $U=r+H$. The matched target $U$ does not depend on the costs. The result extends the sign comparison of [van Jaarsveld and Arts, Section 4](https://arxiv.org/abs/2101.07519v4) to a class with an exponential upper tail. Their quadratic comparison for exponential demand is a special case. The argument uses two stock moments and identifies the correction for the distribution below $r$. For a different range of tail means we prove that the best constant order is strictly cheaper than the infimum over all fixed projection targets at every positive integer lead. Both signs occur under the density assumptions of Theorem 7.

## An exact comparison and a sufficient condition for dominance

Assume the setting of Theorem 8. Suppose the conditional excess $D-r$ given $D>r$ is exponential of mean $m>0$. For $y\ge0$ define
$$
T(y)=\tfrac12\mathbb E[((D-y)^+)^2]-m\,\mathbb E[(D-y)^+].
$$
This is zero for $y\ge r$. Set $Y_t=J_t+q_t$ and $d_t=q_t-r$ under the matched projection. For every lead $L\ge1$ and all fixed $h,p>0$,
$$
 C_{\rm COP}(r,L)-C_{\rm PIL}(U,L)
 =\frac{h+p}{2(H+m)}\liminf_{n\to\infty}[d^2+2T(Y)]_n .
\tag{T1}
$$

Suppose in addition that for some $0\le\kappa<1$,
$$
 2T(y)\ge-\kappa(r-y)^2\qquad(0\le y<r).
\tag{T2}
$$
Then the matched projection is **strictly cheaper** at every positive integer lead, and
$$
 C_{\rm COP}(r,L)-C_{\rm PIL}(U,L)=\Theta(s_L)
\tag{T3}
$$
as $L\to\infty$, with $s_L=\rho^L L^{-a}$ as in Theorem 8. Under the additional density and price conditions of [Theorem 7](SMOOTH.md), the order in (T3) also holds when both policy classes are optimized. Indeed this projection gives a lower bound for that gain, and full adaptation gives an upper bound. The exact identity (T1) refers to the specified projection.

## Proof

Conditional on $B$ in the stationary constant-order system, the unmet demand $W=(D-B-r)^+$ satisfies $\mathbb E[W^2\mid B]=2m\mathbb E[W\mid B]$. At stationarity $\mathbb E W=c$. Since $((B+r-D)^+)^2=(B+r-D)^2-W^2$, the second moment gives
$$
 2c(H+m)=\mathbb E[(D-r)^2].
\tag{T4}
$$
All moments here are finite by the upper tail assumption and (S2) of Theorem 7.

Exact projection implies $\mathbb E[Y_t\mid\mathcal F_{t-L}]=U$. Since $d_t$ is known at placement, $J_t+r=Y_t-d_t$ implies
$$
\mathbb E J_t=H-\mathbb E d_t,\qquad
\mathbb E Y_t^2
=\mathbb E(J_t+r)^2+2U\mathbb E d_t-\mathbb E d_t^2 .
$$
Unmet demand $W_t=(D_t-Y_t)^+$ now satisfies
$$
\mathbb E W_t=c-\mathbb E d_{t+1},\qquad
\mathbb E W_t^2=2m\mathbb E W_t+2\mathbb E T(Y_t).
$$
Use independence of $D_t$ from $Y_t$ in the second identity. Substitute in $\mathbb E J_{t+1}^2=\mathbb E(Y_t-D_t)^2-\mathbb E W_t^2$ and cancel the constant terms by (T4). This gives
$$
\mathbb E[J_{t+1}^2-J_t^2]
=2H\mathbb E d_t+2m\mathbb E d_{t+1}
 -\mathbb E[d_t^2+2T(Y_t)].
$$
At fixed $L$, stock plus outstanding orders at placement is bounded by $U+L\mu$, by exact projection and conditional stock balance. Sum, divide by $n$, and use (V7), or simply $\mathbb E J_{t+1}=H-\mathbb E d_{t+1}$ and the first-moment formula for $W_t$. The limsup cost makes the gain a liminf. This proves (T1).

For $y<r$ put $v=r-y$. The part of $2T(y)$ on $D>r$ is $v^2\Pr(D>r)$ by the exponential moments. On $y<D\le r$ we have $(D-y)^2-2m(D-y)\le v^2$. Thus $2T(y)\le v^2$. Also $(r-Y_t)^+\le d_t^-$. Together with (T2),
$$
 (1-\kappa)d_t^2\le d_t^2+2T(Y_t)\le 2d_t^2.
$$
Theorem 8 gives (T3).

To see strictness even for small $L$, choose $b>0$ with $\omega=\Pr(D\le r-2b)>0$. Choose an integer $k$ with $kb>U+L\mu$. In any block of $k$ periods starting at or after $L$, the event of $k$ such demands has probability $\omega^k$. On this event at least one arrival in the block must be below $r-b$. Otherwise the stock grows by at least $kb$, contradicting the stock bound. Using disjoint blocks gives $\liminf_n [d^2]_n\ge b^2\omega^k/k>0$. This completes the proof. $\square$

## Conditions and examples

One sufficient condition for (T2) with $\kappa=0$ is mean residual demand at least $m$ below $r$. Indeed,
$$
 T(y)=\int_y^r\left(\mathbb E[(D-s)^+]-m\Pr(D>s)\right)ds .
$$
This follows by integration, also in the presence of atoms. It applies, for example, for an absolutely continuous distribution whose hazard is at most $1/m$ below $r$ and is constant $1/m$ above it. A different sufficient condition, allowing a negative correction, is an absolutely continuous law on $[0,r]$ with density bounded there by $C$ and $mC<1+\Pr(D>r)$. The negative part in the contribution from $y<D\le r$ is bounded above by $2m C\int_y^r (s-y)\,ds=m C(r-y)^2$.

**Example.** Set $r=m=1$. With probability $w$ draw demand uniformly on $[0,1]$ and otherwise draw one plus an independent mean-one exponential. For $0<w<2/3$ we have
$$
 c=1-3w/2,\qquad
 2T(y)=(1-2w)v^2+\tfrac{w}{3}v^3,\qquad
 v=(1-y)^+ .
$$
Thus (T2) holds with $\kappa=(2w-1)^+$. For $w>1/2$ the correction is strictly negative just below one, so positivity of the correction is unnecessary.

For $w=1/2$ the density is continuous at one. Equation (T4) gives $H=4/3$ and $U=7/3$. At the first downward crossing from any $y\ge0$, the mean overshoot is one. Wald's identity applies since the expected crossing time is finite by (S2). Thus $u(y)=(y+1)/c-1$, and the price in Theorem 7 is $p/h=\mathbb E u(B)=25/3$. The transform and correction are
$$
 \psi(t)=\frac{e^t-1}{2t}+\frac{1}{2(1+t)},\qquad
 2T(y)=\frac{((1-y)^+)^3}{6}.
$$
Since $\psi'(3/10)>0$ and $\psi(3/5)<1$, we have $\tau<3/10<\xi/2$. The matched projection therefore improves on the best constant order by $\Theta(\psi(\tau)^{2L}L^{-3})$ at this price. The resulting sign holds for every positive integer lead.

The [moment checks](scripts/tail.py) and [record](evidence/tail.json) verify the algebra by rational integration in the uniform and exponential mixture family. The 4,455 conditional moment checks and 915 correction checks span 15 laws. The correction is strictly negative in 144 conditional cases. These calculations do not assume a stationary distribution for the projected policy. Outside (T2) one additional two-point forecast gives a negative conditional value for the bracket in (T1). We next show that a reversal can persist in the long-run cost of a feasible system.

## A fixed density for which even the best target loses at every lead

Keep the mixture weights equal, with one component uniform on $[0,1]$ and the other $1+\mathrm{Exp}(\mathrm{mean}\ m)$. We now let $m$ be a large **fixed** number. Put $r=h=1$ and
$$
 c=(m-1/2)/2,\qquad H=\frac12+\frac{5}{12(m-1/2)},\qquad
 U=1+H,\qquad p=\frac{H+m}{c}-1 .
\tag{T5}
$$
Equation (T4) gives the stated $H$. The same overshoot argument gives $u(y)=(y+m)/c-1$, so $p=H'(1)$. These laws have a bounded density strictly bounded away from zero around one, with a jump there. For each fixed $m$ the hypotheses of Theorem 7 hold. No uniform lower bound on the densities as $m$ varies is asserted.

**Reversal theorem.** For all sufficiently large $m$, the best constant order costs strictly less than the infimum over all fixed projection targets at every positive integer lead. As $L$ tends to infinity at fixed such $m$,
$$
 \inf_{V\ge0} C_{\rm PIL}(V,L)-C_{\rm COP}(1,L)
 =\Theta(s_L),\qquad
 C_{\rm COP}(1,L)-{\rm OPT}(L)=\Theta(s_L).
\tag{T6}
$$
The power in $s_L$ is $3$. Indeed
$\psi(t)=(e^t-1)/(2t)+1/(2+2mt)$, $\psi'(3/10)>0$ and $1<\xi<2$ for $m\ge100$. The second comparison follows from Theorem 7. It is the **optimized** first comparison and its strict sign at finite lead that require proof. For the explicit choice $m=10^8$ we also show below that the matched target loses at every lead and that every target loses at lead one. The all-lead result over every target uses a sufficiently large, unspecified $m$.

### Uniform controls

Throughout the proof use $m\ge10^4$, writing $Q=\mathbb E G_L(B)^2$ for the squared stock forecast in (V3) at order one. Let $K(b)=G_L(b)-G_L(0)=\mathbb E(b-D_L^{\max})^+$, so $G_L$ is convex and nondecreasing with $G_L(0)\le0$. Since $D\le1$ with probability $1/2$, we have $K(b)\ge b\,2^{-L}$ for $b\ge0$. Also $\pi_0=c/m\ge1/3$ because the constant-order system loses an average $m$ units conditioned on a stockout. By (S2), $e^{-2(b+1)}\le\Pr(B>b)\le e^{-b}$. Cauchy–Schwarz on $\{B>0\}$ gives
$$
 2\ge\mathbb E B^2\ge Q=\operatorname{Var} K(B)
 \ge\pi_0\mathbb E K(B)^2\ge4^{-L}/12,\qquad
 \mathbb E[(G_L(B)^+)^2]\ge Q/10 .
\tag{T7}
$$
For the last bound use $\mathbb E G_L(B)^+\ge\pi_0\mathbb E K(B)$ and $G_L(B)^-\le\mathbb E K(B)$. At each fixed $m$, $Q\asymp s_L$ by (V3).

For an arbitrary projection target $V\ge0$ let $a=V-U$ and continue to write $d_t=q_t-1$, $Y_t=J_t+q_t$. Exact projection works also at this target. The calculation of (T1) with $\mathbb E Y_t=U+a$ adds $-2ca+2a\mathbb E d_t$ to the one-step second moment difference. The cost excess now has first-moment expression $a-(1+p)[d]_n+o_n(1)$. Therefore
$$
 C_{\rm PIL}(V,L)-C_{\rm COP}(1,L)
 =\frac{H+m}{2c(H+m+a)}
 \left(\frac{2c}{H+m}a^2-\liminf_n[d^2+2T(Y)]_n\right).
\tag{T8}
$$
Here and below, $o_n(1)$ vanishes at fixed parameters and lead. With $z_t=d_t^-$ and $Z_t=(B_t-J_t)^+$, the shifted versions of (V5) and (V6) give
$$
 (G_L(B_{t-L})-a)^+\le z_t+\mathbb E[Z_t\mid\mathcal F_{t-L}],
 \qquad \limsup_n[d^2]_n\le4(Q+a^2).
\tag{T9}
$$
Indeed replace $G_L$ in those identities by $G_L-a$, whose second moment under stationarity is $Q+a^2$.

For $v=(1-y)^+$ the correction satisfies
$$
 2T(y)=(1-m)v^2/2+v^3/6\le -m v^2/3 .
$$
Suppose $V\le6$. Given pre-demand history at $t-L$, the expected value of $J_t$ is $V-q_t\le V$. The preceding stock $Y_{t-1}$ satisfies
$\mathbb E[J_t\mid Y_{t-1}]\ge Y_{t-1}/2-1/4$
from the uniform component, also conditionally on that history because $t-L\le t-1$. Thus the conditional mean of $Y_{t-1}$ is at most $2V+1/2\le12.5$. With conditional probability at least $1/2$ it is at most $25$. The independent final demand is at least $25$ with probability $\tfrac12e^{-24/m}>1/3$. It follows that $\Pr(J_t=0\mid\mathcal F_{t-L})\ge1/6$. On this event $(1-Y_t)^+=z_t$, which was known at placement. Consequently
$$
 [d^2+2T(Y)]_n\le [d^2]_n-(m/18)[z^2]_n .
\tag{T10}
$$

For precise control of $Z_t$ choose any $x\ge20$ and $\lambda=1/(3x)$. For every sufficiently large $m$ depending on $x$ we have $\psi(\lambda)\le0.52$ by the explicit transform. In particular this holds at $x=20$ for $m\ge10^4$. With $z_i\le1$, split the conditional moment in (V4) at $B_{i-L}=xL$ to get
$$
 \mathbb E[z_i^2e^{\lambda B_i}]
 \le3\mathbb E z_i^2+2e^{-(x-1)L}.
$$
Indeed $e^{\lambda x}\psi(\lambda)<1$, $\mathbb E e^{\lambda B}\le1/(1-\lambda)$ and the tail integral of $e^{\lambda B}$ above $xL$ is at most $e^{-(1-\lambda)xL}/(1-\lambda)$. The geometric weights in (V4) sum from lag one to less than $3$ because $\sqrt{0.52}<3/4$. The initial term vanishes in time-averaged squared norm. Thus
$$
 \begin{aligned}
 [Z^2]_n &\le27[z^2]_n+18e^{-(x-1)L}+o_n(1),\\
 \mathbb E[((G_L(B)-a)^+)^2]&\le56[z^2]_n+36e^{-(x-1)L}+o_n(1).
 \end{aligned}
\tag{T11}
$$
The second line uses (T9) and conditional Jensen.

When $a\le0$ the left side of the second line is at least $\max(Q/10,a^2)\ge(Q+a^2)/11$, by (T7) and Jensen. With $x=20$, $36e^{-19L}\le Q/22$ for all positive leads by (T7). We conclude
$\liminf_n[z^2]_n\ge(Q+a^2)/1232$.
Use (T9)–(T10) in (T8). The prefactor is at least $1/(2m)$ for $V\le6$. For $m\ge10^8$ the excess cost is strictly greater than $Q/m$ for every $V\le U$. This proves in particular the finite-lead matched reversal.

### Near-competitive targets cannot be far above the matched target

Write $\ell(y)=\mathbb E[(y-D)^++p(D-y)^+]$ and $\beta=(p-1)/2=(H+1/2)/(m-1/2)\in(0,2/m)$. For $s\ge0$,
$$
 \ell(1+s)-\ell(1)=s+(1+\beta)m(e^{-s/m}-1),\qquad
 C_{\rm COP}(1,L)-\ell(1)=H-(1+\beta)/2<0 .
\tag{T12}
$$
In the second identity use $\mathbb E e^{-B/m}=2c/m$. The derivative of the first expression is positive at $s=5$. The Taylor lower bound to degree three gives $\ell(6)-\ell(1)>2/m$. Thus Jensen at $\mathbb E Y_t=V$ rules out all $V\ge6$ with excess cost at most $Q/m$.

Suppose now that $U<V<6$ and the excess cost is at most $Q/m$. Choose $b\in(1,6)$ with $V=b+H(b)$. Such $b$ exists uniquely by continuity and strict increase of this target map. Write $c_b=\mu-b$ and $\sigma^2=\operatorname{Var}D$. Memorylessness above one gives
$$
 H(b)+m=\frac{c_b}{2}+\frac{\sigma^2}{2c_b},\qquad
 \frac{d}{db}(b+H(b))=\frac{H(b)+m}{c_b}.
$$
On $[1,b]$ this derivative is below three since $H(b)<6$. In particular $a\le3(b-1)$. Subtract the tangent at one to get
$$
 C_{\rm COP}(b,L)-C_{\rm COP}(1,L)=\frac{\sigma^2(b-1)^2}{2c^2c_b}\ge (b-1)^2/m ,
$$
where $\sigma^2/(2c^2)=p+1/2$. Put $Q_b=\mathbb E G_{b,L}(B_b)^2$ for the stationary forecast variance at constant order $b$. The matched identity (T1) at $b$ uses the **same** $T(y)$ since the exponential mean above $b$ is still $m$. Using $T\le0$ and (V6),
$$
 C_{\rm COP}(b,L)-C_{\rm PIL}(V,L)
 \le\frac{2(1+p)}{H(b)+m}Q_b\le 6Q_b/m.
$$
Hence $b-1\le\sqrt Q+\sqrt{6Q_b}$.

There is an absolute constant $A<\infty$, independent of $m,L$, for which these estimates imply
$$
 0<a\le A\sqrt Q .
\tag{T13}
$$
To check this, couple the stationary workloads $B_b$ and $B$ using common past demands. Let $N_b$ be the latest index attaining the supremum defining $B_b$. Then $0\le B_b-B\le(b-1)N_b$. Couple the future walks defining the displacement for $b$ and one, independently of the past. Their displacements differ by at most $L(b-1)$. For $K_b$ defined as in (T7) with order $b$, conditional on the past this gives
$$
 0\le K_b(B_b)-K(B)
 \le (b-1)(N_b+L)e^{0.02 B_b}\psi_b(0.02)^L,
 \qquad\psi_b(t)=e^{(b-1)t}\psi(t).
$$
Indeed the larger positive part must be positive, which requires the final unreflected stock to be positive. Apply the exponential probability bound to that event. For $m\ge10^4$ and $1\le b\le6$, $\psi_b(0.02)<0.6$ and $\psi_b(0.1)<0.9$. The latter gives $\Pr(B_b>y)\le e^{-0.1y}$ by the exponential supermartingale and $\Pr(N_b\ge n)\le\sum_{j\ge n}0.9^j$ by a union bound. Cauchy–Schwarz now bounds $\mathbb E[(N_b+L)^2e^{0.04B_b}]$ by $C(1+L)^2$ uniformly. Center and take squared-mean norms to obtain
$$
 \sqrt{Q_b}\le\sqrt Q+C(1+L)0.6^L (b-1).
$$
For large enough $L$, uniformly over $m$, substitution in the inequality for $b-1$ gives $b-1\le2(1+\sqrt6)\sqrt Q$. For the remaining finitely many leads use $a\le6$ and $Q\ge4^{-L}/12$. This proves (T13).

### A positive fraction of the forecast survives any such shift

Fix $A\ge1$ satisfying (T13). There exists $c_A>0$ independent of $m,L$ such that
$$
 \mathbb E[((G_L(B)-a)^+)^2]\ge c_A Q \quad (0\le a\le A\sqrt Q).
\tag{T14}
$$
Choose $b_0>0$ with $A^2 e^{-b_0}\le1/100$. If $G_L(b_0)\ge\sqrt Q/5$, convexity and $G_L(0)\le0$ imply $G_L(b)\ge(A+1)\sqrt Q$ for $b\ge5(A+1)b_0$. The lower tail bound on $B$ proves (T14). Otherwise the contribution of $B\le b_0$ to the positive square in (T7) is at most $Q/25$. On the complementary event use $G_L(B)^+\le (G_L(B)-a)^++a$. Thus the shifted positive square has expectation at least
$(1/10-1/25)Q/2-a^2 e^{-b_0}\ge Q/50$.

Choose $x$ large enough that $36e^{-(x-1)L}\le c_A Q/2$ for all $L\ge1$, possible by (T7). Fix $m$ sufficiently large that (T11) holds at this $x$. Then $\liminf_n[z^2]_n\ge c_A Q/112$. In (T10) use this bound and the upper estimate $4(1+A^2)Q$ from (T9). For all sufficiently large $m$ the right side of (T10) has upper limit below $-2Q$. The prefactor in (T8) is at least $1/(2m)$, so the excess cost is strictly above $Q/m$. This contradicts the premise used in (T13).

We have established an infimum gap at least $Q/m$ uniformly over leads for all sufficiently large fixed $m$. For the opposite order bound use $V=U$ in (T8), $|2T(Y_t)|\le m d_t^2$ and (T9). This gives an upper bound proportional to $Q$, completing (T6). $\square$

### An explicit finite check for the optimized reversal

For $m=10^8$ and $L=1$, all $V\ge6$ have already been excluded by (T12). For $V\le6$ write $A_0(y)=\mathbb E(y-D)^+$. The one-step update is
$$
 Y_{t+1}=V+(Y_t-D_t)^+-A_0(Y_t).
$$
Exact projection implies $A_0(Y_t)\le V$, so $Y_t\le2V+1/2\le12.5$. When $D_t\le1/4$,
$$
 Y_{t+1}\ge V-1/4+\mathbb E\min(y,D)\big|_{y=Y_t}\ge V-0.3+Y_t/2.
$$
The last estimate follows from the upper component alone since $\Pr(D\ge y)\ge(1/2)(1-12.5/m)$ for $0\le y\le12.5$. Five such demands give $Y_{t+5}\ge2(V-0.3)(1-1/32)$. If $D_{t+5}\ge13$, then $Y_{t+6}\le V+1/4-Y_{t+5}/2<3/4$. This block has probability at least $(1/8)^5(2/5)=1/81920$. Since
$$
 \ell(y)-\ell(1)\ge-\beta y+\tfrac12((1-y)^+)^2
$$
by (T12) and direct integration below one, the unconditional expected cost at each date after the first six slots exceeds $\ell(1)$ by at least $1/2621440-12/m>0$. This lower bound is uniform over $0\le V\le6$. It requires no convergence of the stock process to a stationary law.


The [reversal checks](scripts/reversal.py) and [record](evidence/reversal.json) verify 2,880 shifted moment calculations, 202 constant-price comparisons, transform inequalities by rational enclosures and the explicit six-step and nonpositive-shift certificates. They test intermediate statements. The all-lead optimized comparison relies on the analytic uniform estimates in (T13)–(T14).
