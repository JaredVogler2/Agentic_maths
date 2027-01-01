# Refining the order grid while learning

The grid penalty in [Theorem 28](REFINEMENT.md) also emerges when the horizon and the number of ticks grow together. We give a direct proof in the Bernoulli inventory system. This bypasses the stationary balance approximation, whose error constants were allowed to depend on the grid.

Use [Theorem 21](GRID.md), including the convention that an order arriving $L\ge1$ dates later is chosen **before** observing the current demand. Let $N=n+T$, $\kappa_N=n/N\to\kappa<1$ and fix $p,K,L$. As there, $\alpha=1/(1+p)$, $\sigma^2=\alpha(1-\alpha)$, $\beta=1/(1+L\alpha)$, $A=\sigma\beta/\alpha$ and $r=\alpha+\sigma x/\sqrt N$ with $|x|\le K$. Write
$$
 F_\nu(x)=\int_0^1\Phi(-x\sqrt{\nu+(1-\nu)u})\,du,\quad
 G_\nu(x)=\int_0^1\phi(x\sqrt{\nu+(1-\nu)u})\,du,\quad
 J_\nu=\max_{0\le x\le K}xF_\nu(x).
$$
Thus $J_\kappa$ is $J(1)$ in Theorem 21. Denote by $x_*$ its unique maximizing argument, which is positive by [the uniqueness proof](REFINEMENT.md).

**Theorem 28b.** Suppose $g=g_N$ is a positive integer,
$$
 g\to\infty,\qquad g=o(\sqrt N\log N),\qquad
 \delta=\frac{\log g}{g|\log(1-\alpha)|}.
$$
With orders on the $1/g$ grid and sales observations, the per-period local minimax regret satisfies
$$
 \frac{\sqrt N}{A}V_{n,T}
   = J_{\kappa_N}+\left(\frac{x_*}{2}-J_\kappa\right)\delta+o(\delta).
 \tag{J1}
$$
The leading term uses the actual training share. Replacing it by its limit without a convergence rate could hide the correction being measured. The growth restriction above is sufficient. We make no claim that it is necessary.

In this proof $T$ is of order $N$, $1/\sqrt N=o(\delta)$ and $\log g=O(\log N)$. For the middle assertion, separate $g<N^{1/4}$ from $g\ge N^{1/4}$. All constants below may depend on $p,L,K,\kappa$ but are uniform over the local family for large $N$.

## 1. Use the position at the decision date

Use actual units of stock, $Y_t=\min(1,W_t)$, $H_t=(W_t-1)^+$, and $P_s$ the position just after ordering at date $s$. Define
$$
 z_s=\min(1,P_s)\quad(0\le s<T-L),\qquad z_s=0\quad(s\ge T-L).
$$
This exposure proxy is determined before demand and lies in $[0,1]$. For any policy of finite expected cost, writing bars for averages over the $T$ dates,
$$
 \left|\frac{\sqrt N}{A}\operatorname{Regret}_x
  -\left(x^+-x\mathbb E_x\bar z+
             \frac{\sqrt N}{A}\mathbb E_x\bar H\right)\right|
 \le C(\mathbb E_x\bar H+N^{-1/2}).
 \tag{J2}
$$
Indeed, summing the position identity (L2) gives
$$
 \sum_{s<T-L}\mathbb E P_s
 =(1+Lr)\sum_{t<T}\mathbb E Y_t+\sum_{t<T}\mathbb E H_t+O_L(1).
$$
The first $L$ stocks are zero and only a bounded number of sales terms near the ends differ from their full multiplicity. Also
$\sum_{s<T-L}\mathbb E(P_s-1)^+\le(1-r)^{-L}\sum_{t<T}\mathbb E H_t$.
This proves the needed replacement of $\mathbb E\bar Y/\beta$ by $\mathbb E\bar z$ in (L4), since $d_T(r)=\beta+O(N^{-1/2})$.

## 2. A policy attaining the upper bound

Let $\lambda=|\log(1-\alpha)|$, $k=\lceil\log g/\lambda\rceil$ and $R=L+k$. Split the $g$ ticks into a reserve of $R$ and a main part of $g-R$. Use the reserve rule from [Theorem 21](GRID.md), ordering one tick whenever its position before ordering is below $R$ and zero otherwise. In the main part use blocks of length $\lfloor\sqrt T\rfloor$ with a possible shorter final block. For the entire block either maintain position $g-R$ in the main part or place no main orders. Stock never exceeds one unit and each demand of one clears all stock. The two accounts can therefore be maintained using only sales.

The expected reserve position is bounded in ticks uniformly over dates. At most one tick arrives at a time and all stock clears with probability $r$ each date, so expected stock is at most $1/r$, and the pipeline holds at most $L$ more ticks. In a main block with no new orders, all remaining main stock has arrived within $L$ dates and then clears after a geometric waiting time of mean $1/r$. Thus the expected mean exposure $\mathbb E\bar z$ differs by $O(1/g+1/\sqrt N)$ from the expected time fraction in active blocks multiplied by $1-\delta$. This also accounts for the final $L$ dates and rounding of $R$.

**Controlling missing data.** Let $K_s$ count positive-stock dates before a block start $s$. If reserve stock is zero at any date $j\ge L$, its arrival is zero and its position before ordering at $j-L$ was full. At least $k+1$ ticks were on hand then. This requires $k$ consecutive preceding zero demands. If the history is shorter the event is impossible. Hence
$$
 s-K_s\le L+B_s,
$$
where $B_s$ counts the corresponding runs of $k$ zero demands at the indicated dates before $s$, including overlaps. Each indicator has probability at most $(1-r)^k\le2/g$ for large $N$ because $k=O(\log N)$ and $r=\alpha+O(N^{-1/2})$. For distance $1\le j<k$ the joint probability is bounded by $(1-r)^{k+j}$, and disjoint runs are independent. Therefore
$$
 \mathbb E B_s\le2s/g,\qquad \operatorname{Var} B_s\le C s/g .
$$
Request at each block start the first $l_s=\max(0,\lfloor(1-4/g)s\rfloor-L)$ readings during operation, in addition to the initial $n$. If necessary, fill any shortfall with independent Bernoulli draws at $\alpha$ for that test only. The expected shortfall is at most a constant, since for $s>0$
$$
 \mathbb E(l_s-K_s)^+
 \le\mathbb E(B_s-4s/g)^+
 \le \operatorname{Var}(B_s)/(4s/g-\mathbb E B_s).
$$
At $s=0$ it vanishes. These counts require only sales and own orders.

At a fixed block start the shortfall can be filled in analysis by fresh Bernoulli draws at $r$ to give an exact independent sample of length $n+l_s$. Indeed $K_s$ is a stopping time in the stream of readings after the training sample, with the policy's independent seed supplied separately. Prior artificial fills can be included in this seed. The number of genuine observations depends only on previously read values and independent randomness because blind dates do not alter stock through demand. Conditional on the observed history, replacing $h$ fill draws by probability $\alpha$ has total variation cost at most $C\sqrt{h/N}$ by the relative entropy bound. The resulting marginal error probability for this block differs from the independent-sample one by $O(N^{-1/2})$ by Jensen's inequality. Only the marginal decision probabilities enter the mean exposure calculation. This estimate is averaged across blocks.

**Choosing the active blocks.** Set $b=1/(2G_\kappa(x_*))$. Use an active block when the sample sum centered at $\alpha$ and divided by $\sigma\sqrt{n+l_s}$ exceeds $-b\delta$. For sample size zero use independent standard normal noise. By the Berry–Esseen bound for sums of independent Bernoulli observations, the approximation error for the sign probability is $O((n+l_s)^{-1/2}+N^{-1/2})$ for positive sample size. Here the standardized variance is $1+O(N^{-1/2})$ and the standardized mean is $x\sqrt{(n+l_s)/N}$. After averaging over dates the error is $O(N^{-1/2})$, since the initial block has weight $O(N^{-1/2})$, $l_s\ge s/2$ thereafter for large $N$, and $u^{-1/2}$ is integrable at zero. Replacing the square root in the mean by $\sqrt{(n+s)/N}$ costs $O(1/g+N^{-1/2})$. The Riemann sum error for these monotone probabilities is at most the largest block weight.

Taylor expansion as in [Section 1 of the refinement proof](REFINEMENT.md) gives the losses in (J2) at $x$ and $-x$, uniformly for $0\le x\le K$,
$$
 \begin{aligned}
 x F_{\kappa_N}(x)+\delta x[1-F_{\kappa_N}(x)-bG_{\kappa_N}(x)]+o(\delta),\\
 x F_{\kappa_N}(x)+\delta x[bG_{\kappa_N}(x)-F_{\kappa_N}(x)]+o(\delta).
 \end{aligned}
$$
The exposure approximation above and zero excess stock have been used here. By continuity and uniqueness, every sequence of magnitudes maximizing these losses tends to $x_*$. Both correction coefficients then tend to $x_*/2-J_\kappa$, proving the upper bound in (J1).

## 3. How much information can be lost early?

For each $N$ choose $x_N$ maximizing $x F_{\kappa_N}(x)$, so $x_N\to x_*>0$. Give the two drifts $\pm x_N$ equal probabilities and write $r_\pm=\alpha\pm\sigma x_N/\sqrt N$. Set
$$
 l(d)=\tfrac12\log\left(
     \frac{r_+^d(1-r_+)^{1-d}}{r_-^d(1-r_-)^{1-d}}\right)
 \qquad(d=0,1).
$$
Let $S_s$ sum $l$ over **all** $n+s$ demands available before decision $s$ under full observation. The posterior difference of the two sign probabilities with these full data is $T_s=\tanh S_s$. Expectations without a sign subscript use the equal mixture. The full-observation testing error at $s$ is $e_s=(1-\mathbb E |T_s|)/2$ and $\mathbb E T_s^+=1/2-e_s$ since $\mathbb E T_s=0$.

The likelihood-ratio cutoff in sample proportion is $\alpha+O(N^{-1})$, by Taylor expansion of the two logarithms at $\alpha$. For $m=n+s>0$, Berry–Esseen and the $O(1/\sqrt N)$ variance perturbation give
$$
 e_s=\Phi(-x_N\sqrt{m/N})+O(m^{-1/2}+N^{-1/2}).
$$
For $m=0$ the error is $1/2$. Summing and bounding the Riemann error as above,
$$
 \frac{x_N}{T}\sum_{s<T}e_s=J_{\kappa_N}+O(N^{-1/2}).
$$

Take policies within $o(\delta)$ of the scaled minimax infimum. By (J2) the average of their two scaled regrets is bounded below by
$$
 J_{\kappa_N}+D_N+
     (\sqrt N/A-C)\mathbb E\bar H-O(N^{-1/2}),\qquad
 D_N=\frac{x_N}{T}\sum_{s<T}
     \mathbb E[T_s^+(1-z_s)+(-T_s)^+z_s].
 \tag{J3}
$$
This uses that $z_s$ is known from the full history and independent seed before demand. Conditional on that history, a decision probability $z_s$ incurs exactly the displayed excess over the better sign. Both terms beyond the leading testing cost are nonnegative for large $N$. By Section 2,
$$
 D_N=O(\delta),\qquad \mathbb E\bar H=O(\delta/\sqrt N).
 \tag{J4}
$$
The second estimate is important when $g$ grows.

Fix $0<\tau<1$ and let $s_0=\lfloor\tau T\rfloor$, $h=s_0-K_{s_0}$. Thus $h$ counts concealed demands. Let $Z$ sum $l$ over the initial sample and the actual observations through dates strictly before $s_0$. Under either sign each increment has mean $O(1/N)$ and variance between two positive constants times $1/N$, by expansion or by the two-point formula with $l(1)-l(0)$ of order $N^{-1/2}$. Indicators of observation are determined before demand. Centering under each sign and using martingale orthogonality gives $\mathbb E Z^2\le C$. For every fixed $M>0$,
$$
 \mathbb E\left[\frac hN\mathbf1_{\{|Z|\le M\}}\right]
      \le C_M(D_N+1/N).
 \tag{J5}
$$

**Proof of (J5).** Condition on the sign, independent seed and observable history before $s_0$. The $h$ concealed demands are conditionally independent Bernoulli draws at the true probability. Given the seed, a fixed sales history restricts precisely the positive-stock outcomes, since a blind outcome affects neither the sale nor the next stock. Future demands are independent of these concealed outcomes.

Take any date $(1+\tau)T/2\le s<T$. The sum $W$ of $l$ over all dates from $s_0$ to $s-1$ contains a number of independent increments between a positive constant times $N$ and $N$. Its variance is bounded above and below by positive constants and its mean is bounded. When $|Z|\le M$, the conditional probability that
$$
 |Z+W|\le\sqrt{h/N}
$$
is at least $b_M\sqrt{h/N}$ for $h\ge h_0(M)$ with $b_M>0$ and $h_0(M)$ fixed. Indeed the matching normal density has a positive lower bound on $[-M-1,M+1]$, and Berry–Esseen costs at most $C/\sqrt N$ in the interval probability. Choosing $h_0(M)$ large absorbs that error.

Even after revealing all demands from $s_0$ to $s-1$, the early concealed sum has its original conditional law. Its mean is $O(h/N)$ and its standard deviation is between positive constants times $\sqrt{h/N}$. Each of its tails past $2\sqrt{h/N}$ and below $-2\sqrt{h/N}$ has probability bounded below by a fixed positive constant for $h\ge h_0(M)$ after increasing that threshold if necessary. The standardized cutoffs are bounded because $h\le N$, and the Berry–Esseen error is $O(1/\sqrt h)$ with a uniform constant since the two Bernoulli probabilities stay in a compact interior interval.

At these two tails and on the event in the preceding display the full signs are opposite with $|T_s|\ge\tanh(1)\sqrt{h/N}$. The decision $z_s$ depends only on the observable early history, seed and later demands. As its two possible error weights sum to one, its expected contribution to (J3), before the later revelation, is bounded below by a positive constant times $h/N$ on $|Z|\le M,\ h\ge h_0(M)$. The remaining $h<h_0(M)$ contributes at most $h_0(M)/N$ to the left side of (J5). Use the positive fraction of late dates and $x_N$ bounded away from zero to obtain (J5). $\square$

## 4. Counting dates near capacity

Fix $0<\epsilon<1$ and now take $k=\lceil(1-\epsilon)\log g/\lambda\rceil$. For $0\le s<s_0-k-L$ put
$$
 A_s=\mathbf1_{\{1-z_s<(1-\epsilon)\delta\}},\qquad
 U_s=\mathbf1_{\{D_s=\cdots=D_{s+k-1}=0\}} .
$$
If $A_s U_s=1$ there are fewer than $k$ ticks of space left after ordering. The next $k$ placements at $s+1,\ldots,s+k$ cannot all be positive unless $P_{s+k}>1$, since no intervening demand has consumed stock. Let $Q$ count zero arrivals at dates $1,\ldots,s_0-1$ and let $B$ count positions above one at all dates before $T-L$. Each zero arrival can account for at most $k$ of the indicated runs and each excessive position for at most one. Therefore
$$
 \sum_s A_sU_s\le k Q+B,\qquad
 \mathbb E B\le CgT\,\mathbb E\bar H.
 \tag{J6}
$$
The expectation bound uses (L2) and a position excess of at least $1/g$.

Under either sign, writing $r$ for the corresponding probability, the following estimates hold:
$$
 \begin{aligned}
 \mathbb E_r\left|\sum_s A_s(U_s-(1-r)^k)\right|
    &\le \sqrt{kT},\\
 r Q &\le h+g\sum_{t<T}H_t+|M_T|,\qquad
 \mathbb E_r|M_T|\le\sqrt T .
 \end{aligned}                                                   \tag{J7}
$$
For the first bound, group $s$ by residue modulo $k$. Each group sums martingale differences by disjointness of future runs within that group and predictability of $A_s$. Sum the square-root bounds by Cauchy–Schwarz. In the second,
$M_T=\sum_{j=1}^{s_0-1}\mathbf1_{\{q_j=0\}}(D_{j-1}-r)$
is a martingale sum because $q_j$ was chosen before $D_{j-1}$. A zero arrival after demand one forces zero stock unless there was positive excess the previous date, in which case that excess was at least $1/g$.

On both signs $(1-r)^k$ is bounded below by a constant times $g^{-1+\epsilon}$. Multiply the pathwise estimates by $\mathbf1_{\{|Z|\le M\}}$, taking absolute errors from (J7) unconditionally. Combining (J4)–(J7) and $T$ of order $N$ gives
$$
 \mathbb E\left[\mathbf1_{\{|Z|\le M\}}\frac1T\sum_s A_s\right]
 \le C_M g^{1-\epsilon}
      \left[k\left(\delta+\frac{g\delta}{\sqrt N}+\frac1{\sqrt N}\right)
             +\sqrt{k/N}\right]=o(1).
$$
Indeed $k=O(\log g)$ and $g/\sqrt N=o(\log g)$ under the stated growth condition. No conditional independence after restricting to $|Z|\le M$ is used. Its complement has probability at most $C/M^2$. Let $M\to\infty$ and then $\tau\uparrow1$. The expected fraction of all dates at which $1-z_s<(1-\epsilon)\delta$ tends to zero.

Finally retain only the first nonnegative term of $D_N$. Since $0\le T_s^+\le1$ and $\mathbb E T_s^+=1/2-e_s$,
$$
 \liminf D_N/\delta
 \ge (1-\epsilon)\left(x_*/2-J_\kappa\right).
$$
Let $\epsilon\downarrow0$. The average regret in (J3) bounds worst-case regret from below, completing (J1). $\square$

## 5. The premium for seeing only sales

Let $V^{\rm full}_{n,T}$ denote the value when every demand is observed, keeping the same oracle and order grid. Under the hypotheses of (J1),
$$
 V_{n,T}-V^{\rm full}_{n,T}
 \sim \frac A{\sqrt N}\left(\frac{x_*}{2}-J_\kappa\right)
       \frac{\log g}{g|\log(1-\alpha)|}.
 \tag{J8}
$$
Indeed the scaled full-information value is $J_{\kappa_N}+O(N^{-1/2})$. The lower bound follows from (J3), still valid with complete observations and $D_N\ge0$. For the upper bound take the same blocks as in Section 2, omit the reserve, and activate the unit base-stock rule whenever the full sum centered at $\alpha$ is positive. The expected exposure of the remaining stock after a change of action, the normal approximation and the block averaging each cost $O(N^{-1/2})$ in the scaled bound. Subtraction gives (J8).

For even finer grids, $g\ge\lceil\sqrt N\log N\rceil$, the unscaled difference is $O(N^{-1})$. To see this use the sales-based construction at $g'=\lceil\sqrt N\log N\rceil$. Its Section 2 estimates before replacing error terms by $o(\delta)$ give scaled loss at most $J_{\kappa_N}+O(\delta'+1/\sqrt N)$ where $\delta'=\log(g')/(\lambda g')=O(1/\sqrt N)$. These upper estimates use only $\log g'=O(\log N)$ and $g'\to\infty$. By [the cumulative rounding theorem](LOTS.md) the policy can be implemented on the finer grid with unchanged expectation at each law. The oracle is unchanged by (L3). This last bound gives no matching coefficient at that scale.

**Alternative route to the iterated limit.** Once (F3) and (J1) are proved, the statement (R1) also follows by a diagonal argument. For each integer $g$ choose an arbitrarily large $N_g$ with $n_g=\lfloor\kappa N_g\rfloor$ so that both the discrepancy from the fixed-$g$ limit in (F3) and $|J_{\kappa_{N_g}}-J_\kappa|$ are at most $\delta^2$, and impose $N_g\ge g^4$. Such a choice exists by convergence and continuity. Apply (J1) on this sequence to obtain (R1). The argument in [the refinement proof](REFINEMENT.md) establishes the same coefficient directly in the limiting decision experiment.

The [fine-grid argument](FINER.md) extends the premium beyond this range by allowing occasional excess stock. It uses the same local parameter family.
