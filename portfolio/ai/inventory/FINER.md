# When keeping a spare tick is cheaper than leaving space

At high precision a retailer can send one tick on every date. This reveals every post-startup binary demand. A sufficiently long run of zero demands will sometimes push stock above one. Allowing that rare overflow changes the leading cost of acquiring information.

Use the model of [Theorem 21](GRID.md) with fixed $L\ge1,p,K$, $\kappa_N=n/N\to\kappa<1$ and $N=n+T$. Use $F_\nu,J_\nu,x_*,A,\beta$ and the sales and full-observation minimax values of [Theorem 28b](JOINT_GRID.md). All limits below compare with the same finite-horizon known-law oracle. Write $\lambda=-\log(1-\alpha)$.

**Theorem 28c.** On every grid the full-observation value satisfies

$$
 \frac{\sqrt N}{A}V^{\rm full}_{n,T}=J_{\kappa_N}+O(N^{-1}).
 \tag{Q1}
$$

For integer $g=g_N\to\infty$ with $g=o(N\log N)$, set

$$
 \eta_N=\frac{\log\min(g,\sqrt N)}{\lambda g}.
$$

The sales-only value and premium satisfy

$$
 \begin{aligned}
 \frac{\sqrt N}{A}V_{n,T}
 &=J_{\kappa_N}+\big(x_*/2-J_\kappa\big)\eta_N+o(\eta_N),\\
 V_{n,T}-V^{\rm full}_{n,T}
 &\sim\frac{A}{\sqrt N}\big(x_*/2-J_\kappa\big)\eta_N .
 \end{aligned} \tag{Q2}
$$

For $g\ge N\log N$ the premium is $O(N^{-3/2})$. The proof gives no matching coefficient at this last scale.

For example at $g\sim N^{3/4}$ the leading premium is two thirds of what extrapolating the iterated limit in [Theorem 28](REFINEMENT.md) would suggest. The new logarithm comes from balancing the cost of holding occasional excess stock against the cost of keeping part of the position free.

## 1. Retain the exact sign-dependent factors

All constants in this argument are uniform in the local family for sufficiently large $N$. Write $r_\pm=\alpha\pm\sigma x/\sqrt N$ for $x\in[0,K]$ and

$$
 \gamma_\pm(x)=\frac{1+L\alpha}{1+Lr_\pm}.
$$

Let $z_s=\min(P_s,1)$ before demand and after ordering at $s<T-L$, and zero afterwards. Capital $H$ denotes excess stock as in (L1). Bars denote averages over the $T$ dates. For any policy of finite expected cost, the scaled regrets $\mathcal R_\pm(x)$ obey

$$
 \mathcal R_\pm(x)=\gamma_\pm(x)x
 \begin{cases}
   1-\mathbb E_+\bar z,&+,\\
   \mathbb E_-\bar z,&-
 \end{cases}
 +\frac{\sqrt N}{A}\mathbb E_\pm\bar H
 + O(\mathbb E_\pm\bar H+N^{-1}).
 \tag{Q3}
$$

Indeed the position identity used in (J2) gives $(1+Lr)\mathbb E\bar Y=\mathbb E\bar z+O(\mathbb E\bar H+1/T)$. Use $d_T(r)=(1+Lr)^{-1}+O(1/T)$ in (L4), keeping the factor at $r$.

Take $x_N$ maximizing $f_N(x)=x F_{\kappa_N}(x)$ on $[0,K]$, so $x_N\to x_*>0$. At $x_N$ weight the two signs by

$$
 w_\pm=\frac{1+Lr_\pm}{2(1+L\alpha)}.
$$

They sum to one and $w_\pm\gamma_\pm=1/2$. The classification part of their weighted risk therefore uses **equal** sign weights. All subsequent posteriors, testing errors and unsubscripted expectations use equal weights. In particular $T_s$ denotes the full-data posterior difference in (J3) and $e_s=(1-\mathbb E|T_s|)/2$. Define

$$
 D_N(z)=\frac{x_N}T\sum_{s<T}\mathbb E
 [T_s^+(1-z_s)+(-T_s)^+z_s].
$$

Conditional on full data and the seed, subtract the better sign decision. Equation (Q3) yields for some $c_0>0$

$$
 \max_\pm \mathcal R_\pm(x_N)
 \ge x_N\bar e+D_N(z)+c_0\sqrt N\,\mathbb E\bar H-O(N^{-1}).
 \tag{Q4}
$$

## 2. Testing to one further order

At date $s$ let $m=n+s$ and $C_s$ be the number of ones in the initial sample and *all* prior operational demands. For a fixed count offset $c$ define

$$
 B_s(c)=\mathbf1_{\{C_s-m\alpha>c\}} .
$$

The full-data likelihood test for $\pm x_N$ has a threshold $k_s$ in counts with $k_s-m\alpha=O(1)$. Indeed its cutoff proportion is $\alpha+O(1/N)$ by the two logarithm expansions in [Section 3 of the joint proof](JOINT_GRID.md).

Here are two uniform estimates.

1. For any integer threshold $k$ with $|k-m\alpha|\le C$, the probability under $r_\pm$ of at least $k$ successes is $\Phi(\pm x\sqrt{m/N})+O_C((m+1)^{-1/2})$. Its derivative in $x$, keeping $k$ fixed, is $\pm\sqrt{m/N}\,\phi(x\sqrt{m/N})+O_C(N^{-1/2})$.
2. The full-observation testing term satisfies
$$
 x_N\bar e=J_{\kappa_N}+O(N^{-1}). \tag{Q5}
$$

The probability estimate follows by Berry–Esseen. To see the derivative and the improved average, differentiate the binomial tail. Its derivative is

$$
 \pm\frac{\sigma m}{\sqrt N}
 \Pr_{r_\pm}\{\mathrm{Bin}(m-1,r_\pm)=k-1\}.
$$

For large $m$, at parameter $\alpha$ the point probability is $(1+O_C(m^{-1}))/(\sigma\sqrt{2\pi m})$ by Stirling's formula. Put $t=\sigma x/\sqrt N$. The log ratio for parameter $\alpha\pm t$ is

$$
 (k-1)\log(1\pm t/\alpha)+(m-k)\log(1\mp t/(1-\alpha))
 =-\frac{m x^2}{2N}\ \pm v+O_C(N^{-1})
$$

where $v=O_C(N^{-1/2})$. The linear coefficient is bounded because $k-1-(m-1)\alpha=O_C(1)$. The cubic term is $O(m t^3)$ and the remaining error is $O_C(t^2+m t^4)$. This proves the derivative estimate. Averaging the two point probabilities cancels $v$, leaving relative error $O_C(1/m)$. Thus the derivative of the equal-weight classification error for the fixed threshold differs from the derivative of $\Phi(-x\sqrt{m/N})$ by $O_C((mN)^{-1/2})$ for $m\ge1$. Bounded $m$ satisfy these bounds directly, including a test constant on every possible outcome.

Use the likelihood threshold chosen for $x_N$ and hold it fixed as $x$ varies from zero to $x_N$. Both errors start at $1/2$. Integration gives the last error bound also for the values at $x_N$. A sample of size zero contributes exactly $1/2$. Since $T\asymp N$, the mean of $(mN)^{-1/2}$ over positive sample sizes is $O(1/N)$. The monotone Riemann sum costs $O(1/T)$, proving (Q5).

## 3. A decision on every date

Take a virtual system of capacity one. The decision uses the initial sample and all operational demands after the first $L$ dates and before $s$. Compute the centered count using this shorter sample's own size. When the result exceeds a fixed integer $c$, replenish to position one. Otherwise order zero. Let $Z_s(c)$ be the resulting post-order position for $s<T-L$ and zero afterwards. It is binary. Missing observations during the first $L$ dates do not affect virtual stock, which starts empty.

For $s<T-L$,

$$
 \begin{aligned}
 \Pr_\pm\{Z_s(c)\ne B_s(c)\}&\le C_1/\sqrt{m+1},\\
 \mathbb E_\pm[(1+|C_s-m\alpha|)\mathbf1_{\{Z_s(c)\ne B_s(c)\}}]
    &\le C_c/\sqrt{m+1}.
 \end{aligned} \tag{Q6}
$$

The first constant is independent of $c$. Dropping the startup demands moves the centered count by at most $L$, giving these bounds for the activation decision by the maximum binomial point mass bound. There can also be positive position after a decision to place no order. If the last activation was at $s-j$, the virtual unit was on hand by $s-j+L$ unless consumed. Its survival requires $(j-L)^+$ subsequent zero demands starting there. The shorter centered count at $s-j$ must have been in $(c,c+j]$ since the current one is at most $c$. This event depends on earlier data and is independent of the required zeros. Its probability is at most

$$
 \frac{C(j+1)}{\sqrt{1+n+(s-j-L)^+}} .
$$

On this event of survival and crossing, $|C_s-m\alpha|\le |c|+2j+L$. Multiply by the geometric zero-run probability and sum over $j$. For $j+L\le m/2$ the denominator is comparable to $\sqrt{m+1}$. The other terms have a geometric tail, proving (Q6).

Two consequences will be used. First, $D_N(Z(c))=O_c(1/N)$. The likelihood threshold differs from $m\alpha$ by a bounded amount, so (Q6) also holds with its decision in place of $B_s(c)$. Moreover $|T_s|\le C(1+|C_s-m\alpha|)/\sqrt N$ by the linear log likelihood and $|\tanh u|\le |u|$. Average the second bound, allowing the final $L$ dates their trivial unit cost.

Second, the derivative in $x$ of $\mathbb E_\pm[\bar Z(c)-\bar B(c)]$ is $O_c(N^{-1/2})$. Differentiate each finite probability sum. Its likelihood score has magnitude at most $C|C_s-mr_\pm|/\sqrt N\le C(1+|C_s-m\alpha|/\sqrt N)$. Use (Q6) and average. At the last $L$ dates the expected absolute score is bounded by a constant by its second moment.

## 4. Balancing the two signs

For any known $0\le\eta\le C_2/\sqrt N$ use the proxy risks

$$
 \begin{aligned}
 U_+(c,x)&=\gamma_+(x)x[1-(1-\eta)\mathbb E_+\bar Z(c)],\\
 U_-(c,x)&=\gamma_-(x)x(1-\eta)\mathbb E_-\bar Z(c).
 \end{aligned}
$$

We claim that a mixture, chosen at the outset, of two fixed count offsets achieves

$$
 \max_{0\le x\le K,\pm} U_\pm(x)
 \le J_{\kappa_N}+\eta(x_N/2-J_{\kappa_N})+O(N^{-1}).
 \tag{Q7}
$$

At $x_N$ the weighted mean is

$$
 \eta x_N/2+(1-\eta)[x_N\bar e+D_N(Z(c))]
 =J_{\kappa_N}+\eta(x_N/2-J_{\kappa_N})+O_c(N^{-1})
$$

by (Q5) and (Q6). To equate the two signs choose offsets $c=M,-M$ for a sufficiently large **fixed** integer $M$. With the full count threshold at zero, and omitting $\gamma_\pm,1-\eta$, the two proxy risks differ by $O(N^{-1/2})$ by the probability approximation in Section 2. Passing from the full threshold to $Z(c)$ at the same $c$, and restoring the factors, costs at most $C_3/\sqrt N$ independently of $c$ by (Q6). On the positive fraction of dates with $m\ge N/2$, each integer count within $M+1$ of $m\alpha$ has probability at least $c_1/\sqrt N$ under each sign for large $N$. The constant $c_1>0$ can be chosen independently of fixed $M$, by the point estimate in Section 2. Raising the full threshold from zero to $M$ thus raises the positive risk and lowers the negative risk by at least a constant times $M/\sqrt N$, since $x_N$ stays away from zero. Lowering it reverses the changes. Choose $M$ large enough that these effects dominate the errors. The two differences then bracket zero. Mixing to equate signs uses only the specified local family.

It remains to control other magnitudes. For each of these offsets, uniformly on $[0,K]$,

$$
 \frac{d}{dx}\big[U_\pm(c,x)-f_N(x)\big]=O_M(N^{-1/2}).
$$

Indeed use the probability and derivative estimates of Section 2 with (Q6) and its derivative consequence. The Riemann approximations for both functions have error $O(1/T)$ by uniform bounded variation in the time coordinate. Differentiating the factors $\gamma_\pm$ costs $O(N^{-1/2})$ as well.

For some fixed $b>0$ and large $N$, $f_N(x)\le f_N(x_N)-b(x-x_N)^2$ on this interval. To see this, recall [the uniqueness argument](REFINEMENT.md). At any stationary maximum of $xF_\nu(x)$ the derivative has the sign of the integral $I(x)=\int_{x\sqrt\nu}^x y h(y)\,dy$ with positive factor $2/((1-\nu)x^2)$, where $h(y)=\Phi(-y)-y\phi(y)$. At a root the two endpoints straddle the only sign change, so $I'(x)=x[h(x)-\nu h(x\sqrt\nu)]<0$. The local curvature bound persists for nearby $\nu$, including truncation at $K$. If the limiting endpoint has strictly positive derivative, its local linear bound suffices. Compactness and uniqueness give the bound away from the maximum.

Apply the derivative estimate also to the mixture and maximize $-b(x-x_N)^2+O_M(|x-x_N|/\sqrt N)$. The increase over the common value at $x_N$ is $O(1/N)$. This proves (Q7). With $\eta=0$ the virtual policy is feasible under full observation on every grid, with zero excess. Equations (Q3)–(Q5) and (Q7) now give (Q1).

## 5. The cost of sending a tick unconditionally

Fix any $c_2>0$ and consider $g\ge c_2\sqrt N\log N$. Take

$$
 R=\left\lceil\frac{\log\sqrt N}{\lambda}\right\rceil,\qquad
 \eta=R/g.
$$

Multiply every order of the virtual unit policy in (Q7) by $1-\eta$. Add **one tick to every order** arriving by the end, even when the virtual order is zero. The first $L$ demands were never needed. Every subsequent stock is positive, so an exact sale reveals the demanded bit and the virtual policy can be simulated.

Write $W_t^0$ for virtual stock. At $t\ge L$ define $Q_t=g[W_t-(1-\eta)W_t^0]$. Then $Q_L=1$, $Q_t\ge1$ and

$$
 Q_{t+1}\le1+(Q_t-RD_t)^+.
$$

For zero demand this is equality. For unit demand the virtual stock clears and the scaled virtual stock at the start of the period was at most $1-R/g$. Subtract the common scaled arrival to obtain the inequality.

There is a uniform geometric bound. Set $z=1-\alpha+\log N/\sqrt N$, eventually below one. We have $z^R=O(N^{-1/2})$ since $R=O(\log N)$. Hence $1-r+r z^R\le z$ for all large $N$. Inductively $\Pr(Q_t-1\ge j)\le z^j$ for all integers $j\ge0$. For $j\ge1$ the next tail is bounded by $(1-r)z^{j-1}+r z^{j-1+R}$. Consequently

$$
 \mathbb E Q_t=O(1),\qquad
 \mathbb E H_t\le \frac{\mathbb E(Q_t-R)^+}{g}
 \le \frac{z^R}{g(1-z)}=O\left(\frac{1}{g\sqrt N}\right).
$$

The physical capped stock differs from $(1-\eta)W_t^0$ by at most $Q_t/g$. Applying (L4) and the position identity to the virtual part, the physical scaled regret differs from its corresponding proxy in Section 4 by $O(1/g+1/N)$. This includes the holding cost of all overflow. By (Q7),

$$
 \frac{\sqrt N}{A}V_{n,T}
 \le J_{\kappa_N}+(x_N/2-J_{\kappa_N})\frac{\log\sqrt N}{\lambda g}
       +O(1/g+1/N).
 \tag{Q8}
$$

This proves the fine-grid upper bound in (Q2). For $g\ge N\log N$ it proves the last assertion by (Q1) and the information ordering.

## 6. A matching lower bound despite overflow

Still take $g\ge c_2\sqrt N\log N$ and now $g=o(N\log N)$. Here $\eta_N=\log\sqrt N/(\lambda g)$ and $1/N=o(\eta_N)$. For policies within $o(\eta_N)$ of the scaled minimax infimum, (Q4), (Q5) and (Q8) imply

$$
 D_N(z)=O(\eta_N),\qquad \mathbb E\bar H=O(\eta_N/\sqrt N).
$$

Use the proof of [Theorem 28b](JOINT_GRID.md), equations (J5)–(J7), with its same full posterior, equal sign mixture, fixed $\tau,\epsilon,M$ and date $s_0$. The only change to the run count is

$$
 k=\left\lceil(1-\epsilon)\frac{\log\sqrt N}{\lambda}\right\rceil,\qquad
 A_s=\mathbf1_{\{1-z_s<(1-\epsilon)\eta_N\}}.
$$

This still leaves fewer than $k$ ticks of room, and $(1-r)^k\ge c_3N^{-(1-\epsilon)/2}$ under both signs. With $Z$ denoting the observed likelihood statistic in (J5), the same counting inequalities give

$$
 \mathbb E\left[\mathbf1_{\{|Z|\le M\}}\frac1T
           \sum_{s<s_0-k-L} A_s\right]
 \le C_M N^{(1-\epsilon)/2}
    \left[
    k\left(\eta_N+\frac1N+\frac{g\eta_N}{\sqrt N}+\frac1{\sqrt N}\right)
       +\sqrt{k/N}\right]=o(1).
$$

Indeed $g\eta_N=O(\log N)$, $\eta_N=O(N^{-1/2})$ and $k=O(\log N)$. The position excess term accounts for possible over-ordering even on histories where the next demands will be zero. As before, let $M\to\infty$ and $\tau\uparrow1$. The expected fraction of dates having $1-z_s<(1-\epsilon)\eta_N$ tends to zero. Retaining the positive-sign term of $D_N(z)$ gives

$$
 \liminf D_N(z)/\eta_N\ge (1-\epsilon)(x_*/2-J_\kappa).
$$

Send $\epsilon\downarrow0$ and apply (Q4) and (Q5).

For $g=o(\sqrt N\log N)$, (J1) gives the same assertion. If $\sqrt N<g=o(\sqrt N\log N)$, replacing $\log g$ there by $\log\sqrt N$ changes the correction by a relative $o(1)$. Every subsequence has a further subsequence on which the ratio to $\sqrt N\log N$ tends to zero or is bounded below by a positive constant. This proves (Q2) on the stated range. $\square$

## Checks and limits

The [offline checks](scripts/finer.py) use no external data. Run `python -ISB scripts/finer.py` and compare with [the record](evidence/finer.json). The small-horizon test fixes one training bit, eight operational dates, $g=9$, $R=2$, three offset choices, three leads and $\alpha\in\{1/5,1/2,4/5\}$. It enumerates 13,824 path and policy combinations, including 4,356 with physical overflow. It checks the observation and queue inequalities on each path and the weighted posterior identities with rational arithmetic. A second recursion checks 45,406 geometric tail inequalities, and a third computes the exact virtual-position probabilities for two thresholds at $N=64,256$ and mixes them to equate the proxy risks.

For $n=0,x=1$ the normal testing integral equals $1/2-\phi(1)$. The equal-prior binomial testing errors are evaluated exactly through $N=1024$ at four square horizons. The largest absolute difference from that integral multiplied by $N$ in the twelve checks is below $0.122$. These are finite tests of individual steps. They supply neither a proof of the asymptotic rate nor a uniform numerical error bound.

The argument needs exact sales, a positive fixed lead and quantities that can temporarily produce more than one unit of stock. A hard inventory cap would invalidate the upper construction. The fixed penalty, interior threshold and binary demand are used both in the oracle terms and the testing estimates. See [prior work on censored learning](GRID_SOURCES.md) for the distinction from global regret results.
