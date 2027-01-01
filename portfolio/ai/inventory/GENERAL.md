# The adaptive exponential base at every strict interior kink

This supplement proves Theorem 6a of the [inventory paper](paper.md). It determines the exponential base under a weaker distributional assumption than the two-sided estimate (H). The proof allows unbounded and nonlattice demands. It uses an exact return to the reflecting boundary over several periods in place of any assumption that the demand can equal the order in a single period.

## Model and result

An order $q_t$ arrives in period $t$ and is chosen before demand $D_{t-L}$ at its placement date $t-L$. Initial inventory is zero, as are the first $L$ arrivals. With carry-in $J_t$, the next inventory is $J_{t+1}=(J_t+q_t-D_t)^+$ and cost is $hJ_{t+1}+p(D_t-J_t-q_t)^+$. Unsatisfied demand is lost. Orders and stocks may be arbitrary nonnegative real numbers. The cost of a policy is the limsup expected average cost. The infimum over all causal policies is $\mathrm{OPT}(L)$ and the cost of placing the same order $r$ at each decision date is $C_{\mathrm{COP}}(r,L)$. All notation below is local to this supplement.

**Theorem 6a.** Take i.i.d. nonnegative demands of finite mean $\mu$ and positive costs $h,p$. Let $0<r<\mu$ satisfy $\Pr(D<r)>0$. Put $X=r-D$, $c=\mu-r$, $S_0=0$ and $S_k=\sum_{j=0}^{k-1}X_j$. Define
$$
H(z)=\mathbb E\sup_{k\ge0}\big(S_k+k(z-r)\big).
$$
Suppose the ratio is strictly inside a kink,
$$
H'_-(r)<p/h<H'_+(r).
$$
Let $\xi>0$ be the unique positive solution of $\mathbb E e^{\xi X}=1$. Then $r$ uniquely minimizes the constant-order cost. For every positive integer lead time that cost exceeds the optimal adaptive cost, and
$$
\lim_{L\to\infty}\big(C_{\mathrm{COP}}(r,L)-\mathrm{OPT}(L)\big)^{1/L}
=e^{-\xi c}.
$$
This is $\rho^c$ for the skip-free integer walk in Theorem 5. The proof also gives strict finite-lead improvement over any specified $r$ under the drift and positive-step assumptions alone. No statement about the exponential base at a smooth minimizer or at either endpoint of the kink is intended.

## Drift estimates and directional prices

The moment generating function exists at every nonnegative argument since $X\le r$. Its derivative from the right at zero is $-c<0$ and there is positive probability of a positive step. Strict convexity gives the claimed root. Let $B$ have the stationary law of the reflected walk $B_{t+1}=(B_t+X_t)^+$. It is the supremum of the unreflected walk, or equivalently the maximum suffix sum of the past on a two-sided i.i.d. stream. For $b>0$,
$$
e^{-\xi(b+r)}\le\Pr(B\ge b)\le e^{-\xi b}.
$$
Stop the martingale $e^{\xi S_k}$ on first reaching $b$. The stopped process is bounded by $e^{\xi(b+r)}$ and tends to zero on paths that never hit, by the strong law. At a hit the overshoot is at most $r$. Also $\pi_0=\Pr(B=0)>0$. Indeed, choose $a>0$ with $\Pr(X\le-a)>0$, take such a first step and bound the independent future maximum below $a$, an event of probability at least $1-e^{-\xi a}$.

For any constant order $z\ge0$, the inventory from an empty start after its first $k$ active deliveries has the law of the maximum through $k$ steps with increments $z-D$. This follows by reversing the increments. Monotone convergence, averaging and the nonnegative terminal inventory term in stock balance give a cost lower bound $hH(z)+p(\mu-z)$, allowing $+\infty$. Equality holds for $z=r$ since the expected endpoint stock stays bounded. Convexity of $H$ and the two strict slope inequalities give uniqueness.

Let $P$ be the transition operator of $B_t$. Define
$$
a_\theta(z)=\mathbf{1}_{\{z>0\}}+\theta\mathbf{1}_{\{z=0\}},
\qquad
w_{\theta,0}=0,\qquad
w_{\theta,j+1}(b)=\mathbb E\big[a_\theta(b+X)(1+w_{\theta,j}((b+X)^+))\big]
$$
for $0\le\theta\le1$, with increasing limit $w_\theta$ and $\bar w_\theta=\mathbb E w_\theta(B)$. Expanding the recursion sums expected products of the first $k$ factors along the reflected walk. These functions increase weakly in $\theta$ and $j$. The upper endpoint $w_1(b)$ counts, in expectation, the steps of the unreflected walk from $b$ before it first becomes strictly negative. For a small $\lambda>0$ with $\psi=\mathbb E e^{\lambda X}<1$, the $k$th survival probability is at most $\min(1,e^{\lambda b}\psi^k)$. Splitting the sum at a sufficiently large multiple of $1+b$ gives $w_1(b)=O(1+b)$ without any bound on negative jumps. Dominated convergence gives continuity of $\bar w_\theta$.

At stationarity the expected product for $\theta=0$ is the chance that all $k$ latest ending stocks are positive. This is equivalent to the shortest suffix attaining the current maximum having length at least $k$. A zero ending would authorize a shorter suffix and a shorter maximizing suffix cannot omit any strictly positive carry-in. For $\theta=1$ the criterion is that none of the last $k$ pre-reflection values is strictly negative, equivalent to the longest maximizing suffix having length at least $k$. A strict reset precludes a suffix including that update. Otherwise a maximizing suffix at the start of those $k$ updates extends across them all. Reversal consequently identifies $\bar w_0,\bar w_1$ as the expected shortest and longest maximizing times of $S_j$.

These are the directional derivatives of $H$. Indeed, choose $\delta>0$ with $\delta<c$. All maximizing times for $|z-r|\le\delta$ are bounded by the last $j$ for which $S_j+j\delta\ge0$. This last time has an exponential tail by a small positive exponential moment and summation. Thus the finite-maximum rule for differentiating a maximum of affine functions applies pathwise, followed by dominated convergence.

## A return excursion supplied by the kink

The strict inequality between the slopes implies a positive probability of two distinct maximizing times. By countability, $\Pr(S_\ell=0)>0$ for some $\ell\ge1$. Accordingly there is a finite word of atoms $x_1,\ldots,x_\ell$ with positive product probability and zero sum. To see this, condition on all increments except one. On the exact sum event that increment is almost surely an atom. Repeat for all positions and use countability of the atoms. If zero itself is an atom use the one-letter word $(0)$. Otherwise reorder the word with all positive entries first and then all negative entries. Every proper nonempty partial sum is now strictly positive.

Select $\theta<1$ so that, with $\tau=(1-\theta)\prod_{i=1}^\ell \Pr(X=x_i)$,
$$
0<\alpha=\frac{p/h-\bar w_\theta}{\ell}<\tau\pi_0 .
$$
Approach the first crossing of $p/h$ from below, using continuity and the strict interior hypothesis. This crossing is strictly before one. Below we suppress $\theta$ from $w_j,w,\bar w$.

## A uniform order bound for the lower comparison

For the proof of a lower bound on all adaptive costs, give the controller access to past demands and its own randomization if needed. Any policy of finite limsup cost has finite expected orders in each slot by $q_t\le J_{t+1}+D_t$. Fix an integer $k>p/h$ and choose a finite $M$ so large that
$$
P_*=\Pr(D_0+\cdots+D_{k-1}\le M)
\ge\max\left\{\frac{p}{kh},\frac{p}{p+h}\right\}.
$$
Replace each arrival $q_t$ of an original policy by $\min(q_t,M)$, running the original as a shadow on the same demands. The shadow simulation is causal in the enlarged information.

Let $e_t=(q_t-M)^+$ and let $Y_t$ be original minus clipped carry-in inventory. Monotonicity gives $Y_t\ge0$. Call $i$ good if $\sum_{s=i}^{i+k-1} D_s\le M$. When $e_i>0$ and $i$ is good, the clipped arrival alone covers the next $k$ demands. Throughout those updates reflection preserves the current difference and adds any additional excess arrival. Hence
$$
Y_{t+1}\ge\sum_{i=\max(0,t-k+1)}^t e_i\mathbf{1}_{\{i\text{ good}\}},
$$
by starting at the earliest positive good excess in this window, when it exists. Each $e_i$ is independent of its good event. Stock balance gives original minus clipped cumulative cost through horizon $n$ as
$$
h\sum_{t=0}^{n-1}Y_{t+1}-p\sum_{t=0}^{n-1}e_t+pY_n .
$$
Its expectation is nonnegative. Every excess at least $k$ slots before the horizon earns at least $khP_*$ in expected holding credit per unit. Each more recent excess earns at least $(h+p)P_*$ including the terminal difference. Thus a lower cost bound uniform over orders bounded by $M$ applies to every policy, including policies using less information. The good event is used only for analysis.

## The block comparison

Use a stationary $B_t$ on the same demands. Add its independent past to the history, and denote the history before demand $D_t$ by $\mathcal F_t$. Set $A_t=J_t-B_t$, $\Delta_t=q_t-r$. For a horizon of $n$ slots set $j=n-t$. The tangent identity for the positive part is
$$
A_{t+1}=a_\theta(B_t+X_t)(A_t+\Delta_t)+R_t,\qquad R_t\ge0.
$$
Multiply by $1+w_{j-1}(B_{t+1})$, condition on $\mathcal F_t$ and sum. The tangent terms telescope, leaving
$$
\sum_{t=0}^{n-1}\mathbb E A_{t+1}\ge
\sum_{t=0}^{n-1}\mathbb E[w_{n-t}(B_t)\Delta_t]
-\mathbb E[w(B)B]+\sum_{t=0}^{n-1}\mathbb E R_t .
$$
The initial term uses $J_0=0$ and the terminal weight is zero.

At the final slot of a block $s,\ldots,s+\ell-1$ consider
$$
B_s=0,\qquad (X_s,\ldots,X_{s+\ell-1})=(x_1,\ldots,x_\ell).
$$
On this event each reference pre-reflection value is strictly positive before the last update and zero at the last update. Since $A_s=J_s\ge0$, the last pre-reflection change is at least $Z_s=\sum_{i=0}^{\ell-1}\Delta_{s+i}$. Thus $R_{s+\ell-1}\ge(1-\theta)Z_s^+$. Each final slot is used at most once, even though the blocks overlap.

When $L\ge\ell$ and $s\ge L$, all orders in the block are known at $\mathcal F_{s+\ell-1-L}$. The conditional expected credit is therefore at least
$$
\tau(P^{L-\ell+1}\mathbf{1}_{\{0\}})(B_{s+\ell-1-L})\,Z_s^+ .
$$
In particular one can retain the signed credit $f(B_{s+\ell-1-L})Z_s$ for any measurable $0\le f\le\tau P^{L-\ell+1}\mathbf{1}_{\{0\}}$. Sum over blocks. Each interior $\Delta_t$ belongs to $\ell$ blocks with conditioning dates $t-L,\ldots,t-L+\ell-1$, and $\Delta_t$ was known at the first of those dates. Its coefficient from the block credits after conditioning at that date is $(I+P+\cdots+P^{\ell-1})f$ evaluated at $B_{t-L}$.

Replace $w_{n-t}$ by $w$ in the main sum. The error is $o(n)$ since $\Delta_t$ is bounded and the Cesàro means of $\mathbb E[w(B)-w_j(B)]$ tend to zero. For fixed $L$ the omitted first $L+\ell$ and last $\ell$ slots cost $O(1)$ in expectation. Inventory balance subtracts $p\Delta_t$ per slot and adds the nonnegative terminal stock term. Writing $C_n^\pi$ for policy $\pi$'s expected cost per period over the first $n$ slots gives
$$
\frac{C_n^\pi-C_{\mathrm{COP}}(r,L)}h
\ge\frac1n\sum_{t=L}^{n-1}
\mathbb E\left[\left(P^Lw+\sum_{i=0}^{\ell-1}P^if-p/h\right)(B_{t-L})\Delta_t\right]-o_n(1).
$$

## Exact cancellation below the drift boundary

Fix $0<\varepsilon<c$. Define
$$
F_L=\alpha-\sum_{j\ge0}(P^{L+j\ell}-P^{L+j\ell+1})w .
$$
Choose $\lambda>0$ small enough that $\lambda<\xi$ and $e^{\lambda(c-\varepsilon/2)}\psi<1$, with $\psi=\mathbb E e^{\lambda X}$. For any measurable $g$ of at most linear growth,
$$
|P^N g(b)-\mathbb E g(B)|\le C(1+b+N)e^{\lambda b}\psi^N .
$$
Couple to the chain from zero. The suffix formula makes a discrepancy possible only when $b+S_N>0$, and the states are at most $b+Nr$. For a stationary initial state use the same estimate averaged over $B$, which has $\mathbb E[(1+B)e^{\lambda B}]<\infty$. This proves the estimate and absolute convergence of the series, uniformly on compact sets. Each finite-step kernel from $b$ has bounded support in $[0,b+Nr]$.

Telescoping the shifted powers gives
$$
\sum_{i=0}^{\ell-1}P^i F_L
=\ell\alpha-P^Lw+\bar w=p/h-P^Lw .
$$
Clip $F_L$ pointwise into $[0,\tau P^{L-\ell+1}\mathbf{1}_{\{0\}}]$ to obtain $f$. For $b\le(c-\varepsilon/2)L$ the geometric estimate above gives $F_L(b)=\alpha+o(1)$ and $\tau(P^{L-\ell+1}\mathbf{1}_{\{0\}})(b)=\tau\pi_0+o(1)$ uniformly. The strict margins imply no clipping there for large $L$. Starting from $b\le(c-\varepsilon)L$, the next $\ell-1$ transitions stay in that range since each adds at most $r$. Thus cancellation is exact for $f$ on this smaller range. Replacing conditional coefficients directly by their stationary means would give a potentially much slower error.

On the remaining states the bracket is bounded by $C'(1+b)$ uniformly in $L$, since $f$ is bounded and $B_L^b\le B_L^0+b$. The bounded orders, stationary tail and lower cost comparison now give
$$
C_{\mathrm{COP}}(r,L)-\mathrm{OPT}(L)
=O\big(L e^{-\xi(c-\varepsilon)L}\big).
$$

## A matching policy without integrality

Fix $0<\delta\le r$, an integer $K>p/h$ and $\lambda_0\in(p/h,K)$. Use threshold $b=(c+\varepsilon)L$. At a decision date $t\ge L$ with $J_t\ge b$ and no reduction ordered in the previous $L+K$ slots, reduce the order from $r$ to $r-\delta$. Use $r$ otherwise. At such a decision the pipeline through $t+L-1$ consists entirely of $r$. Future orders affecting the next $K-1$ arrivals after this reduction are also $r$.

Compare with the order-$r$ system $\widetilde B_t$ from empty. On the event $b+S_{L+i}\ge\delta$ for all $1\le i\le K$ using fresh future steps, its inventory exceeds the actual inventory by at least $\delta$ at the $K$ endings starting with the reduced arrival. Indeed the reference continuation from actual stock with full orders is at least $b+S_{L+i}$ there, and no later reflection can undo a $\delta$ reduction while this lower bound persists. By the strong law the event has probability tending to one. The windows are disjoint.

Let $D_*,R_*$ be joint subsequential limits of the expected average inventory difference and the average reduction frequency. Both inventories are dominated in distribution by $B$, so such limits exist and the terminal inventory terms vanish. Counting the disjoint windows and high shadow slots gives, for all large $L$,
$$
D_*\ge\delta\lambda_0 R_*,
\qquad
\Pr(B>b+\delta)\le D_*/\delta+(L+K+1)R_*.
$$
For the second inequality, when the shadow is above $b+\delta$ and the actual stock is below $b$ the difference exceeds $\delta$. Otherwise there must be a decision or a recent reduction. The strict tail event passes to the limit from the empty-start maximum by monotone convergence. It is bounded below by $e^{-\xi(b+2\delta+r)}$ using the displayed weak-tail bound.

Expected average improvement along the subsequence is $hD_*-p\delta R_*$. It is at least
$$
\frac{\delta(h\lambda_0-p)}{\lambda_0+L+K+1}\,
e^{-\xi(b+2\delta+r)} .
$$
All subsequential limits satisfy this bound. For any fixed positive $L$ one can instead choose $b$ sufficiently large to make the finite set of $K$ inequalities have probability above $\lambda_0/K$, since demands are finite almost surely. This proves strict improvement at every positive lead. Letting $\varepsilon$ decrease to zero proves the asserted root.

Finally the base $e^{-\xi c}$ is strictly smaller than $\inf_{\lambda\ge0}\mathbb E e^{\lambda X}$. The strictly convex log moment generating function vanishes at zero and $\xi$, reaches its minimum at an interior point and there lies strictly above its tangent of slope $-c$ at zero. This compares the result with the asymptotic question in Xin and Goldberg [3, Section 4] of the [main paper](paper.md). A distinction about regularity remains. The result requires a strict interior kink and does not decide the case of a smooth minimum.

## Exact controls and a nonlattice example

The following example exercises the generality of the theorem. Let $r=2$, $h=4$, $p=1$ and $D=r-X$ with
$$
\Pr(X=1)=1/8,\qquad\Pr(X=-1)=3/8,\quad
\Pr(X=-\sqrt2)=1/4,\qquad
\Pr(X=-j)=2^{-j-1}\quad(j=2,3,\ldots).
$$
Then $c=1+\sqrt2/4$. This unbounded nonlattice demand has no zero increment, yet the word $(1,-1)$ returns exactly. The finite running-maximum identity in the paper gives
$$
H'_-(r)=\sum_{k\ge1}\Pr(S_k>0),\qquad
H'_+(r)=\sum_{k\ge1}\Pr(S_k\ge0).
$$
Indeed differentiate the finite identity on each side and use the same domination by the last nonnegative time. All terms after $k=40$ total less than $2692/10^{12}$ because $\mathbb E2^X<29/48$. A finite convolution keeping the sum as $a-b\sqrt2$ with integer coefficients gives
$$
0.193186490\le H'_-(r)<0.193186494,\qquad
0.311764332\le H'_+(r)<0.311764335.
$$
Thus the ratio $1/4$ is strictly interior. Here $t=e^\xi$ lies in $(7,8)$ and solves
$$
\frac{t}{8}+\frac{3}{8t}+\frac{t^{-\sqrt2}}{4}
+\frac{1}{8t^2(1-1/(2t))}=1.
$$
At seven even replacing the irrational power by $1/7$ gives less than one. At eight the positive step already contributes one. The exponential base is $t^{-(1+\sqrt2/4)}$.

The [general-demand check](scripts/general.py) obtains the slope enclosures with integer masses. It separately checks the clipping argument on geometric demand $\Pr(D=i)=3^i/4^{i+1}$, $h=2,p=3,k=2$, by an exact finite dynamic program minimizing the expected original-minus-clipped cost over adaptive decisions from a finite set of order sizes. The cap-nine calculation uses seven sizes, namely 0, 1, 8, 9, 10, 12 and 22. The cap-one comparison uses five distinct sizes, namely 0, 1, 2, 4 and 6. For cap nine, $\Pr(D_0+D_1\le9)=1683809/2097152>3/4$, and the minimum is zero through horizon five over 5,943 cached states. For cap one the one-period minimum is negative, $-13/16$. These models allow immediate decisions before demand. The infinite geometric tail is summed exactly because demands beyond both opening stocks give the same inventory differences and continuation. The [record](evidence/general.json) includes the slope brackets, the geometric checks and the failure control.

## A finite check of exact cancellation

The [return-block calculation](scripts/blocks.py) uses $r=2$, $D=1,3$ with probabilities $1/4,3/4$, $p/h=3/2$ and $\theta=1/2$. This law has no zero increment. The return word $(1,-1)$ gives $\ell=2$ and $\tau=3/32$. Here $c=1/2$, $\Pr(B\ge b)=3^{-b}$ for nonnegative integer $b$, $\bar w_0=1$ and $\bar w_1=2$. The fixed weight has $w(0)=5/7$, $w(b)=2b-1/7$ at integers $b\ge1$ and $\bar w=10/7$, so $\alpha=1/28$. These follow from the recursion for $w$ and the geometric law. For example the inhomogeneous recurrence at $b\ge2$ has the linear particular solution $2b$, and the homogeneous roots are one and three. Linear growth excludes the root three. The equations at zero and one then determine the constants.

Set
$$
G(b)=b-\frac{15}{28}+\frac{(-1)^b}{14}.
$$
Substitution gives $(I+P)G=w-\bar w$ and $\mathbb E G(B)=0$. Thus $F_L=\alpha-P^LG$, by telescoping the defining series with $\ell=2$. The script checks the unclipped projection identity and the effect of clipping on 1,050,621 state and lead pairs up to lead 1,024 by integer arithmetic. For every tested lead from 61 through 1,024 the clipped expression cancels through $b=\lfloor L/4\rfloor$. Using $\alpha$ itself in place of the conditional correction gives a nonzero coefficient at zero at each tested lead from two through 1,024. The [record](evidence/blocks.json) also contains 392,000 pathwise tie comparisons and 1,244,160 clipping checks on bounded demand. The latter use a cap covering two maximum demands, so that the good event has probability one.

The finite controls test the identities and selected examples. The asymptotic claims use the proofs above. Run [replay.py](replay.py) from this directory to reproduce the records. The [source ledger](SOURCES.md) gives references for the policy setting and the underlying queue comparison.
