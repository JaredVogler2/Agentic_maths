# The value of adapting orders under continuous demand

**Question.** Xin and Goldberg [3, Section 4, p. 1561](https://faculty.chicagobooth.edu/-/media/faculty/linwei-xin/2016-or.pdf) ask whether the exponential rate in their upper bound captures the true rate under mild assumptions. Their example of failure uses an optimal order of zero. We derive a smaller base under explicit density assumptions, including exponential demand. This answers a version of the question. Their upper bound remains valid.

This is a technical supplement to the [inventory paper](paper.md). It gives a separate result for a differentiable optimum. Its proof needs no projection policy or discrete return to zero. The costs and the comparison below use the same lost-sales convention as the paper. The claims are proposed for independent verification.

## Statement

Demands $D_t$ are independent with a common law on $[0,\infty)$ of finite mean $\mu$ and bounded density. Fix $0<r<\mu$. Assume the density is bounded below by a strictly positive constant almost everywhere on an open interval about $r$. Write
$$
X=r-D,\qquad S_j=\sum_{i=1}^j X_i,\quad S_0=0,\qquad c=\mu-r>0 .
$$
All walks use independent copies of $X$. Take positive holding and lost-sales costs $h,p$ with
$$
\alpha=p/h=H'(r),\qquad
H(z)=\mathbb E\sup_{j\ge0}(S_j+j(z-r)).
$$
Put $\psi(t)=\mathbb E e^{tX}$, $t\ge0$. Let $\xi$ be its positive root at level one and $\tau$ its unique minimizer. Thus $0<\tau<\xi$. Define
$$
\gamma=\psi(\tau),\qquad \theta=\min(\tau,\xi/2),\qquad \rho=\psi(\theta)^2 .
$$

**Theorem 7.** The unique best constant order is $r$. Under the initial conditions below, the gain from optimal adaptation over this constant policy satisfies
$$
\begin{aligned}
\Gamma_L &:= C_{\rm COP}(r,L)-{\rm OPT}(L)=\Theta\left(\rho^L L^{-a}\right),\\
a&=
\begin{cases}
3,& \tau<\xi/2,\\
3/2,& \tau=\xi/2,\\
1/2,& \tau>\xi/2 .
\end{cases}
\end{aligned}\tag{S1}
$$
All constants may depend on the demand distribution and cost parameters. In every case
$$
e^{-\xi c}<\rho<\gamma<1.
$$
Here $\gamma$ is the base in the earlier upper bound. A policy using only carry-in stock and orders at or below $r$ attains the order of improvement in (S1). The upper bound permits policies that also observe past unmet demand.

To see the strict inequalities, put $\Lambda=\ln\psi$. It is strictly convex with right derivative $-c$ at zero and tends to infinity as its argument tends to infinity. Thus $2\Lambda(\theta)>-2c\theta\ge-c\xi$. If $\theta=\tau$, use $\gamma^2<\gamma$. Otherwise convexity between zero and $\tau$ gives $2\Lambda(\xi/2)\le(\xi/\tau)\Lambda(\tau)<\Lambda(\tau)$.

### Relative error and the policy class

The 2016 bound is stated in relative cost. For each fixed law here, the single-period lower bound
$$
0<\inf_{y\ge0}\mathbb E[h(y-D)^++p(D-y)^+]\le{\rm OPT}(L)\le C_{\rm COP}(r,L)
$$
is uniform in $L$. The loss is continuous, coercive and strictly positive at each fixed $y$ by nondegeneracy. Conditioning on all information before the fresh demand proves the inequality. The constant policy's long-run cost does not depend on the lead. Thus division by the optimum preserves all three rates. The policy in (S7) is a deterministic measurable rule using the stock available at placement. The upper bound on improvement holds even with full history. The class using current stock and pipeline in [Xin and Goldberg](https://arxiv.org/abs/1409.1499) lies between these comparisons.

In particular for mean-one exponential demand, $p/h=3/2$ and $r=1/2$, the single-period lower bound is $h\ln(5/2)$ and the best constant cost is $h$. The relative error has limiting $L$th root $e/4$, strictly smaller than the upper-bound base $\sqrt e/2$. The published discussion leaves the meaning of mild assumptions unspecified. The comparison is for the explicit assumptions above.

### Conventions and prior identities

An arrival $q_t$ is chosen just before $D_{t-L}$, based on observations up to that date. The first $L$ arrivals and initial carry-in are zero. With $J_t$ the inventory before arrival, $J_{t+1}=(J_t+q_t-D_t)^+$. Costs are $hJ_{t+1}+p(D_t-J_t-q_t)^+$. Take the limsup expected average cost and its infimum over causal policies with nonnegative real orders. For asymptotic bounds we take the horizon to infinity at each fixed $L$ first.

Use a stationary comparison $B_{t+1}=(B_t+X_t)^+$ on the same demands, with prehistory independent of the actual system. Write $P$ for its transition kernel, $B$ for a stationary stock independent of future increments, and
$$
u(y)=\sum_{j\ge1}\Pr\left(\min_{1\le i\le j}(y+S_i)>0\right),
\quad f_L=P^Lu,\qquad g_L=f_L-\alpha .
$$
The [general-demand proof](GENERAL.md) gives, independently of any kink assumption,
$$
\pi_0=\Pr(B=0)>0,\qquad
e^{-\xi(b+r)}\le\Pr(B>b)\le e^{-\xi b}\quad (b\ge0),
\qquad u(y)=O(1+y).
\tag{S2}
$$
The strict tail bound follows by taking levels decreasing to $b$. There are no ties among the partial sums, almost surely. The directional derivative argument there gives $H'(r)=\mathbb E u(B)>0$, so $\mathbb E g_L(B)=0$. By convexity and inventory balance $r$ minimizes the constant-order cost. For strictness, the finite running-maximum identity used in the paper gives $H(z)=\sum_{n\ge1}n^{-1}\mathbb E(nz-\sum_{i=1}^nD_i)^+$. Its first summand is strictly convex near $r$, the others convex. Thus no other order ties. The same general-demand proof gives strictly positive gain at each finite positive lead using only drift and positive steps.

## Step 1. A pair of random walks

The scale of the result is determined by a survival probability. Use
$$
D^{\max}_L=-\min_{0\le j\le L} S_j,\quad F_L(b)=\Pr(D^{\max}_L<b),
\quad M_L=\mathbb E\exp[-\xi\max(D^{\max}_L,\widetilde D^{\max}_L)]
$$
where the tilde is an independent copy. Superscript “max” denotes a maximum downward displacement, unrelated to period demand. We will show
$$
\mathbb E[(g_L(B)^+)^2]\asymp\mathbb E[g_L(B)^2]\asymp M_L.
\tag{S3}
$$
Throughout, $\asymp$ means two-sided bounds by positive constants independent of $L$ for large $L$.

### Regularity of the renewal function

The function $u$ is nondecreasing and Lipschitz on the whole positive half-line including zero. There is a fixed $K>0$ with $u(y+K)-u(y)\ge1/2$ for all $y\ge0$.

For the details, start an unreflected walk at $y\ge0$ and stop at the first time $T\ge1$ when its position is nonpositive. Then $u(y)=\mathbb E T-1$. Before stopping, the expected number of visits to any interval $[j,j+1)$ is bounded uniformly in $y,j$. To see this, at the first visit start afresh and use $\Pr(S_n\ge-1)\le e^\lambda\psi(\lambda)^n$ with $0<\lambda<\xi$. This bound on visits even holds without stopping.

The probability of an overshoot greater than $K$ at $T$ is bounded by $C\sum_{j\ge0}\Pr(D\ge r+j+K)$ by conditioning on the last position. This tends to zero uniformly by finite mean. Choosing $K$ large and using the density, the walk starting $K$ higher still survives at $T$ with probability at least $1/2$. This proves the lower increment bound.

For $0<\delta<1$, an increase by $\delta$ can extend survival only if the overshoot is at most $\delta$. For $T=1$ that event has probability at most $\delta\|f_D\|_\infty$, where $f_D$ is the demand density. For $T\ge2$, inspect the position two steps before stopping. The density of the sum of two independent demands at $v\ge0$ is bounded by $2\|f_D\|_\infty\Pr(D\ge v/2)$ by splitting the convolution in half. From a position in $[j,j+1)$ the sum needed for an overshoot in $[0,\delta]$ lies in an interval of length $\delta$ above $j+2r$. Sum over possible preterminal times and bins, using the uniform visit bound and finite mean. The probability is $O(\delta)$ uniformly. This sum conditions at each deterministic time on the walk so far, before the two independent demands, and may ignore survival after the first of them. Given an extension, its expected length is at most $1+u(1)$ by the strong Markov property at $T$. This proves the Lipschitz claim. The same constant works for $f_L$ by coupling reflected chains, since their distance cannot increase.

### Comparison with a positive square

With $B_L^b$ denoting stock at $L$ from initial $b$, the suffix formula gives
$$
B_L^b-B_L^0=(b-D^{\max}_L)^+ .
$$
Indeed $B_L^0=S_L-\min_{0\le j\le L} S_j$ and $B_L^b=\max(B_L^0,b+S_L)$. For $\Delta_L(b)=f_L(b)-f_L(0)$ the two regularity bounds give
$$
\tfrac12 F_L(b-K)\le\Delta_L(b)
 \le C\int_0^\infty F_L(b-t)\,dt .
$$
By independence and (S2), uniformly for $t\ge0$,
$$
e^{-\xi(t+r)}M_L\le\mathbb E[F_L(B-t)^2]\le e^{-\xi t}M_L.
$$
Apply the triangle inequality in $L^2$ to the integral, using $\int_0^\infty e^{-\xi t/2}\,dt<\infty$. It follows that $\mathbb E[\Delta_L(B)^2]\asymp M_L$.

Let $m=\mathbb E\Delta_L(B)$. Then $g_L(B)=\Delta_L(B)-m$ has negative part at most $m$, and
$\mathbb E g_L(B)^+=\mathbb E g_L(B)^-\ge\pi_0m$.
Hence $m^2\le\pi_0^{-2}\mathbb E[(g_L(B)^+)^2]$. Expanding the second moment of $\Delta_L(B)$ proves (S3).

## Step 2. From the forecast to optimal cost

Here we use $M_L\asymp \rho^L L^{-a}$, proved independently in Step 3. Choose $x$ with
$$
-\ln(\rho)/\xi<x<c .
$$
Choose $\lambda>0$ so small that $\lambda<\xi$, $e^{\lambda x}\psi(\lambda)<1$ and $(\xi-\lambda)x>-\ln\rho$. These choices are possible by the strict inequalities following (S1). The tail bound (S2) implies
$$
\mathbb E[(1+B)^2 e^{\lambda B}\mathbf1_{\{B>xL\}}]=o(M_L).
\tag{S4}
$$
The following estimates are uniform on $0\le b\le xL$. First,
$P^{L-1}(b,\{0\})\ge\pi_0-o(1)$,
since the empty chain is dominated by the stationary chain and a discrepancy from the empty chain requires $b+S_{L-1}>0$. Second, $|g_L(b)|=o(1)$. Indeed the upper bound for $\Delta_L$ is at most $C\mathbb E(b+S_L)^+\le C e^{\lambda b}\psi(\lambda)^L/\lambda$ and $m\to0$. The estimate on $\Delta_L$ uses $D^{\max}_L\ge-S_L$. Globally $|g_L(b)|\le C(1+b)$ by the Lipschitz bound and $f_L(0)\le\alpha$.

### Upper bound on the gain of any policy

Use the [clipping argument](GENERAL.md) to assume a fixed finite bound on the orders in a lower cost comparison, allowing past demands as information. Put $d_t=q_t-r$, $A_t=J_t-B_t$, $I_t=\mathbf1_{\{B_t+X_t>0\}}$ and
$$
R_t=A_{t+1}-I_t(A_t+d_t)\ge0 .
$$
Let $\mathcal F_j$ be pre-demand history at slot $j$, including the independent prehistory used in the comparison. For the expected average cost $C_n^\pi$ through $n$ slots the tangent identity of the general-demand proof gives
$$
\frac{C_n^\pi-C_{\rm COP}(r,L)}h
\ \ge\ \frac1n\sum_{t=L}^{n-1}\mathbb E\big[g_L(B_{t-L}) d_t+ R_t\big]-o_n(1).
\tag{S5}
$$
In detail, the finite survival sum through $n-t$ steps multiplies $d_t$ and the residual multiplier is one plus the next finite survival sum. The former may be replaced by $u(B_t)$ in the time average by bounded orders and monotone convergence at stationarity. Condition at placement to obtain $f_L$. Stock balance subtracts $\alpha d_t$ and adds a nonnegative terminal stock term. The first $L$ dates and initial bias have vanishing average effect at fixed $L$. Retaining the full residual multiplier and terminal term gives equality up to the stated vanishing errors. The terminal term also vanishes if $J_t\le B_t$.

For $b=B_{t-L}\le xL$ and large $L$, we claim
$$
\mathbb E[R_{t-1}+R_t\mid\mathcal F_{t-L}]\ge c_0 d_t^2
\tag{S6}
$$
with $c_0>0$ independent of $t,L$. Require $B_{t-1}=0$ and $X_{t-1}<0$. This has conditional probability bounded below by a positive constant, and gives $B_t=0$ and $R_{t-1}=J_t\ge0$. If $d_t>0$, further require $-d_t/2<X_t<0$. Then $R_t\ge d_t/2$. If $d_t<0$, require $0<X_t<-d_t/2$. Then $R_t=(-J_t-d_t-X_t)^+$, so $R_t+R_{t-1}\ge |d_t|/2$. Each further condition has probability at least a positive constant times $|d_t|$, using the two-sided density bound near zero and the fixed order cap. The order change was known at placement. Independence of the next increment yields (S6).

Each residual appears in at most two such sums. Omit the first comparison date and use (S6) with half its coefficient. Minimizing $g_L(b)d_t+c_0 d_t^2/2$ gives a lower bound $-g_L(b)^2/(2c_0)$. Above the band, the bounded order and (S4) suffice. Hence (S3) and (S5) imply $\Gamma_L=O(M_L)$.

### A feasible policy with matching improvement

Define
$$
k_L(y)=\min\{1,g_L(y)^+\},\qquad
q_{j+L}=r-\epsilon k_L(J_j)
\tag{S7}
$$
for a small constant $0<\epsilon<\min(1,r)$. This policy needs no observation of the shadow stock or lost demand. The coupling gives $0\le J_t\le B_t$. Write $Z_t=B_t-J_t$ and $z_t=r-q_t$. Then $z_t=r$ before $L$, and subsequently $0\le z_t\le\epsilon k_L(B_{t-L})$. From (S3) and (S4),
$$
\mathbb E k_L(B)^2\asymp M_L,\qquad
\mathbb E[g_L(B)k_L(B)]\ge\mathbb E k_L(B)^2 ,
$$
since clipping is inactive on $[0,xL]$ for large $L$.

For $m'=2,3$ we need
$$
\limsup_{t\to\infty}\mathbb E Z_t^{m'}\le C\epsilon^{m'}M_L .
\tag{S8}
$$
A stock discrepancy survives only while the comparison stock remains positive. Specifically
$$
Z_{i+1}\le I_i(Z_i+z_i).
$$
An amount $z_i$ therefore contributes at most $z_i\prod_{j=i}^{t-1}I_j$ to $Z_t$. Given pre-demand history at $i$, the probability of that uninterrupted survival is at most $e^{\lambda B_i}\psi(\lambda)^{t-i}$, by the necessary positive final unreflected stock. For $i\ge L$,
$$
\mathbb E[z_i^{m'} e^{\lambda B_i}]
\le \epsilon^{m'}\mathbb E\left[k_L(B)^2
\left(\mathbb E e^{\lambda B}+e^{\lambda B}\psi(\lambda)^L\right)\right]
\le C\epsilon^{m'} M_L .
$$
Indeed, condition at placement and use $B_L^b=\max(B_L^0,b+S_L)$ for the conditional exponential moment. Below $xL$ the expression in parentheses is bounded. Above $xL$ use (S4). For the first $L$ terms and $Z_0$ the corresponding moments are finite by (S2), and the survival probability gives decay in $t$ at each fixed $L$. Taking the $L^{m'}$ norm and summing the geometric series with ratio $\psi(\lambda)^{1/m'}$ proves (S8). No independence of the overlapping survival events was assumed.

Put $V_t=Z_t+z_t$. Here $R_t=0$ unless $0<B_t+X_t<V_t$, apart from null ties. On this event $R_t\le V_t$ and $B_{t+1}\le V_t$. Since $X_t$ is independent of pre-demand history with bounded density,
$$
\mathbb E[(1+u(B_{t+1}))R_t\mid\mathcal F_t]\le C(V_t^2+V_t^3).
$$
The right side has limiting upper mean $O(\epsilon^2 M_L)$ by (S8). This bounds the entire residual term, including its finite survival multiplier.

Finally, $k_L$ has a uniform Lipschitz constant. Cauchy–Schwarz, (S3) and (S8) give
$$
\liminf_{j\to\infty}\mathbb E[g_L(B_j) k_L(J_j)]
\ge \mathbb E[g_L(B)k_L(B)]-C\epsilon M_L .
$$
Use the equality described after (S5), with $d_{j+L}=-\epsilon k_L(J_j)$. For positive constants independent of $\epsilon,L$, the gain divided by $h$ is at least $c_1\epsilon M_L-C_2\epsilon^2 M_L$ for large $L$. Fix a sufficiently small $\epsilon$. This proves $\Gamma_L\asymp M_L$.

## Step 3. The three survival estimates

Set $B_{\rm down}=D^{\max}_L$ for one of the walks. The integral formula for the exponential transform of a nonnegative random variable gives
$$
M_L=\int_0^\infty \xi e^{-\xi b} F_L(b)^2\,db .
$$
Tilt each increment by the density ratio $e^{\theta X}/\psi(\theta)$, writing $\mathbb P_\theta,\mathbb E_\theta$ for this law. Under it all absolute moments are finite, even for a heavy right tail of demand. Its mean is $\Lambda'(\theta)\le0$ and its variance is strictly positive. For $b>0$ let
$$
I_L(b)=\mathbb E_\theta[e^{-\theta(b+S_L)}\mathbf1_{\{B_{\rm down}<b\}}].
$$
Then $F_L(b)=\psi(\theta)^L e^{\theta b}I_L(b)$ and
$$
M_L=\xi\rho^L\int_0^\infty e^{-(\xi-2\theta)b} I_L(b)^2\,db.
\tag{S9}
$$
We use two controls. First, Berry–Esseen gives probability at most $C/\sqrt n$ in every interval of length one for the sum of $n$ tilted increments. Second, change variables to $y=b+S_L$ and reverse the increments. With $U_L=\max_{0\le j\le L} S_j$ under the tilt, for any interval $A\subset(0,\infty)$,
$$
\int_A I_L(b)\,db
=\int_0^\infty e^{-\theta y}
   \Pr_\theta(U_L<y,\ y-S_L\in A)\,dy .
\tag{S10}
$$
Indeed $b+S_i>0$ for all $0\le i\le L$ means every reversed partial sum is below $y$. The terminal sum is unchanged by reversal.

### Negative mean after tilting

Suppose $\tau>\xi/2$. Then $\theta=\xi/2$ and $\mathbb E_\theta X=-v<0$. Dropping the survival condition except for $y>0$ and summing over unit intervals in $y$ gives $\sup_b I_L(b)\le C/\sqrt L$. By (S10), $\int I_L\le1/\theta$. Thus $\int I_L^2=O(L^{-1/2})$.

Choose a fixed $y_0>0$ so large that $\Pr_\theta(U_L\ge y_0)<1/4$ uniformly, possible by the negative drift and the strong law. Choose $A_L=[vL-K_1\sqrt L,vL+K_1\sqrt L]$ with fixed $K_1$ large. Chebyshev gives $\Pr_\theta(y-S_L\notin A_L)<1/4$ uniformly on $[y_0,y_0+1]$ for large $L$. Hence $\int_{A_L} I_L$ is bounded away from zero. Cauchy–Schwarz gives the matching lower bound on $\int I_L^2$.

### A centered maximum estimate

For the remaining cases the tilted walk is centered. For every fixed $a'>0$, under this tilt,
$$
\Pr_\theta(U_n=0)\asymp n^{-1/2},\qquad
\mathbb E_\theta e^{-a'U_n}\le C_{a'}n^{-1/2}.
\tag{S11}
$$
The same estimates hold for the maximum of the opposite walk. Here are details to specify exactly which fluctuation estimates are used. The classical [Spitzer identity](https://doi.org/10.1090/S0002-9947-1956-0079851-X) gives
$$
\sum_{n\ge0} z^n\mathbb E_\theta e^{-a'U_n}
=\exp\left(\sum_{n\ge1}\frac{z^n}{n}\mathbb E_\theta e^{-a' S_n^+}\right)
\qquad(0<z<1).
$$
It also holds at $a'=\infty$ with the transform interpreted as the indicator of zero, by bounded convergence. Berry–Esseen gives $\Pr_\theta(S_n\le0)=1/2+O(n^{-1/2})$. The contribution from positive values to the expectation on the right is $O_{a'}(n^{-1/2})$ by the unit-interval bound. Thus each generating function is bounded above and below by constant multiples of $(1-z)^{-1/2}$.

The coefficients $p_n$ on the left are nonincreasing. Taking $z=e^{-1/n}$ and retaining the first $n+1$ terms gives $p_n=O(n^{-1/2})$. Taking $z=e^{-1/(A n)}$ with fixed large $A$, the terms before $n$ sum to at most $C\sqrt n$ by that upper bound. The rest sum to at most $(An+1)p_n$, whereas the total is at least $c_2\sqrt{An}$. Choose $A$ sufficiently large to prove the lower bound.

### Centered tilt with a strictly positive weight exponent

Suppose $\tau<\xi/2$. Choose $0<\nu<\min(\theta,\xi/2-\theta)$. Partition the $L$ increments into three consecutive blocks with lengths within one of $L/3$. For the event in $I_L$ with $j\le b+S_L<j+1$, $j\ge0$ integral, the first block must have downward displacement below $b$ and the reversed final block must have maximum below $j+1$. By (S11) and independence these conditions together have probability at most $C e^{\nu(b+j+1)}/L$. Condition on both end blocks. The middle block must put the terminal sum in an interval of length one. This has conditional probability at most $C/\sqrt L$. Weight by $e^{-\theta j}$ and sum, obtaining
$$
I_L(b)\le C e^{\nu b} L^{-3/2}.
$$
The integral in (S9) is $O(L^{-3})$.

For a matching lower bound choose a fixed $K_2>1$ sufficiently large that $\Pr_\theta(1\le S_L\le K_2)\ge c_3/\sqrt L$ for large $L$. The normal mass in this interval dominates twice the Berry–Esseen error if the width is chosen large enough. Almost surely, when the sum is in this positive interval at least one cyclic shift has all partial sums strictly positive. Start just after the unique minimum among times zero through $L-1$. By invariance under rotation the desired event of positivity and this terminal interval has probability at least $c_3 L^{-3/2}$. For every $0<b\le1$ the weight is at least $e^{-\theta(1+K_2)}$ on this event. Squaring and integrating over this fixed interval proves the lower bound.

### Centered tilt with no weight exponent

Finally suppose $\theta=\tau=\xi/2$. Omit the first-block restriction above and use the same argument with $0<\nu<\theta$. This gives $\sup_b I_L(b)=O(1/L)$. By (S10) and (S11) the integral $\int I_L$ is $O(1/\sqrt L)$, using the exponential bound on $\Pr_\theta(U_L<y)$ with exponent $\nu$. Thus $\int I_L^2=O(L^{-3/2})$.

For $1\le y\le2$ the probability of $U_L<y$ is at least $c_4/\sqrt L$ by (S11). Stop the centered tilted walk on reaching $y$ or at $L$, whichever occurs first. The upward overshoot is at most $r$. The stopped mean is zero, so
$$
\mathbb E_\theta[(y-S_L)\mathbf1_{\{U_L<y\}}]\le 2y+r .
$$
By Markov's inequality, restricting to $0<y-S_L<K_3\sqrt L$ retains at least $c_4/(2\sqrt L)$ probability for fixed large $K_3$. In (S10) this gives $\int_0^{K_3\sqrt L} I_L(b)\,db\ge c_5/\sqrt L$. Cauchy–Schwarz yields the claimed lower bound on the squared integral norm. This completes (S9), hence (S1). $\square$

## Examples and reproducible checks

**Exponential demand.** Take mean-one exponential demand, $r=1/2$, $p/h=3/2$. For any constant order $0<z<1$ write $B$ for its stationary stock. Conditional on $B+z=y$, the first two post-demand moments are $y-1+e^{-y}$ and $y^2-2y+2(1-e^{-y})$. At stationarity, first moment balance gives $\mathbb E(1-e^{-B-z})=z$ and second moment balance gives $H(z)=z^2/[2(1-z)]$. Thus $H'(1/2)=3/2$. Here $\psi(t)=e^{t/2}/(1+t)$, $\tau=1$ and $\xi>2$ since $e<3$. The excess cost at the best constant order has order
$$
\Gamma_L=\Theta\big((e/4)^L L^{-3}\big)
$$
while $\gamma=\sqrt e/2$. This is an example with an interior order and a smooth positive density on the positive half-line. The earlier theorem on dominance by a projection under exponential demand concerns a different comparison.

**Three bounded laws.** Use the price ratio $p/h=H'(r)$ in each example. All have densities strictly positive around the order.

- Let $X$ be uniform on $[-5,1]$, $r=1$. Write $\psi_0(t)=(e^t-e^{-5t})/(6t)$ for $t>0$, with $\psi_0(0)=1$. Then $\tau_0<1$ because $\psi_0'(1)>0$, and $\xi_0>2$ because $\psi_0(2)<1$. The power is $3$.
- Let $X$ have density $e^{-\xi_0 x}/6$ on $[-1,5]$, $r=5$. Its transform is $\psi_0(\xi_0-t)$, with minimizer $\xi_0-\tau_0>\xi_0/2$ and negative mean. The power is $1/2$. These two laws have the **same earlier bound base** $\gamma\approx0.4518693$, but different proposed exact bases $0.2041858$ and $0.2352137$ respectively.
- Let $X$ have density $e^{-x}/(2\sinh 1)$ on $[-1,1]$, $r=1$. Symmetry after tilting by one gives $\tau=1$, $\xi=2$. The power is $3/2$ and the base is $1/\sinh^2(1)$.

The [standard-library checks](scripts/smooth.py) use two different calculations for the survival functions of uniform increments on $[-5,1]$, $[-2,3]$ and $[-1,1]$. The last two are algebraic controls with nonnegative drift. The first recursion integrates the one-step transition on unit intervals, starting from the upper boundary. The second forms the transform of the positive part of each partial sum of $-X$ by the Irwin–Hall formula, applies the power-series identity in (S11) and inverts each exponential times inverse power by a truncated monomial. All 3,520 coefficients on 440 intervals through lead 10 agree as rational numbers. The same script integrates the reset residual by two formulas on 2,993 inputs. Removing the preceding reset payment breaks the tested inequality in 183 cases. The [record](evidence/smooth.json) also gives numerical root estimates by decimal bisection.

An optional [numerical integration](scripts/survival.py) iterates the tilted one-step operator on $I_L$ with 10 and 14 Gauss–Legendre nodes per unit interval. The two resolutions agree to relative difference below $10^{-8}$ at powers of two through 1,024. The first step uses a direct distribution check and the uniform case at leads 2, 4 and 8 is also checked against the rational survival functions. Run the script from this study using NumPy 2.3.5. The [table](evidence/survival.json) reports $M_L L^a/\rho^L$.

| Lead | Uniform | Reflected and tilted | Centered tilt |
| ---: | ---: | ---: | ---: |
| 64 | 19.55005 | 0.28834 | 4.432595 |
| 256 | 25.00719 | 0.275303 | 4.893798 |
| 1,024 | 26.88380 | 0.271906 | 5.027755 |

This comparison checks numerical stability at the listed resolutions. The table represents the auxiliary probability transform in (S9). Finding a leading constant for the **optimized cost** would require additional analysis. All data are constructed. Neither these calculations nor the asymptotic results measure operating savings at a particular retailer.
