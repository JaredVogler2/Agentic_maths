# The size of order changes under a projected inventory policy

This supplement to the [inventory paper](paper.md) measures how quickly a projected inventory-level policy settles near a constant order as the lead grows. It also gives an improvement guarantee for a policy that optimizes each order using the cost of a subsequent return to constant ordering.

## Prior work and question

[Van Jaarsveld and Arts, Lemmas 1–4 and Section 7.4](https://arxiv.org/abs/2101.07519v4) establish the feasibility of exact projections, derive the quadratic bias and one-step policy improvement for exponential demand, and discuss the general bias minimization rule. [Moradi, Arts and Drent, Theorems 1–4](https://arxiv.org/abs/2504.10132v5) use a renewal representation of the constant-order bias to give a uniform additive performance bound. [Yuan, Guan and Jiang](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7442398) prove exponential convergence of long-run mean squared order deviations and absolute matched cost differences under a finite positive mean in Theorems 1 and 2. Their Corollary 1 bounds the gap to the adaptive optimum with a finite second moment.

Our question concerns **matching upper and lower bounds**, including the exponential base and polynomial power, for the order changes. The result permits atoms and requires only a finite first moment of demand. Its cost comparison is an upper bound in absolute value. We also derive the order of the cost improvement achieved by exact one-step minimization under the density assumptions of [Theorem 7](SMOOTH.md). The finite-mean assumption and exponential convergence for the matched policies are shared with the earlier working paper. Its Lemma 6 uses a common demand and centers the post-reflection difference to obtain dissipation in squared Wasserstein distance. Equation (V6) uses a related square identity with a stationary constant-order comparator and a nonzero conditional forecast correction. The proposed sharpening is the explicit two-sided rate, beyond the unspecified exponents in their equations (7) and (8).

## Setting and theorem

Let the nonnegative demands $D_t$ be independent and identically distributed with finite mean $\mu$. Fix $0<r<\mu$ with $\Pr(D<r)>0$. Let $L\ge1$ be the integer lead. Each arrival $q_t$ is chosen just before demand at $t-L$. Start with stock $J_0=0$ and $q_0=\cdots=q_{L-1}=0$. Stock evolves by $J_{t+1}=(J_t+q_t-D_t)^+$. The cost is the limsup expected average of $hJ_{t+1}+p(D_t-J_t-q_t)^+$ with $h,p>0$.

Use the stationary constant-order comparison $B_{t+1}=(B_t+r-D_t)^+$ on the same demands, with independent prehistory. Write $P$ for its transition kernel, $B$ for a stationary stock independent of the future and $H(r)=\mathbb E B$. The projected inventory-level policy (PIL) with target $U=r+H(r)$ orders
$$
q_t=(U-\mathbb E[J_t\mid\mathcal F_{t-L}])^+,\qquad t\ge L .
$$
Here $\mathcal F_i$ denotes pre-demand history at date $i$, augmented for analysis by the prehistory of the comparison. This does not change the forecast. The controller uses only current stock and outstanding orders.

For $X=r-D$, put $\psi(t)=\mathbb E e^{tX}$, $t\ge0$. Write $\xi$ for the positive solution of $\psi(\xi)=1$ and $\tau$ for the unique minimizer. Put
$$
\begin{aligned}
\rho&=\psi(\min\{\tau,\xi/2\})^2,\qquad s_L=\rho^L L^{-a},\\
a&=
\begin{cases}
3,&\tau<\xi/2,\\
3/2,&\tau=\xi/2,\\
1/2,&\tau>\xi/2 .
\end{cases}
\end{aligned}
$$
For any process $Y_t$ set $[Y]_n=n^{-1}\sum_{t=L}^{n-1}\mathbb E Y_t$ and $d_t=q_t-r$. Take $n\to\infty$ at each fixed $L$ first.

**Theorem 8.** For some constants $c_1,c_2>0$ and all sufficiently large $L$,
$$
c_1 s_L\ \le\ \liminf_{n\to\infty}[(d^-)^2]_n
\ \le\ \limsup_{n\to\infty}[d^2]_n\ \le\ c_2 s_L .
\tag{V1}
$$
Here $d^-=\max\{-d,0\}$. Thus order reductions alone have the same mean square scale as the total adjustments.

Write $\omega(s)=\sup_{x\in\mathbb R}\Pr(x\le D\le x+s)$ for the largest probability of an interval of length $s$. For any fixed positive costs,
$$
|C_{\rm PIL}(U,L)-C_{\rm COP}(r,L)|
=O\big(\sqrt{s_L}\,\omega(\sqrt{s_L})\big).
\tag{V2}
$$
This gives $O(\sqrt{s_L})$ in general, $o(\sqrt{s_L})$ for atomless demand and $O(s_L^{(1+\beta)/2})$ whenever $\omega(s)=O(s^\beta)$ for $0<\beta\le1$. In particular bounded density suffices for $O(s_L)$. Under all the assumptions of Theorem 7, including the price ratio there, this gives
$0\le C_{\rm PIL}(U,L)-{\rm OPT}(L)=O(s_L)$.
These bounds allow either sign of the comparison with constant ordering.

### The stock forecast

Write $S_j$ for sums of independent copies of $X$, $S_0=0$. Let $D_L^{\max}=-\min_{0\le j\le L}S_j$, $F_L(b)=\Pr(D_L^{\max}<b)$, and use an independent copy $\widetilde D_L^{\max}$ to set
$$
M_L=\mathbb E e^{-\xi\max(D_L^{\max},\widetilde D_L^{\max})} .
$$
We use (S2), (S4) and Step 3 of the [continuous-demand proof](SMOOTH.md). The parts needed here hold under the finite-mean assumptions above. In detail, $B$ has the law of $\sup_{j\ge0} S_j$, with $\pi_0=\Pr(B=0)>0$ and
$$
e^{-\xi(b+r)}\le\Pr(B>b)\le e^{-\xi b}\qquad (b\ge0)
$$
by the argument in the [general-demand proof](GENERAL.md). In particular $B$ has finite moments of every order.

The calculation (S9)–(S11) gives $M_L\asymp s_L$ also for increments with ties. Indeed (S9) and (S10) integrate in the continuous starting level. The tilted increments have positive variance and finite absolute moments, so the Berry–Esseen bounds on unit intervals and on $\Pr_\theta(S_n\le0)$ still apply. The transform in (S11) includes ties at zero. In the cyclic shift lower bound for a positive terminal sum start just after the **last** minimum among indices $0,\ldots,L-1$. All partial sums along this shift are strictly positive, including the part after wrapping around. The stopped overshoot in the centered case is still at most $r$. These arguments require no densities. We use $\asymp$ for two-sided bounds by positive constants independent of large $L$.

Let $B_L^b$ be the comparison stock after $L$ steps starting at $b$. Define
$$
G_L(b)=\mathbb E B_L^b-H(r),\qquad
\Delta(b)=G_L(b)-G_L(0).
$$
As $B_L^b-B_L^0=(b-D_L^{\max})^+$ by the suffix formula,
$$
\begin{aligned}
F_L(b-1)&\le\Delta(b)=\int_0^\infty F_L(b-t)\,dt,\\
e^{-\xi(t+r)}M_L&\le\mathbb E F_L(B-t)^2\le e^{-\xi t}M_L\quad(t\ge0).
\end{aligned}
$$
The second comparison follows by conditioning on both copies of $D_L^{\max}$. Use the triangle inequality in $L^2$ on the integral to get $\mathbb E\Delta(B)^2\asymp M_L$. If $m=\mathbb E\Delta(B)$ then $G_L(B)=\Delta(B)-m$ by stationarity. Its negative part is at most $m$ and equals $m$ on $B=0$. Thus $\mathbb E G_L(B)^+=\mathbb E G_L(B)^-\ge\pi_0 m$. Squaring this bound and expanding the second moment of $\Delta(B)$ gives
$$
\mathbb E[(G_L(B)^+)^2]\asymp\mathbb E G_L(B)^2\asymp M_L .
\tag{V3}
$$

### Stock shortfalls under an arbitrary policy

Put $A_t=J_t-B_t$, $Z_t=A_t^-$ and $z_t=d_t^-$. For arbitrary causal nonnegative orders, with a constant independent of $L$, we claim
$$
[Z^2]_n\le C[z^2]_n+o(M_L)+o_n(1).
\tag{V4}
$$
Here and below the error $o_n(1)$ vanishes for each fixed $L$, while the error $o(M_L)$ is independent of $n$.

As in (S4), choose $x,\lambda>0$ with $e^{\lambda x}\psi(\lambda)<1$, $\lambda<\xi$ and $(\xi-\lambda)x>-\ln\rho$. Existence follows from $e^{-\xi(\mu-r)}<\rho$ by strict convexity of $\ln\psi$. In particular $\mathbb E[e^{\lambda B}\mathbf1_{\{B>xL\}}]=o(M_L)$. For $i\ge L$, $z_i\le r$ is known at $i-L$. The suffix formula gives
$$
\mathbb E[e^{\lambda B_i}\mid\mathcal F_{i-L}]
\le \mathbb E e^{\lambda B}+e^{\lambda B_{i-L}}\psi(\lambda)^L.
$$
This is uniformly bounded on $B_{i-L}\le xL$. On the complement use the tail estimate and $z_i\le r$, giving $\mathbb E[z_i^2 e^{\lambda B_i}]\le C\mathbb E z_i^2+\eta_L$ with $\eta_L=o(M_L)$.

Set $I_i=\mathbf1_{\{B_i+X_i>0\}}$. By reflection $Z_{i+1}\le I_i(Z_i+z_i)$, including when the order exceeds $r$. A shortfall at $i$ can persist only if every comparison update through $t-1$ stays positive. This requires $B_i+\sum_{j=i}^{t-1}X_j>0$ and has conditional probability at most $e^{\lambda B_i}\psi(\lambda)^{t-i}$. Expand the recursion and take the $L^2$ norm. With $v=\sqrt{\psi(\lambda)}<1$,
$$
\|Z_t\|_2\le C v^{t-L}
+\sum_{i=L}^{t-1}v^{t-i}(C\mathbb E z_i^2+\eta_L)^{1/2}.
$$
For initialization use $Z_L\le B_L$ and $\mathbb E[B^2e^{\lambda B}]<\infty$. Squaring by Cauchy–Schwarz with the geometric weights and summing over dates proves (V4).

### Exact projection and the square identity

For PIL the target is attainable at every placement from the empty start by [van Jaarsveld and Arts, Lemma 1](https://arxiv.org/abs/2101.07519v4), also proved after (1) of the [main paper](paper.md). Thus $0\le q_t\le U$ and for $t\ge L$,
$$
d_t=-G_L(B_{t-L})-\mathbb E[A_t\mid\mathcal F_{t-L}].
\tag{V5}
$$
In particular $G_L(B_{t-L})^+\le z_t+\mathbb E[Z_t\mid\mathcal F_{t-L}]$. Square, apply conditional Jensen and average. By (V3)–(V4) the lower bound of (V1) follows.

Reflection is 1-Lipschitz, so $K_t=(A_t+d_t)^2-A_{t+1}^2\ge0$. Expand the square and condition at placement using (V5) to obtain
$$
\mathbb E[A_{t+1}^2-A_t^2]
=-\mathbb E[d_t^2+2d_t G_L(B_{t-L})+K_t].
\tag{V6}
$$
Sum and discard the final square. Use $2|d_tG_L|\le d_t^2/2+2G_L^2$ to get $\limsup_n[d^2]_n\le4\mathbb E G_L(B)^2$. This proves (V1).

Expected available stock at date $t$ is $U$ for $t\ge L$. At placement, stock plus outstanding orders including the new order is at most $U+L\mu$ by conditional inventory balance over the next $L$ demands. The terminal stock is therefore bounded at fixed lead. Taking expectations in (V5), and using inventory balance once more, the cost excess for the first $n$ slots satisfies
$$
C_n^{\rm PIL}-C_{\rm COP}(r,L)=-(h+p)[d]_n+o_n(1).
\tag{V7}
$$
Indeed the change in mean carry-in is $-[d]_n$ up to boundary terms, and so is the change in lost sales. Cauchy–Schwarz gives the general $O(\sqrt{s_L})$ bound. The order sequence at this target is independent of the prices. Thus any improved absolute bound on the finite-horizon expression at one price ratio transfers to all fixed positive prices.

### A cost estimate using the bias function

If demand has any atom, $\omega$ is bounded away from zero and (V7) already proves (V2). Suppose henceforth demand is atomless. Then $\omega(s)\to0$ as $s\downarrow0$ by uniform continuity of its distribution function. Also $\omega(s)\ge c_0s$ for $0<s\le1$ and some $c_0>0$ by covering a fixed bounded interval of positive mass with intervals of length $s$. Use
$$
u(y)=\sum_{j\ge1}\Pr(\min_{1\le i\le j}(y+S_i)>0),
\qquad \alpha_0=\mathbb E u(B),\qquad
g_L=P^Lu-\alpha_0.
$$
The function $u$ is nondecreasing and $u(y)=O(1+y)$ by (S2). Uniformly for $0<\eta\le1$ and $s\ge0$,
$$
0\le u(y+s)-u(y)\le C(1+s/\eta)\omega(\eta),\qquad
\mathbb E g_L(B)^2=O(M_L).
\tag{V8}
$$
For the first estimate stop the walk from $y$ at its first nonpositive step. An extension from raising the starting point by $0<s\le\eta$ requires an overshoot of at most $s$. The first step has such probability at most $\omega(\eta)$. For later stopping times consider each deterministic time two steps earlier, with the surviving walk in $[j,j+1)$, $j\ge0$ integral. The next two demands must sum into an interval of length $s$ above $j+2r$. One of them must be at least $j/2$. Conditioning on that demand and summing both possibilities bounds the probability by $2\omega(\eta)\Pr(D\ge j/2)$. The expected number of visits to each bin is uniformly bounded by starting afresh at the first visit and summing $\Pr(S_n\ge-1)\le e^\lambda\psi(\lambda)^n$. Sum the bin bounds using finite mean. Given an extension its expected length is at most $1+u(1)$ by restarting the walk at the original stopping time. This proves the first estimate for $s\le\eta$. Subdivision into at most $1+s/\eta$ intervals covers larger $s$.

For the second estimate couple $B_L^b,B_L^0$. Since the increment of $u$ is bounded by $C(1+s)$ for a positive difference $s$, we have $0\le P^Lu(b)-P^Lu(0)\le C(F_L(b)+\Delta(b))$. Square and center as in (V3), using stationarity.

Evaluate costs for now at holding cost one and lost-sales cost $\alpha_0>0$. Define
$$
\begin{aligned}
\mathcal V(y)&=\int_0^y(u(v)-\alpha_0)\,dv,\\
\mathcal A(x)&=\mathbb E\!\left[(1+\alpha_0)(x-D)^+
+\mathcal V((x-D)^+)\right]-\alpha_0 x+\alpha_0\mu .
\end{aligned}
$$
The second function equals expected one-period cost plus the bias at the next carry-in. Its derivative
$$
\mathcal A'(x)=\mathbb E[\mathbf1_{\{D<x\}}(1+u((x-D)^+))]-\alpha_0
$$
is nondecreasing and has the same modulus $C(1+s/\eta)\omega(\eta)$ as in (V8). Indeed split off the constant $1+u(0)$ times the indicator and apply (V8) to the remainder. The probability of changing the indicator is at most $(1+s/\eta)\omega(\eta)$ by the same subdivision. Differentiation uses local boundedness and absence of atoms. The first-step recursion for $u$ gives $\mathcal A'(y+r)=u(y)-\alpha_0$. Thus
$$
\mathcal A(y+r)=\mathcal V(y)+H(r)+\alpha_0(\mu-r).
\tag{V9}
$$
To identify the constant, average under the stationary stock, using at most quadratic growth of $\mathcal V$ and (S2).

For bounded orders write $\Phi_t(q)=\mathbb E[\mathcal A(J_t+q)\mid\mathcal F_{t-L}]$. Telescoping (V9) at these prices gives
$$
C_n^\pi-C_{\rm COP}(r,L)
=[\Phi_t(q_t)-\Phi_t(r)]_n+
\frac{\mathcal V(J_0)-\mathbb E\mathcal V(J_n)}n+o_n(1)
\tag{V10}
$$
where the error includes the initial $L$ arrivals. In particular for PIL the terminal term vanishes at fixed $L$.

The key to controlling order increases as well as decreases is the conditional absolute discrepancy
$$
N_t=\mathbb E[|A_t|\mid\mathcal F_{t-L}]
=-d_t-G_L(B_{t-L})+2\mathbb E[Z_t\mid\mathcal F_{t-L}]
\tag{V11}
$$
from (V5) and $|A|=A+2A^-$. By (V1), (V3) and (V4), $\limsup_n[N^2]_n=O(M_L)$. The derivative at $r$ satisfies
$$
|\Phi_t'(r)-g_L(B_{t-L})|
\le C(1+N_t/\eta)\omega(\eta)
$$
by applying (V8) and conditioning at placement. Integrating the modulus of the derivative,
$$
|\Phi_t(q_t)-\Phi_t(r)|
\le |d_t|\cdot|g_L(B_{t-L})|+C\omega(\eta)\left(|d_t|+\frac{|d_t|N_t+d_t^2}{\eta}\right).
$$
Apply Cauchy–Schwarz over dates and histories. The upper limit of the absolute average is at most $C(M_L+\omega(\eta)(\sqrt{M_L}+M_L/\eta))$. Choose $\eta=\sqrt{s_L}$ and use $M_L\asymp s_L$ and $\omega(\eta)\ge c_0\eta$. Equations (V10) and (V7) prove (V2) for all fixed costs. Combine the bounded-density case with Theorem 7 for the claim about the adaptive optimum. $\square$

## A separate result on a one-step policy improvement

**Proposition on one-step improvement.** Under the assumptions of [Theorem 7](SMOOTH.md), including $\alpha=p/h=\alpha_0=H'(r)$, choose the smallest minimizer
$$
q_t\in\arg\min_{q\ge0}\Phi_t(q)
\tag{V12}
$$
at each placement. Then
$$
0<C_{\rm COP}(r,L)-C_{\rm step}(L)=\Theta(s_L).
$$
The strict inequality holds for every positive lead. The policy evaluates the next order assuming all subsequent orders return to $r$, and repeats the calculation at every placement. The minimization rule is discussed in [van Jaarsveld and Arts, Section 7.4](https://arxiv.org/abs/2101.07519v4). The estimate concerns its cost improvement.

**Proof.** Divide costs by $h$ as in (V9) and (V10). The conditional law of $J_t$ requires only the current stock and pipeline under $L$ fresh demands. The derivative $\Phi_t'$ is nondecreasing and becomes positive above a fixed bound since $\mathcal A'$ tends to infinity. The latter follows from $\mathcal A'(y+r)=u(y)-\alpha$ and the fact that the probability of survival for any fixed number of steps tends to one as $y\to\infty$. The first nonnegative point where $\Phi_t'$ is nonnegative is a measurable, bounded choice of minimizer. Also $\mathcal V$ is bounded below, so the terminal bias in (V10) cannot obstruct an upper bound on cost.

### Curvature where a reduction starts

The density lower bound makes $u$ increase at a uniform positive rate. To see this choose $0<d<r$ and $m_0>0$ with the density of $X$ at least $m_0$ almost everywhere on $[-d,d]$. At the first nonpositive time of the walk from $y$, the overshoot lies in $(0,\delta)$ with probability at least $c_5\delta$ uniformly for $y\ge0$ and $0<\delta\le d/2$.

Indeed the uniform overshoot bound in Step 1 of the [continuous-demand proof](SMOOTH.md) gives a fixed $K>d$ such that from $y>K$ the walk enters $[0,K]$ before a nonpositive step with probability at least $1/2$. Stop on first crossing down through $K$ and use that the overshoot relative to $K$ is below $K$ with that probability. A tie at zero has probability zero. From $[0,K]$, while the position exceeds $d/2$ require increments in $[-d/2,-d/4]$. A bounded number of these steps brings the walk to $[0,d/2]$ without a nonpositive step, with a uniform positive probability. From there an interval of increments of length $\delta$ within $[-d,0]$ gives the required overshoot. On that event the walk started $\delta$ higher survives at least one step longer. Hence $u(y+\delta)-u(y)\ge c_5\delta$, and subdivision covers larger differences.

For $x\ge r$ this proves a uniform positive lower slope for $\mathcal A'$ by the recursion. On $[r-d/2,r]$ the newly included mass in its derivative formula gives the same conclusion with constant $m_0$. Consequently $\Phi_t'$ has a uniform positive lower slope on $[r-d/2,\infty)$. Write $z_t=(r-q_t)^+$. For some $c_6>0$,
$$
\Phi_t(r)-\Phi_t(q_t)\ge c_6 z_t^2 .
$$
For $q_t<r$, integrate the derivative from $\max(q_t,r-d/2)$ to $r$. The starting derivative is nonnegative, and this interval has length at least $z_t d/(2r)$. For larger orders use optimality directly.

The bounded density implies $\omega(\eta)\le C\eta$, hence (V8) and the derivative estimate give global Lipschitz bounds by letting $\eta$ decrease to zero. Using (V9), $\Phi_t'(r)=\mathbb E[u(J_t)\mid\mathcal F_{t-L}]-\alpha$. If $q_t>0$ then $\Phi_t'(q_t)=0$, so $(\Phi_t'(r))^+\le C z_t$ by monotonicity and the uniform Lipschitz bound. If $q_t=0$ then $z_t=r$. In both cases monotonicity and the Lipschitz bound on $u$ give, with $k_L(y)=\min\{1,g_L(y)^+\}$ as in (S7),
$$
k_L(B_{t-L})\le C\left(z_t+\mathbb E[Z_t\mid\mathcal F_{t-L}]\right).
$$
Indeed $g_L(B_{t-L})\le\Phi_t'(r)+C\mathbb E[Z_t\mid\mathcal F_{t-L}]$ by coupling. By (S3), (S4) and the clipping argument after (S7), $\mathbb E k_L(B)^2\asymp M_L$. Squaring and averaging the displayed estimate and using (V4) yields
$$
\liminf_{n\to\infty}\frac1n\sum_{t=L}^{n-1}\mathbb E z_t^2
\ge c_7 M_L
$$
for all sufficiently large $L$. The bias and curvature estimates prove an improvement $\Omega(M_L)$, matching the upper bound for every policy in Theorem 7.

For strictness at any fixed lead suppose a subsequence has $[z^2]_n\to0$. Then $[z^2 e^{\lambda B}]_n\to0$ on the same subsequence by $z\le r$, Cauchy–Schwarz and $0<2\lambda<\xi$. Before the tail split in the proof of (V4), geometric summation bounds $[Z^2]_n$ by a constant times $[z^2 e^{\lambda B}]_n$ plus $o_n(1)$. This would force $\mathbb E k_L(B)^2=0$. But $P^Lu(b)$ tends to infinity with $b$ by monotone convergence, and $B$ has unbounded support. Thus $\liminf_n[z^2]_n>0$ and (V10) proves strict improvement. $\square$

### Exponential demand

For mean-one exponential demand, $\alpha=H'(r)$ and $0<r<1$, the overshoot has mean one and $u(y)=(y+r)/(1-r)$ by Wald's identity at the first nonpositive step. The formula for $\mathcal A'$ gives $\mathcal A'(x)=x/(1-r)-\alpha$ on the whole half-line. This recovers the quadratic bias of [van Jaarsveld and Arts, Lemmas 2–4](https://arxiv.org/abs/2101.07519v4). The order in (V12) becomes
$$
q_t=\big(\alpha(1-r)-\mathbb E[J_t\mid\mathcal F_{t-L}]\big)^+ .
$$
Thus the target is precisely $U=\alpha(1-r)=r+H(r)$. By exact projection, $\Phi_t(q_t)-\Phi_t(r)=-d_t^2/(2(1-r))$. With general holding cost, (V10) yields
$$
C_{\rm COP}(r,L)-C_{\rm PIL}(U,L)
=\frac{h}{2(1-r)}\liminf_{n\to\infty}[d^2]_n
=\Theta(s_L).
$$
At $r=1/2$ and $p/h=3/2$, the fixed target $3/4$ gains $\Theta((e/4)^L L^{-3})$ over the best constant order. Optimizing the target gives the same order by Theorem 7. This does not identify the leading constant or the possibly smaller gap between the best projection and full adaptation.


### When does the mean alone determine the bias decision?

The following distinction helps explain the role of the exponential assumption. Under the assumptions of the proposition, allow **arbitrary finitely supported** nonnegative forecast stocks $J$. Then the smallest minimizer of $\mathbb E\mathcal A(J+q)$ over $q\ge0$ depends only on $\mathbb E J$ for all these laws if and only if demand is exponential. This is a functional statement. The forecast stocks used in the test need not all be reachable under a fixed pipeline.

Indeed $\mathcal A'(r)=u(0)-\alpha_0<0$ by the strict slope above and $\Pr(B>0)>0$. Hence $\mathcal A'$ has a unique zero $U_0>r$. On deterministic inputs, the decision is $(U_0-J)^+$. If the mean alone suffices, choose $0<x<U_0<y$ and let $J$ take $0,y-x$ with probabilities $(y-U_0)/(y-x)$ and $(U_0-x)/(y-x)$. The optimizer must be $q=x>0$. Its first-order condition gives
$$
\frac{\mathcal A'(x)}{x-U_0}=\frac{\mathcal A'(y)}{y-U_0}.
$$
Varying $x,y$ and using continuity and $\mathcal A'(0)=-\alpha_0$ gives $\mathcal A'(x)=k x-\alpha_0$ for some $k>0$. Thus $u(v)=k(v+r)$. Substitution in the formula for $\mathcal A'$ yields
$$
kx=\int_0^x (1+kr+k(x-d))\,dF_D(d) ,
$$
where $F_D$ is the demand distribution function. Differentiating almost everywhere gives $(1+kr)F_D'=k(1-F_D)$. Absolute continuity and $F_D(0)=0$ imply an exponential law. The converse follows by rescaling the mean-one example.

The [independent checks](VARIATION_TESTS.md) cover all three powers with lattice demands, a law of infinite variance, exact conditional histories, a nonquadratic bias and exponential-demand diagnostics.
