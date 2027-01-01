# Integer orders turn the local problem into a stopping decision

This note uses the notation, timing and finite-horizon oracle of [Theorem 21](GRID.md). Require integer orders and observe sales. When a unit is available a demand observation becomes possible. A sale can also block further observations while replenishment is in transit. The result below reduces this problem, to first order in local minimax regret, to deciding when to stop a sequence of observations.

Write $a=\beta(1-\kappa)$, $X_v=xv+B_v$ for a standard Brownian motion $B$ with unknown drift $x\in[-K,K]$. Observe the process through time $\kappa$ without charge. Then choose a randomized stopping time $0\le S\le1$, with observations through $\kappa+a u$ available at fraction $u$ of the remaining experiment. Put
$$
 \mathcal V_K(\kappa,a)=\inf_S\sup_{|x|\le K}\{x^+-x\,\mathbb E_x S\}.
$$
Stopping rules may use an independent random seed. If $a=0$ no new signal is available after the initial reading.

**Theorem 22.** With integer orders, positive lead $L$ and only sales observed, the following limit holds.
$$
 \lim\sqrt N\,V_{n,T}=A\,\mathcal V_K(\kappa,\beta(1-\kappa)).
$$
Moreover
$$
 \mathcal V_K(\kappa,\beta(1-\kappa))\ge
 \max_{0\le x\le K} x\int_0^1
     \Phi(-x\sqrt{\kappa+\beta(1-\kappa)u})\,du=J(\beta).
$$
This gives a strict gap from full demand observation whenever $\kappa<1$. For $\kappa=1$ the two values coincide. The stopping value here specifies an experiment, not a closed form for its optimal boundary.

## 1. A finite trial budget

Take $M=\lfloor\beta T\rfloor$. After the same $n$ initial draws let a statistician observe up to $M$ more independent Bernoulli draws of parameter $r=\alpha+\sigma x/\sqrt N$, one at a time. For a randomized stopping time $0\le\tau\le M$ let the loss at $x$ be
$$
 x^+-x\,\mathbb E_x(\tau/M). \tag{Q1}
$$
Write $v_{n,T}$ for the minimax value in this experiment. We first prove $\sqrt N V_{n,T}=A v_{n,T}+o(1)$.

For an inventory policy, $Y_t$ is now zero or one. On a positive-stock date exactly one fresh observation is received. Generate these observations sequentially, omitting blind dates. The number $Q=\sum_{t<T}Y_t$ used by the policy is a stopping time in this stream after the initial sample. Given the first $j$ observations the policy can be run until either expiry or the request for observation $j+1$. At zero stock the sales record and the next stock do not depend on the unobserved demand.

The quantity $Q$ can exceed $M$, so a truncation argument is needed. By the pathwise identity in (L2),
$$
 Q+L\sum_{t<T}D_tY_t
 \le T+\sum_{s=0}^{T-1-L}(P_s-1)^+ +2L^2. \tag{Q2}
$$
At most $2L^2$ sales terms are missing at the two ends, and the first $L$ stocks are zero. Also $\sum_t(D_t-r)Y_t$ has mean zero and second moment at most $T$. Restricting as in Theorem 21 to policies with worst regret $O(N^{-1/2})$, we obtain
$$
 \mathbb E(Q-M)^+
  =O_{L,p,K}(\sqrt T+T/\sqrt N+1).
$$
Indeed (L2) bounds the expected positive excess of positions by $b_r^{-1}\sum h_t$, and $(1+Lr)^{-1}=\beta+O(N^{-1/2})$. The constant here can also depend on the fixed uniform bound on scaled regret. Clip to $\tau=\min(Q,M)$. Using (L4), dropping its nonnegative overflow charge and replacing $\mathbb E Q/T$ by $\beta \mathbb E \tau/M$ introduces at most $o(1)$ in a lower bound on scaled cost, uniformly in $x$. This gives the desired lower bound.

Conversely, use the unit base-stock rule until the proposed statistician stops, ordering zero thereafter. When $\tau=0$ order nothing. At a date on which the statistician stops after seeing demand, the unit on hand precluded a simultaneous new order under the unit rule. No feedback from that demand was used prematurely. A remaining unsold unit is observed until it sells or time expires, adding at most $1/r$ observations in expectation. If the horizon cuts the experiment short, the number of missing observations is bounded above by $(M-Q^{\rm unit})^+$ under the same sequence of available observations, where $Q^{\rm unit}$ is the count for continuous unit operation. For that policy the underlying position identities have $P_s=1$ and $H_t=0$. The argument for (Q2) then works in both directions, giving
$$
 \mathbb E|Q^{\rm unit}-M|=O_{L,p,K}(\sqrt T+T/\sqrt N+1).
$$
There is no overflow. Thus the scaled regret of this implementation equals $A$ times (Q1) up to $o(1)$ uniformly over stopping rules and $x$. This proves the reduction.

## 2. Passage to the Gaussian experiment

For any fixed integer $d\ge1$ restrict stopping to fractions $j/d$, $0\le j\le d$, rounding the discrete trial counts down to whole numbers. Taking the next available endpoint instead of any proposed stopping time changes the loss by at most $K(1/d+1/M)$ in the finite experiment and $K/d$ in the Brownian experiment. This rounding is admissible since the stopping event is known by the later date. At a grid date a decision may be simulated from the successive block totals and independent randomization. Conditionally on each total, Bernoulli orders within a block are uniformly permuted, and Brownian bridges conditional on their endpoints are independent of the drift.

We give the details justifying comparison of these experiments even for discontinuous decision rules. Include the initial sample as its own block. For each fixed block let $\ell/N\to v$. A block with $v=0$ is asymptotically uninformative by the relative entropy bound of Theorem 21 and can be replaced by draws at $\alpha$. For $v>0$ write $B_\ell$ for its binomial total. Add independent jitter $U$ uniform on $[-1/2,1/2)$ and form
$$
 Z=\frac{B_\ell+U-\ell\alpha}{\sigma\sqrt N}.
$$
Rounding recovers $B_\ell$. Uniformly over $|x|\le K$, the law of $Z$ converges in total variation to a normal of mean $xv$ and variance $v$. To see this, for $|k-\ell r|\le C\sqrt\ell$ Stirling's formula and Taylor expansion, uniformly in the compact interior range of $r$, give
$$
 \Pr(B_\ell=k)=
 \frac{\exp[-(k-\ell r)^2/(2\ell r(1-r))]}
      {\sqrt{2\pi\ell r(1-r)}}(1+O_C(\ell^{-1/2})).
$$
After division by the jitter-cell width $1/(\sigma\sqrt N)$ these piecewise constant densities converge uniformly on each bounded interval to the indicated density. Uniform second-moment bounds control the tails. Conversely a normal increment can be rounded with outer values clipped to $[0,\ell]$, since this deterministic map recovers the original count from the jittered law and cannot increase total variation.

The initial increment has length $\kappa$ and the subsequent $d$ increments have length $a/d$. The transformations operate separately as each block becomes available. Summing their total variation errors for fixed $d$ yields $o(1)$ uniformly, including for randomized decisions based on the past. The losses are bounded by $K$. The two grid values therefore converge to each other. Now let $d$ tend to infinity to prove the stopping limit.

## 3. Why the gap is strict

At each fraction $u$, deciding whether $S>u$ is a test based on observations to time $\kappa+au$. At the two alternatives $\pm x$ with equal weights, its error is at least $\Phi(-x\sqrt{\kappa+au})$. This follows by thresholding the sufficient final reading for the drift, with fair randomization if the elapsed information time is zero. Integrate these testing errors over $u$ and use $\mathbb E S=\int_0^1\Pr(S>u)\,du$ to obtain the claimed lower bound. For $\kappa<1$ and $L\ge1$, $\beta<1$, so evaluation at a positive maximizer for $J(1)$ gives strict separation. For $\kappa=1$ take $S=1$ on a positive initial reading and zero otherwise. This rule attains the bound simultaneously for both signs of every $x$. $\square$

## 4. A quantitative price of sales-only feedback

For $\kappa<1$ the lower bound $\mathcal V_K\ge J(\beta)$ is itself **strict**. Fix a positive maximizing $x$ for $J(\beta)$ and put $v(u)=\kappa+a u$. Under the equal mixture of $\pm x$, a sign error relative to the most powerful test at fraction $u$ costs an additional $|\tanh(x X_{v(u)})|$ in conditional testing error. This follows by writing the likelihood ratio as $\exp(2xX_{v(u)})$. For $1/4\le u\le3/8$, the event
$$
 X_{v(u)}<-d,\qquad X_{v(u+1/2)}>d
$$
has positive probability for any fixed $d>0$ because the two times are positive and distinct. A stopping decision cannot indicate stop at the first fraction and continue at the second. Thus on this event the sum of its two excess testing errors is at least $\tanh(xd)$. Integrate in $u$ over this interval. The paired intervals are disjoint, giving a strictly positive bound independent of the rule. This proves strictness after taking the infimum.

**Corollary 22a.** Suppose $n/N\to0$ and $K\ge2/\sqrt\beta$. For each fixed lead, let $R$ be the ratio of the limiting scaled local minimax regret with integer orders and only sales observed to the corresponding constant with full demand observed. Then
$$
 \sqrt{1+L\alpha}<R<
 \frac4{\sqrt{2e}}\sqrt{1+L\alpha}.
$$
At holding cost one, penalty one and lead six, the ratio is strictly greater than **two** for $K\ge4$. These are limits for fixed $L$ and a sufficiently wide local family, not a uniform-in-lead statement.

*Proof.* Write $f(y)=y\int_0^1\Phi(-y\sqrt u)\,du$. For $y>0$,
$$
 f(y)=\frac{2}{y}\int_0^y z\Phi(-z)\,dz<\frac1{2y}
$$
by the second moment of a standard normal. Integration by parts gives $f(1)=1/2-\exp(-1/2)/\sqrt{2\pi}>1/4$, so the global maximum lies below two in its argument. For the specified $K$, $J(\beta)=J(1)/\sqrt\beta$ and strictness gives the first inequality.

For the upper bound let $Z_u=X_{\beta u}/\sqrt\beta$ and stop on first hitting $-b$ or at one, with $b=1/\sqrt{2e}$. This process has unit variance rate and drift $y=x\sqrt\beta$. At $y<0$, optional stopping at the bounded stopping time yields $y\mathbb E S=\mathbb E Z_S\ge-b$. At $y>0$, apply the same argument to the exponential martingale $\exp(-2y Z_u)$. The probability of hitting the boundary by one is at most $\exp(-2yb)$. Consequently $y(1-\mathbb E S)\le y\exp(-2yb)\le1/(2eb)=b$. This bounds the stopping value by $b/\sqrt\beta$. Divide by $J(1)>1/4$. $\square$

The reduction uses integer quantities to identify a positive-stock period with a full unit of exposure. With fractional quantities exposure and information have different weights. The [proof for fine grids](GRID.md) exploits exactly that difference. See also the [computational tests](GRID_CHECKS.md) and the [literature screen](GRID_SOURCES.md).
