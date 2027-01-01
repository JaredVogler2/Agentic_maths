# How the support of bounded demand changes the value of adaptation

This supplement proves Theorems 6b and 6c of the [inventory paper](paper.md). All orders may be arbitrary nonnegative reals. At a strict interior kink the exponential base is fixed by drift and the stationary stock tail. A finer scale depends on which positive stocks can occur close to zero. An additive lattice, a three-point law with one irrational increment and a mixed law give three different orders of magnitude after the same normalization.

## Statements

Use the timing, initial conditions and cost definition in the [general-demand supplement](GENERAL.md). Demand is bounded, nonnegative and i.i.d. with mean $\mu$. Fix $0<r<\mu$ with $\Pr(D<r)>0$. For positive costs $p,h$ assume
$$
H'_-(r)<\alpha=p/h<H'_+(r),\qquad
H(z)=\mathbb E\sup_{n\ge0}(S_n+n(z-r)).
$$
Here $X=r-D$, $S_n$ sums $n$ fresh increments with $S_0=0$, $X\in[-m,M_+]$ for fixed positive bounds, and
$$
c=-\mathbb E X,\qquad \sigma^2=\operatorname{Var}X,\qquad
\mathbb E e^{\xi X}=1,\quad \xi>0.
$$
Write $P$ for the transition of the reflected stock $B_{j+1}^y=(B_j^y+X_j)^+$ from $B_0^y=y$ and $B$ for a stationary stock independent of future increments. As in Theorem 5, put
$$
u(y)=\sum_{j\ge1}\Pr\left(\min_{1\le i\le j}(y+S_i)>0\right),
\qquad \bar u=\mathbb E u(B)=H'_-(r),\qquad f_L=P^L u .
$$
For $a>\bar u$ define
$$
b_L(a)=\min\{b\in\mathbb Z_{\ge0}: f_L(b)>a\},\quad b_L=b_L(\alpha),
\quad s_L=\sqrt{\frac{\log L}{L}},\quad T_L=e^{-\xi b_L}s_L .
$$
The integer grid locates the threshold. It imposes no restrictions on the stock, orders or increments. All logarithms are natural. The adaptive gain is $\Gamma_L=C_{\mathrm{COP}}(r,L)-\mathrm{OPT}(L)$.

**Theorem 6b.** Under the stated assumptions,
$$
\begin{aligned}
\log\Gamma_L&=-\xi b_L+o(1/s_L),\\
b_L&=cL-\sigma\sqrt{L\left[\log L-2\log\log L+
\log\frac{\sigma^2}{2\pi c^2(\alpha-\bar u)^2}+o(1)\right]} .
\end{aligned} \tag{R1}
$$
There is a dichotomy at the scale of the **exact** threshold,
$$
\Gamma_L=
\begin{cases}
\Theta(T_L),&\Pr(X\in h_0\mathbb Z)=1\text{ for some }h_0>0,\\
o(T_L),&\text{otherwise}.
\end{cases} \tag{R2}
$$
The first condition is equivalent to $\Pr(0<B<\delta)=0$ for some $\delta>0$. There is no restriction on the maximum upward jump in lattice units. The error in the expansion for $b_L$ need not be bounded, so substituting the expansion into a multiplicative estimate is unjustified.

**Theorem 6c.** The following two cases specify the smaller order in (R2).

1. Suppose the law of $X$ is a sum of a measure on $h_0\mathbb Z$ and a measure $\nu$ such that for some $0<\beta\le1$ and all sufficiently small $z>0$,
$$
c_1 z^\beta\le \nu((0,z))\le
\sup_{x\in\mathbb R}\nu((x,x+z))\le c_2 z^\beta
$$
with $c_1,c_2>0$. Then $\Gamma_L=\Theta(T_L s_L^{1/\beta})$. In particular bounded density with a positive lower bound just to the right of zero for the continuous part gives $\Theta(e^{-\xi b_L}\log L/L)$. Here $\beta$ is a concentration exponent local to this supplement.
2. For $r=3$, $X=2,-3,-\sqrt2$ with probabilities $1/6,1/3,1/2$ and $\alpha=131/200$, one has $\Gamma_L=\Theta(T_L/\log L)$.

These are assertions at fixed laws as $L$ grows. Theorem 6a already gives a positive gain at every positive lead. The kink forces an exact finite return with positive probability. Thus even a nonlattice example here has atoms. The claims do not address a smooth optimum or a derivative endpoint.

## Locating the threshold

By Theorem 6a, $\pi_0=\Pr(B=0)>0$ and for $b>0$,
$$
e^{-\xi(b+M_+)}\le\Pr(B\ge b)\le e^{-\xi b}.
$$
The lower bound uses $M_+$ as an upper bound on the overshoot. At the first nonpositive time $\tau_y$ of the unreflected walk from $y$, the overshoot lies in $[-m,0]$. The stopped-mean argument of Theorem 5 gives $u(y)=\mathbb E\tau_y-1=y/c+O(1)$. For any fixed $a>0$,
$$
0\le u(y+a)-u(y)\le1+u(a),\qquad u(y+m+1)\ge 1+u(y).
$$
For the first inequality the larger trajectory at $\tau_y$ is at most $a$. For the second even the worst first step leaves more than $y$. Consequently $f_L$ is nondecreasing and unbounded. The suffix formula $B_L^y=\max(B_L^0,y+S_L)$ gives
$$
0\le f_L(y+a)-f_L(y)\le (1+u(a))\Pr(y+a+S_L>0).
$$

Equation (F) in the main paper applies unchanged. Its Berry–Esseen estimate and exponential bound use bounded increments without an arithmetic restriction. For $x=(cL-y)/(\sigma\sqrt L)>0$ with $x^2=\log L-2\log\log L+v+o(1)$ and fixed $v$,
$$
f_L(y)=\bar u+\frac{\mathbb E(y+S_L)^+}{c}+o(1)
\longrightarrow \bar u+\frac{\sigma e^{-v/2}}{c\sqrt{2\pi}} .
$$
Indeed the error in replacing $u(B_L^y)$ by $u(B_L^0)+(y+S_L)^+/c$ vanishes unless $y+S_L>0$. Its magnitude there is at most $C(1+B_L^0)$, which has bounded second moment. The empty-start mean tends to $\bar u$. Bracketing $v$ and using monotonicity proves the threshold formula in (R1) for every fixed $a>\bar u$ in place of $\alpha$.

For any fixed $C>0$, uniformly for $|b-b_L(a)|,|y|\le C\log L$, this gives
$$
\Pr(b+S_L\ge y)\sim \frac{c(a-\bar u)}{\sigma}s_L,
\qquad f_L(b+m+1)-f_L(b)\ge\kappa s_L . \tag{R3}
$$
For the first estimate use the normal tail as in Theorem 5, since the squared standardized threshold changes by $o(1)$ and the absolute Berry–Esseen error is $o(s_L)$. For the second restrict to $b+S_L\ge B_L^0$ and use the lower increment bound for $u$. Removing $B_L^0>C_1\log L$ costs $o(s_L)$ for fixed large $C_1$. In particular $\kappa>0$ can be chosen independent of any fixed shift for all sufficiently large $L$. The upper increment bound gives $f_L(b_L)=\alpha+O(s_L)$.

## An upper comparison with unused residuals

We extend the projection proof of Theorem 6 and retain half of every tangent residual for a second comparison. Write $s=s_L$, $f=f_L$. Use the two-sided stationary comparison stock $B_t$ and the history $\mathcal F_t$ just before demand $D_t$ as in Theorem 6a. The order $q_t$ that arrives at $t$ is known at $t-L$. Let $J_t$ be the policy's carry-in stock and put $A_t=J_t-B_t$, $d_t=q_t-r$.

### Slopes at ties

Use $w_\theta$ of Theorem 6a, $u=w_0$, $\omega=w_1-u$, $M=1+w_1(0)$ and $D_w=\mathbb E\omega(B)=H'_+(r)-\bar u$. Separating at $\tau_y$ gives $w_\theta(y)=u(y)+\Pr(y+S_{\tau_y}=0)\theta(1+w_\theta(0))$. Thus $0\le\omega\le M$, and $w_{\theta(a)}=u+a\omega$ with
$$
\theta(a)=\frac{a M}{1+u(0)+a\omega(0)},\quad 0\le a\le1 .
$$
Choose $a_{\max}$ strictly between $(\alpha-\bar u)/D_w$ and one, and put $\eta=1-\theta(a_{\max})>0$. For a fixed $0<\zeta<1$ to be chosen, set
$$
\ell_L(b)=(1-\zeta)\frac{(\alpha-f(b))^+}{D_w},\qquad
\theta_t=\theta(\ell_L(B_{t-L})) .
$$
For all sufficiently large $L$, $0\le\ell_L\le a_{\max}$ since $f(0)\to\bar u$. The oscillation of $\ell_L$ and $\theta\circ\ell_L$ over any fixed bounded distance is $O(s)$ on the whole half-line. Use the increment bound up to $b_L$ plus that distance, and zero above $b_L$. This needs no continuity of $f$. Bounded motion gives $|\theta_{t+i}-\theta_t|\le C i s$.

Write $a_\theta(z)=\mathbf{1}_{\{z>0\}}+\theta\mathbf{1}_{\{z=0\}}$. The residual
$$
R_t=A_{t+1}-a_{\theta_t}(B_t+X_t)(A_t+d_t)
$$
is nonnegative. For a horizon $n$, let $v_n^{(n)}=0$ and set
$$
v_t^{(n)}=\mathbb E[a_{\theta_t}(B_t+X_t)(1+v_{t+1}^{(n)})\mid\mathcal F_t],
\quad v_t=\lim_{n\to\infty}v_t^{(n)},\quad
G_L(b)=\mathbb E[v_t\mid B_{t-L}=b].
$$
The conditional functions are defined for every real $b\ge0$ by starting the comparison at $b$ at placement and integrating the subsequent independent steps. This also gives the conditional expectation given the full placement history.

The product argument in (H1) yields $|v_t-w_{\theta_t}(B_t)|\le Cs(1+u(B_t))$. A changed factor requires a tie, and after a first hit of zero the return probabilities at offsets $j$ are bounded by $\Pr(S_j=0)\le\psi^j$ for small $\lambda>0$ with $\psi=\mathbb E e^{\lambda X}<1$. Thus the same summation of $(\tau_y+j)\psi^j$ applies. In particular $G_L\ge f$ and
$$
G_L(b)=f(b)+\ell_L(b)\mathbb E\omega(B_L^b)+O(s(1+f(b))).
$$
For $b\le b_L+C_0$ with any fixed $C_0$, a discrepancy from the empty-start stock at $L$ requires $b+S_L>0$, of probability $O(s)$ by (R3) and monotonicity. Coupling from zero to stationarity fails with exponentially small probability by Theorem 6a. Since $\omega$ is bounded and $f(b)=O(1)$ here,
$$
G_L(b)=f(b)+(1-\zeta)(\alpha-f(b))^++O(s).
$$

### Exact return lengths and credits

Let $\mathcal R=\{j\ge1:\Pr(S_j=0)>0\}$. Theorem 6a gives $\mathcal R\ne\varnothing$ from the kink. Write $d=\gcd\mathcal R$ and choose a finite subset $\mathcal E$ with the same gcd, possible since successive gcds stabilize. Use $\mathcal E=\{1\}$ if zero has positive mass. Otherwise, for each $e\in\mathcal E$ select one positive-probability word of atoms with sum zero. Order all positive entries first and then all negative entries. Its proper nonempty partial sums are strictly positive. Write $\pi_e$ for its product probability and $e_*=\max\mathcal E$.

For $L\ge e_*$, consider the word of length $e$ ending at $t$ with $B_{t-e+1}=0$. On the strictly positive intermediate steps reflection can only increase $A_{i+1}$ above $A_i+d_i$, and $A_{t-e+1}\ge0$. At the terminal tie,
$$
R_t\ge\eta\left(\sum_{i=t-e+1}^t d_i\right)^+ .
$$
Two different credited words cannot end together, even if they share their last increment. The longer word would require a strictly positive stock where the shorter one requires zero.

The order changes are known at $t-L$. The event's conditional probability is $\pi_e P^{L-e+1}(B_{t-L},\{0\})$. We use only half the residual. As in Theorem 6, any measurable functions satisfying
$$
0\le x_e(b)\le \tfrac12\eta\pi_e P^{L-e+1}(b,\{0\})
$$
give signed expected credits of $x_e(B_{t-L})\sum_{i=t-e+1}^t d_i$ for these windows. The probability bound needed below also holds for longer offsets. Uniformly for $b\le b_L+C\log L$ and integers $0\le j\le C\log L$ with fixed $C$,
$$
P^{L-j}(b,\{0\})\ge \pi_0-O(s). \tag{R4}
$$
Indeed the chain from zero is dominated by the stationary chain. A discrepancy at $L-j$ requires $b+S_{L-j}>0$, which implies $b+S_L>-jm$. Apply (R3) at the largest allowed $b$.

Conditioning each change at its own placement date as in Theorem 6 gives the combined coefficient
$$
Q=G_L+\sum_{e\in\mathcal E}U_e(P)x_e,\qquad U_e(z)=1+z+\cdots+z^{e-1}.
$$
The terms cover each slot in a block once. We next make $Q$ agree exactly with $\alpha$ below the threshold up to a bounded margin.

### The projection for general support

Let $h_L=\alpha-G_L$. We construct a signed function $Y$ with
$$
U_d(P)Y=h_L,\qquad Y(b)=h_L(b)/d+O(s)\qquad (b\le b_L+C_0).
$$
For $f-\bar u$, put $g_n=P^n(I-P)u$ and $Y_0=\sum_{j\ge0}g_{L+jd}$. The coupling bound in Theorem 6a gives absolute convergence uniformly on compact sets. Each fixed power of $P$ passes through the series since motion is bounded. Telescoping yields $U_d(P)Y_0=f-\bar u$.

Here $(I-P)u(y)=1-(1+u(0))\Pr(y+X\le0)$ is constant above $m$. Prepend one independent increment to a common path of $n$ steps as in (H4). The terminal stocks are $\max(B_n^0,b+X+S_n)$ and $\max(B_n^0,b+S_n)$. Therefore
$$
|g_{n+1}(b)-g_n(b)|\le C\Pr(-M_+\le b+S_n\le2m).
$$
Below this strip the terminal stocks agree. Above it both exceed $m$. Summing from $n=L$ gives $O(s)$ uniformly on $b\le b_L+C_0$. From the strip, the expected number of visits is uniformly bounded by the exponential drift estimate. Starting outside, first condition on a hit. At $L$ the probability of being above $-C_1\log L$ is $O(s)$ by (R3) and monotonicity. From farther below, reaching the strip has probability at most $\exp(-\xi(C_1\log L-M_+))=O(s)$ for fixed large $C_1$. Comparing each first term of a $d$-block with its average now gives $Y_0=(f-\bar u)/d+O(s)$.

For $G_L-f$ define $E_{t,k}$ by $B_{t+1},\ldots,B_{t+k}>0$ and $B_{t+k}+X_{t+k}=0$. The positive run is empty at $k=0$. With $c_i=\theta_i(1+v_{i+1})$, set
$$
Z(b)=\mathbb E\left[\sum_{j\ge0}c_{t+jd}\mathbf{1}_{E_{t,jd}}\ \middle|\ B_{t-L}=b\right].
$$
The events are disjoint, with $c_i\le M$ at a tie. Summing instead over all offsets $k$ gives $G_L-f$ by separating at the first nonpositive step. For $0\le r'<d$ the equality
$$
E_{t,jd+r'}=E_{t+r',jd}
$$
holds almost surely from every fixed initial state. If the right event held with a zero in the skipped stocks, the last such zero would start a segment summing exactly to zero in $jd+1,\ldots,jd+r'$ steps. All these lengths have zero return probability by the definition of $d$. The terminal factor is unchanged. Conditioning at $t+r'-L$ gives $U_d(P)Z=G_L-f$.

For two starting states at fixed bounded distance on the stated range, suffix coupling gives disagreement probability $O(s)$ at arrival. On agreement the first-tie events are identical. The comparison histories stay within the initial distance, so every future parameter differs by $O(s)$. At the common terminal tie the next stocks are zero. Telescoping products from zero bounds the difference of the continuation coefficients by $Cs\sum_{j\ge1}j\Pr(S_j\ge0)=O(s)$. Hence $Z$ has oscillation $O(s)$ over fixed bounded distances, and $Z=(G_L-f)/d+O(s)$. Taking $Y=(\alpha-\bar u)/d-Y_0-Z$ proves the claim.

### Enforcing the half capacities

The polynomial construction following (H4) applies to any finite set of lengths of gcd $d$. Choose polynomials $R_e$ with $\sum_e U_e R_e=U_d$ and $R_e(1)=d/(e|\mathcal E|)$. Use $y_e=R_e(P)Y$. Then $\sum_e U_e(P)y_e=h_L$, and for $b\le b_L+C_0$,
$$
y_e(b)=\frac{\zeta(\alpha-f(b))^+}{e|\mathcal E|}+O(s).
$$
Indeed $f(b)\le\alpha+O(s)$ here. Each fixed power of $P$ applied to $Y$ gives $\zeta(\alpha-f(b))^+/d+O(s)$ by bounded motion, allowing a larger fixed margin.

Choose $\zeta$ small enough that $\zeta\alpha/(e|\mathcal E|)<\eta\pi_e\pi_0/4$ for all $e$. Set $x_e=y_e^+$ up to $b_L+M_+e_*$ and zero above. These meet the half capacities by (R4). Through $b_L$ the next $e_*$ transitions cannot exceed the cutoff, so clipping only increases $Q$. Above $b_L$, $G_L\ge f>\alpha$. The lower increment bound in (R3) implies $y_e\ge0$ below $b_L-K$ for some fixed $K$. Start from $f(b_L-1)\le\alpha$, move left by sufficiently many fixed blocks and then use monotonicity. Write $q(b)=Q(b)-\alpha$ for the marginal cost excess. The subscripted $q_t$ continues to denote order quantities. The excess is nonnegative and equals zero below $b_L-K-M_+e_*$. For a fixed large $C$ and $v=b-b_L$,
$$
q(b)=O((1+|v|)s)\quad (v\le C\log L),\qquad q(b)=O(1+v)\quad(v>C\log L).
$$
The first estimate uses the bounded cutoff, (R3) and the expression for $G_L$ with $\ell_L=0$ above $b_L$. The second follows from $v_t\le w_1(B_t)\le u(B_t)+M$ and the global increment bound on $f$. Summing over unit bins with the stationary exponential tail gives, for fixed $a\ge1$ and $C$ sufficiently large,
$$
\mathbb E[q(B)^a\mathbf{1}_{\{B\le b_L+C\log L\}}]=O(e^{-\xi b_L}s^a),\qquad
\mathbb E[q(B)\mathbf{1}_{\{B>b_L+C\log L\}}]=o(e^{-\xi b_L}s^a). \tag{R5}
$$

### Finite costs

For the cost lower bound it suffices to consider bounded orders, by the order clipping argument of Theorem 6a. One may take a deterministic cap equal to $k$ times a demand upper bound with integer $k>\alpha$. The comparison can grant access to past demands in proving this bound. For fixed $L$, monotone convergence and $v_t\le w_1(B_t)$ give $\mathbb E(v_t-v_t^{(n)})\to0$ as $n-t\to\infty$. Bounded order changes make the replacement error $o(n)$ after summation. This avoids any need for uniform convergence over real stocks.

Multiply the tangent identity by $1+v_{t+1}^{(n)}$, condition, telescope and use the half credits above. The multiplier on $R_t$ is at least one. The initial weight is integrable against $B$, the terminal weight vanishes and inventory balance adds a nonnegative terminal stock term. Initial and final missing windows cost $O(1)$ in expectation for fixed $L$. Thus for the expected average cost $C_n^\pi$ of any capped policy,
$$
\frac{C_n^\pi-C_{\mathrm{COP}}(r,L)}{h}
\ge \frac1n\sum_{t=L}^{n-1}\mathbb E\left[
q(B_{t-L})d_t+\tfrac12 R_t\right]-o_n(1). \tag{R6}
$$
Since $d_t\ge-r$, (R5) with $a=1$ gives $\Gamma_L=O(T_L)$. The reserved half will yield smaller bounds.

## What small positive excursions can pay

Fix one return word of length $e_0\in\mathcal E$. For $k\equiv1\pmod{e_0}$ and $x>0$ put
$$
N_k(x)=\Pr(S_1>0,\ldots,S_k>0,\ S_k\le x).
$$
We allow $1\le k\le C'\log L$ for any fixed $C'$ and all sufficiently large $L$. At an arrival $t\ge L$ write $z_t=d_t^-=(r-q_t)^+$ and $b=B_{t-L}$. For $b\le b_L+C\log L$ there is a constant $c_0>0$ independent of $k,L,x$ such that
$$
\mathbb E\left[\sum_{i=t-k}^{t} R_i\ \middle|\ \mathcal F_{t-L}\right]
\ge c_0 N_k(x)(z_t-x)^+. \tag{R7}
$$
The estimate also holds for $x$ chosen from the placement history. If $z_t=0$ the right side is zero.

To prove (R7), first require $B_{t-k}=0$, $X_{t-k}<0$, followed by the positive excursion in $N_k(x)$. Conditional probability is at least $\tfrac12\pi_0\Pr(X<0)N_k(x)$ by (R4) with the larger of $C,C'$. At the reset $R_{t-k}=A_{t-k+1}$, and all following slopes through $t$ are one. Thus the sum of residuals equals
$$
A_{t+1}-\sum_{i=t-k+1}^t d_i
\ \ge\ -x-d_t-W,\qquad W=\sum_{i=t-k+1}^{t-1}d_i .
$$
Every $d_i$ here is known at $t-L$. Nonnegativity therefore gives a conditional lower bound proportional to $N_k(x)(-x-d_t-W)^+$.

Next partition the $k-1$ earlier changes in $W$ into blocks of length $e_0$. For each block require comparison stock zero at its start followed by the fixed return word. Its conditional probability is at least $\pi_0\pi_{e_0}/2$ by (R4). Its terminal residual pays at least $\eta$ times the positive part of the block sum. These terminal dates are distinct, and summing expectations gives a second conditional lower bound proportional to $W^+$. This argument needs no joint occurrence of different word events. For $k=1$, $W=0$. Since $(-x-d_t-W)^++W^+\ge(z_t-x)^+$, averaging the two bounds and using $N_k(x)\le1$ proves (R7). One may take $c_0=\tfrac14\pi_0\min\{\Pr(X<0),\eta\pi_{e_0}\}$.

Each residual occurs in at most $k+1$ windows with this fixed $k$. Use the half left in (R6), omit the first $k$ possible end dates there, and put $a_k(x)=c_0 N_k(x)/(2(k+1))$. For stocks in the band the net contribution per slot in (R6), after conditioning, is bounded below by
$$
-q(b)z_t+a_k(x)(z_t-x)^+ . \tag{R8}
$$
Above the band the bound $-r q(b)$ suffices. All omitted dates have bounded expected effect at fixed $L$. In particular, if $a_k(x)\ge\sup_{b\le b_L+C\log L}q(b)$ then the loss in (R8) is at most $x q(b)$. The reset and the preceding exact returns have different purposes. Dropping the reset can leave a positive initial stock discrepancy uncharged. Dropping the return blocks can leave a reduction hidden by earlier order increases.

## Lower bounds by reducing an order

For $0<\delta\le r$ define
$$
u_\delta(y)=\sum_{j\ge1}\Pr\left(\min_{1\le i\le j}(y+S_i)\ge\delta\right),
\qquad T(\delta)=\mathbb E(u-u_\delta)(B).
$$
The difference $u-u_\delta$ is bounded between zero and $1+u(r)$ uniformly. It can start only at the first strictly positive stock below $\delta$ before a nonpositive step. From there the remaining expected count is at most $u(r)$. Also $T(\delta)\to0$ as $\delta\downarrow0$. A useful quantitative bound is
$$
T(\delta)\le (1+u(r))\sum_{n\ge1}n\Pr(0<S_n<\delta). \tag{R9}
$$
Indeed if the first small positive value occurs at time $j$ from stationary stock, it equals $B+S_j$. The stationary $B$ is attained by some finite past suffix, possibly empty. Hence a suffix ending at $j$ of some length $n\ge j$ must have total in $(0,\delta)$. Sum over $n$ and $1\le j\le n$, using independence and the first-entry bound.

At a decision $t\ge L$ with $J_t\ge b$, reduce the order to $r-\delta$ if none of the preceding $2L$ decisions used a reduction. Otherwise order $r$. Compare to the full-order stock $\widetilde B_t$ from empty. The pipeline from $t$ through $t+L-1$ consists of full orders at a reduction decision, and the reduced arrival is followed by at least $L-1$ full orders. The order-$r$ continuation from actual stock is dominated by the shadow. Its stock exceeds the reduced continuation by $\delta$ at each of the next $L$ endings starting with the reduction as long as it has stayed at or above $\delta$ since that arrival.

Thus the conditional expected saving on this block is at least $\delta$ times the forecast $P^L u_\delta(b)$ truncated to its first $L$ survival indicators. We use monotonicity of this **truncated** sum in the actual starting stock before estimating the omitted tail at $b$ alone. For $b\le cL$ the omission is $O(e^{-\epsilon_0 L})$ for some $\epsilon_0>0$, uniformly in $\delta$. Choose $\lambda>0$ small with $2\lambda<\xi$ and $e^{\lambda c}\psi^2<1$ for $\psi=\mathbb E e^{\lambda X}$. The omitted $j$th probability for $j>L$ is at most $(\mathbb E e^{\lambda B})\psi^j+e^{\lambda b}\psi^{L+j}$ by the suffix formula. The savings windows are disjoint.

Let $D_*,R_*$ denote any joint subsequential limits of the expected mean inventory difference and reduction frequency. Both inventories are dominated in distribution by $B$, so endpoints vanish and the corresponding cost gain is $hD_*-p\delta R_*$. Put $F=\Pr(B>b+\delta)\asymp e^{-\xi b}$ uniformly for $0<\delta\le r$ and $b>0$, using the lower tail bound at $b+2\delta$. If $P^L u_\delta(b)\ge\alpha+v$ with the truncation error at most $v/2$, then
$$
D_*/\delta\ge(\alpha+v/2)R_*,
\qquad F\le D_*/\delta+(2L+1)R_* . \tag{R10}
$$
Indeed a high shadow slot either has actual inventory below $b$, costing more than $\delta$ in stock difference, or falls in the $2L+1$ slots starting at a reduction decision. The strict shadow tail passes to the limit by monotone convergence of the empty-start maximum.

For $b\sim cL$ we may sharpen the last inequality to
$$
R_*\le C F,\qquad F\le D_*/\delta+C'\sqrt{F R_*}. \tag{R11}
$$
A reduction requires $J_t\ge b$. Given this decision, for $0\le j\le 2L$,
$$
\Pr(J_{t+j}\ge b\mid\mathcal F_t)
\le e^{-\xi b}+e^{\lambda(J_t-b)}\psi^j
$$
by domination by the full-order continuation. Also $\mathbb E[\mathbf{1}_{\{J_t\ge b\}}e^{2\lambda(J_t-b)}]=O(F)$ by the stationary tail. Sum over $j$ and apply Cauchy–Schwarz to the reduction indicator times $e^{\lambda(J_t-b)}$, averaged over dates and paths. The first term contributes $O(L F R_*)$, absorbed since $R_*=O(F)$ and $LF\to0$. All constants are uniform over $0<\delta\le r$.

### The logarithmic scale

Fix $\epsilon>0$ and let $b=b_L(\alpha+\epsilon)$. Choose fixed $\delta$ with $T(\delta)<\epsilon/4$. Coupling at $b$ with the stationary stock fails with probability $O(s)$ by (R3). The bounded difference between $u$ and $u_\delta$ gives $P^L u_\delta(b)>\alpha+\epsilon/2$ for large $L$. Also $b\le cL$. Equation (R10) gives a gain $\Omega_\epsilon(e^{-\xi b}/L)$ on every subsequence. By the threshold expansions,
$$
s\big[b_L(\alpha+\epsilon)-b_L(\alpha)\big]\longrightarrow
\sigma\log\left(1+\frac{\epsilon}{\alpha-\bar u}\right).
$$
Multiply the logarithmic lower bound by $s$ after adding $\xi b_L$, then let $\epsilon\downarrow0$. Together with $\Gamma_L=O(T_L)$ this proves (R1). No uniformity in $\epsilon$ is required.

### A criterion for matching lower bounds

If $0<\delta_L\le r$ and $T(\delta_L)=O(s)$, then
$$
\Gamma_L=\Omega(\delta_L T_L). \tag{R12}
$$
Indeed at $b=b_L+K$ for any fixed shift $K$ the coupling above gives $P^L(u-u_{\delta_L})(b)\le C s$. The constant can be chosen independent of the fixed shift for all sufficiently large $L$ depending on $K$, by the common tail equivalent in (R3). Use the lower increment in (R3) a sufficiently large fixed number of times to obtain $P^L u_{\delta_L}(b)\ge\alpha+\kappa s$ for one such $K$. This $b$ still satisfies $b\le cL$ eventually.

Use (R10) and (R11) with $v=\kappa s$. If $R_*$ is at least a small fixed multiple of $F$, the gain $h\delta_L(D_*/\delta_L-\alpha R_*)$ is $\Omega(\delta_L F s)$. Otherwise (R11) gives a gain $\Omega(\delta_L F)$ by choosing that multiple sufficiently small. The estimates hold on every subsequence and therefore give (R12) for the limsup cost. The policy uses only carry-in stock and its previous orders.

## Which laws attain the lattice order?

If $X$ is supported on $h_0\mathbb Z$, the stationary supremum lies there too and $T(h_0)=0$ by (R9). The chance of a positive step implies $h_0\le r$. Equation (R12) gives $\Omega(T_L)$, matching (R6).

Conversely let $\mathcal S$ be the support of $X$, containing both signs. The closure of the semigroup of finite sums of its elements is the closed additive subgroup they generate. For each nonzero $x\in\mathcal S$ choose $y$ of opposite sign in $\mathcal S$. Positive integers $m',n'$ make $m'x+n'y$ arbitrarily close to zero, exactly zero for a rational ratio and by rational approximation otherwise. Hence $(m'-1)x+n'y$ approximates $-x$. The closed semigroup contains all inverses. A closed subgroup with both signs is either an additive lattice or the whole line, according as its positive members have positive infimum or reach arbitrarily close to zero.

In the second case fix any $\epsilon>0$ and $w\in\mathcal S$. By density choose $x_1,\ldots,x_j$ in $\mathcal S$ with
$$
0<w+e_0(x_1+\cdots+x_j)<\epsilon .
$$
Form a word with one $w$ and $e_0$ copies of each $x_i$. Put the positive entries first, then zeros, then negatives. Every partial sum is strictly positive. These inequalities and the terminal upper bound persist in small neighborhoods of the entries, which have positive product probability. Its length $k=1+je_0$ meets (R7) and $N_k(\epsilon)>0$. Starting from zero under stationarity proves $\Pr(0<B<\epsilon)>0$, since $\pi_0>0$. This establishes the stated equivalence of supports. Also a translated lattice $a+h_0\mathbb Z$ under the kink assumption is contained in an additive lattice after refinement. An exact return of length $j$ forces $ja/h_0$ to be integral.

For this fixed $k$, $a_k(\epsilon)>0$. The supremum of $q$ over the band tends to zero. Equation (R8) therefore bounds the loss there by $\epsilon q(b)$ eventually. By (R5) with $a=1$ and fixed large $C$,
$$
\limsup_{L\to\infty}\Gamma_L/T_L\le C_2\epsilon .
$$
Here $C_2$ is independent of $\epsilon$ because the first comparison and its band were fixed before choosing the word. Letting $\epsilon\downarrow0$ proves (R2). $\square$

## Two smaller rates

### A continuous component with controlled concentration

Use the first law class in Theorem 6c. For $0<\delta<h_0$ sufficiently small, $0<S_n<\delta$ requires at least one step from $\nu$. On this event $e^{\lambda S_n}\ge1$. Union over the position of such a step, condition on the others and use the interval bound on $\nu$ to obtain
$$
\Pr(0<S_n<\delta)\le n\, e^{\lambda M_+} c_2\delta^\beta\psi^{n-1}.
$$
Thus $T(\delta)=O(\delta^\beta)$ by (R9). Use $\delta_L=s^{1/\beta}$ in (R12).

For the other direction take $k=1$ and $x=z_t/2$ whenever $z_t>0$. Then $N_1(z_t/2)\ge c_3 z_t^\beta$ for $0<z_t\le r$, using monotonicity for larger arguments. By (R8) the loss inside the band is bounded by
$$
\sup_{z\ge0}\{q(b)z-c_4 z^{1+\beta}\}
=O(q(b)^{1+1/\beta}).
$$
Use (R5) with $a=1+1/\beta$ to conclude $\Gamma_L=O(T_L s^{1/\beta})$.

For an explicit family take $r=2$, $p/h=3/4$, and let $X$ equal $-1$ with probability $31/64$, zero with probability $1/2$ and $U^{1/\beta}$ with probability $1/64$, with $U$ uniform on $(0,1)$. The drift is negative. Concavity of $x^\beta$ on $[0,1]$ gives the concentration bounds with both constants $1/64$. The finite maximum identity used in Theorem 6a gives
$$
\bar u=\sum_{n\ge1}\Pr(S_n>0),\qquad
\bar w_1=\sum_{n\ge1}\Pr(S_n\ge0).
$$
Since $\psi=\mathbb E 2^X\le99/128$, a union over the position of a continuous step, necessary for a positive sum, gives
$$
\bar u\le \sum_{n\ge1}\frac{n}{32}(99/128)^{n-1}
=\frac{512}{841}<\frac34<1\le\bar w_1 .
$$
The final inequality counts all-zero paths. This example realizes every exponent in the first assertion of Theorem 6c.

### Three atoms with one irrational step

Let $r=3$, $X=2,-3,-\sqrt2$ with probabilities $1/6,1/3,1/2$. Then $c=2/3+\sqrt2/2$, $\sigma^2=14/3-c^2$. Every exact zero sum omits the irrational step and has length divisible by five. The word $(2,2,2,-3,-3)$ gives $d=e_0=5$. The derivative series above through $n=180$, with omitted sum bounded by $(523/648)^{181}/(1-523/648)<7.39\cdot10^{-17}$ since $\mathbb E(3/2)^X<523/648$, give
$$
0.651385382315\le\bar u\le0.651385382316,\qquad
0.656585673697\le\bar w_1\le0.656585673698 .
$$
Thus $131/200$ is strictly interior. The law is nonlattice because its nonzero steps have irrational ratios.

A unit reduction need not save a full unit while the full-order stock stays positive. At stock three and lead one, two successive $-\sqrt2$ increments leave $3-2\sqrt2$ under full orders, so a unit reduction at the second arrival saves only $3-2\sqrt2$.

If $S_n=A-j\sqrt2>0$ for integers $A,j$ with $0\le j\le n$, then $0<A\le 2n$ and
$$
S_n=\frac{A^2-2j^2}{A+j\sqrt2}\ge\frac1{4n}.
$$
Choose $\delta_L=1/(4C_3\log L)$ with fixed large $C_3$. The sum in (R9) starts beyond $C_3\log L$, giving $T(\delta_L)=O(s)$ by the geometric bound on $\Pr(S_n>0)$. Therefore (R12) gives $\Gamma_L=\Omega(T_L/\log L)$.

For the matching upper bound we need a short positive excursion of small final height with length one modulo five. Define integers $u_j,v_j$ by
$$
u_j+v_j\sqrt2=(3+2\sqrt2)^j,\qquad
k_j=u_j+2v_j .
$$
Then $u_j^2-2v_j^2=1$. The recurrence $(u,v)\mapsto(3u+4v,2u+3v)$ returns to $(1,0)$ modulo five after six steps and gives $(17,12)$ at step two. For $j=2,8,14,\ldots$ we have $k_j\equiv1\pmod5$. These lengths diverge, with successive length ratios bounded by $7^6$. Use $u_j$ copies of $2$ then $2v_j$ copies of $-\sqrt2$. All partial sums are positive and the final height is
$$
x_j=2u_j-2v_j\sqrt2=\frac2{u_j+v_j\sqrt2}\le\frac3{k_j}.
$$
Choose the largest of these lengths $k=k_j\le(\log L)/(4\log6)$ for large $L$. Hence $k=\Theta(\log L)$ and $N_k(x_j)\ge6^{-k}\ge L^{-1/4}$. The coefficient $a_k(x_j)$ in (R8) is at least a fixed multiple of $L^{-1/4}/\log L$, which exceeds $\sup_{b\le b_L+C\log L}q(b)=O(s\log L)$ eventually. Thus the loss in the band is at most $x_j q(b)=O(q(b)/\log L)$. Use (R5) with $a=2$ for the upper tail, since $s^2=o(s/\log L)$, and with $a=1$ in the band. This proves the upper bound and Theorem 6c. The spacing between the selected lengths can be large, so the argument supplies an asymptotic order without a useful finite-lead onset. $\square$

## Exact checks and failure controls

### An additive lattice with jumps of three and five

Take $r=6$, $X=3,5,-1$ with probabilities $1/16,1/16,14/16$. Then $c=3/8$ and $\sigma^2=183/64$. At stationarity strict reflection occurs exactly at $B=0,X=-1$. The mean reflection is $c$ by first-moment balance, so $\pi_0=3/7$. Second-moment balance gives $2c\mathbb E B=\mathbb E X^2-c$, hence $\mathbb E B=7/2$. Since the downward step is one, $u(y)=8y/3-1$ on positive integers, $u(0)=4/3$ by one step and $w_1(y)=u(y+1)$ on nonnegative integers. Thus $\bar u=28/3$ and $\bar w_1=11$, making $\alpha=10$ interior. One may take $\mathcal E=\{4,6\}$ with $d=2$. The return words $(3,-1,-1,-1)$ and $(5,-1,-1,-1,-1,-1)$ share their last step. Here
$$
R_4=(5-7z^2+5z^4)/12,\qquad R_6=(7-5z^2)/12
$$
satisfy $U_4R_4+U_6R_6=U_2$ and the required values at one.

The [reflected calculation](scripts/bounded.py) iterates $P$ on $u$, checking 39,348 short paths by full enumeration. A [separate calculation](scripts/bounded_retest.py) kills an unreflected walk on crossing above zero. Indeed $(I-P)u$ as given above yields
$$
f_L(b)=u(b)-L+(1+u(0))\sum_{j=1}^L\Pr(B_j^b=0).
$$
Reversal identifies the last probability as $\Pr(S_j\le-b,\max_{1\le i\le j}S_i\le0)$. The two calculations use integer masses and agree at all 1,024 leads. At leads $128,256,512,1024$ the thresholds are $21,49,116,266$. The [reflected record](evidence/bounded.json) includes floating-point diagnostics of the threshold expansion. The [reversal record](evidence/bounded_retest.json) includes outward-rounded neighboring forecasts at those four leads.

### Timing, returns and reductions

The reflected calculation checks 480,544 suffix paths, 1,613 terminal ties and 13,495 comparisons outside the prepended-step strip across three laws. Using the wrong period produces 88 failures. All 5,880 tested polynomial comparisons fail if $U_2$ is omitted. Mistiming the probability in the return credit by one step changes 924 of 1,400 comparisons. Its clipping check uses geometric demand $\Pr(D=j)=2^{-j-1}$, $h=2,p=5,k=3$ in Theorem 6a. On nine possible half-unit order sizes, an adaptive finite dynamic program minimizes original minus clipped cost through horizon five. With cap five, the good-event probability is $219/256$ and the minima are zero over 6,454 cached states. Cap $1/2$ gives a one-period minimum of $-3/4$.

The separate calculation checks $X=3,-1,\sqrt2,-\sqrt2$ with probabilities $1,7,1,1$ over ten, a nonlattice law with return period two. Over 349,520 path prefixes it records 3,965 terminal ties, 263 return credits, no double count and 528 failures under incorrect period four. On the lattice and three-atom irrational examples, it compares the two stocks at 400,428 window endings per law for reductions of one or one half. Strict positivity overstates the saving at 18,557 endings on the irrational law. Requiring stock at least the reduction size passes throughout. The finite controls test these identities and do not establish the asymptotic estimates.

### Checking the reserved residuals

The [excursion calculation](scripts/excursions.py) and its [record](evidence/excursions.json) check (R7) by separate paths. For the length-41 word the check uses the reset $-3$, the 17 positive steps and 24 irrational steps. Order changes at positions $1,20,40,41$ in units of $1/32$ range over $-96,-3,-1,0,1,3,96$ and the initial actual stock is $0,4$ or $7$. On the same orders eight separate hypothetical return paths check the terminal residuals with tie slope $1/2$. In 7,203 windows the excursion residual sum plus twice the eight terminal residuals always covers $(z_t-x_j)^+$. Omitting the reset gives 264 failures and omitting the preceding return terms gives 480. These path sums test the algebra before averaging over the separate event probabilities. The omissions test this algebra only. Reflected and reversed killed recursions agree on 1,104 zero-stock probabilities for the same law. Shifting the reset and return start dates one step earlier changes 4,987 of 5,508 conditional probabilities.

The same calculation checks 1,004,730 step count vectors through length 180 and the exact height and congruence properties at 21 selected lengths. Very long words are checked through the integer recurrence alone. For the mixed law at nine exponents $\beta=1/d$ the conditional integral on the continuous component is $\mathbb E(v-U^d)^+=d v^{1+1/d}/(d+1)$ for $0\le v\le1$. For $1<v\le2$ it is $v-1/(d+1)$. With $v=z-A$, the reset residual $A$ plus this integral covers the same integral at $z$. Rational grids give 7,749 comparisons and 189 checks of the normalized maximum $\sup_{0\le z\le2}\{yz-\mathbb E(z-U^d)^+\}=y^{d+1}/(d+1)$ for $0\le y\le1$.

Run [replay.py](replay.py) with assertions enabled to recompute all three records. The [source ledger](SOURCES.md) distinguishes the use of standard walk identities from the candidate inventory results.
