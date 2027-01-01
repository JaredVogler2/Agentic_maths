# A finite-window error bound for projected inventory

The order-based statistic for a fixed projected inventory level (PIL) admits a deterministic bound on its initialization error. The bound holds at every positive integer lead $L$, including without a warm-up, under nonnegative independent identically distributed demand with finite mean $\mu>0$. No assumption on mixing time is needed. The same argument controls selection of a target from a continuum on one simulated path. A related inequality gives a deterministic approximation of the best target for a finite demand law and lets us bound the effect of replacing an order by a lottery on adjacent grid points.

We use the timing of the [main paper](paper.md). Target convexity and monotonicity of cumulative orders already appear in [Van Jaarsveld and Arts, Lemma 9 and Theorem 5](https://arxiv.org/abs/2101.07519v4). See also their Section 6.3 on low variance estimation, and [Yuan, Guan and Jiang, Lemma 1 and EC.1.2](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7442398) on the order statistic and its finite-window interpretation. We give a joint state and target argument to quantify the errors and to justify the [numerical certificates](PRICE_TURNS.md).

## The pathwise inequality

At a placement time use the state $s=(x,v_1,\ldots,v_{L-1})$ consisting of stock $x=W_t$ available before demand and the $L-1$ subsequent scheduled arrivals. Let $F(s)$ be the expected carry $J_{t+L}$ after $L$ independent demands. One computes this by starting at $x$, subtracting each demand and taking the positive part, adding the next scheduled arrival before the next demand. For a realized first demand $d$ put
$$
 T_d(s,U)=\big((x-d)^++v_1,v_2,\ldots,v_{L-1},U-F(s)\big).
$$
For $L=1$ use $T_d(x,U)=(x-d)^++U-F(x)$. These formulas also define an auxiliary recursion for signed real inputs. There is no clipping of the last order in this extension.

For a fixed string of demands let $A_n(s,U)$ sum the forecasts $F$ at the next $n$ placements, including the present one. Thus $A_0=0$ and
$$
 A_{n+1}(s,U)=F(s)+A_n(T_d(s,U),U)
$$
with the first demand removed in the continuation. For a vector $y$ indexed from zero let
$$
 \sigma(y)=\max\left(\{0\}\cup
 \left\{\sum_{j=k}^{L-1}y_j:0\le k<L\right\}\right).
$$

**Lemma.** The map $A_n$ is jointly convex in state and target. For signed states and targets it satisfies
$$
 \begin{aligned}
 A_n(s',U)-A_n(s,U)&\le \sigma(s'-s),\\
 0\le A_n(s,U+\delta)-A_n(s,U)&\le n\delta
 \qquad(\delta\ge0).
 \end{aligned} \tag{P1}
$$
In particular a unit change in any one coordinate of the initial state can change the entire sum by at most one, regardless of the length of the string.

*Proof.* Unrolling the positive parts gives the terminal carry as the maximum of zero and affine suffix sums of the initial vector, less the corresponding demands in each suffix. Thus $F$ is convex and obeys the first inequality. Put $b=F(s')-F(s)$ and $B=\sigma(s'-s)$. Every nonempty suffix sum of the next-state difference is $-b$ plus at most $B$. Indeed, the difference of the two initial positive parts lies between zero and $x'-x$. The full suffix before subtracting $b$ therefore lies between two original suffix sums, allowing the empty suffix. As $b\le B$, the new $\sigma$ is at most $B-b$. Induction proves the state inequality.

For a convex combination of two pairs $(s,U)$ let $b$ now denote the weighted average of their forecasts minus the forecast at the averaged state. Thus $b\ge0$. The next state from the average is at most the average next state coordinate by coordinate, except for a possible excess of $b$ in the last coordinate. This includes $L=1$ by convexity of the positive part. Apply the state inequality to the continuation, then its inductive convexity. The excess of at most $b$ cancels the immediate saving $b$. Finally, increasing only the target increases only the last coordinate of the next state, by exactly $\delta$. The state inequality in both directions and induction on the target give the second line of (P1). $\square$

## Time averages and placement windows

Call a genuine state feasible if $s\ge0$ and $F(s)\le U$ for the fixed target $U\ge0$. Feasibility is invariant from empty. In fact, if $z$ replaces the new order $U-F(s)$ in $T_d$, the resulting state $s^+$ satisfies
$$
 F(s^+)\le F(s)+z^+. \tag{P2}
$$
This even holds for signed states and orders. Use common demands $e_1,\ldots,e_L$ and write $b_1,\ldots,b_L=v_1,\ldots,v_{L-1},z$ in order. Initialize $y_0=x$, $\widehat y_0=(x-d)^+$ and put
$$
 y_i=(y_{i-1}-e_i)^++b_i,\qquad
 \widehat y_i=(\widehat y_{i-1}+b_i-e_i)^+ .
$$
Then $\widehat y_i\le y_i^+$ inductively since for any $a,b$ and $e\ge0$,
$$
 (a^++b-e)^+\le ((a-e)^++b)^+ .
$$
Consequently $\widehat y_L\le(y_{L-1}-e_L)^++z^+$. Taking expectations proves (P2). On genuine states take $z=U-F(s)\ge0$. Also
$$
 F(s)\ge \sum_j s_j-L\mu,\qquad
 \sum_j s_j\le B_U:=U+L\mu\quad\text{on feasible states}. \tag{P3}
$$

Write $G_n(s,U)=\mathbb E A_n(s,U)$ and $g_n=G_n(0,U)$. By (P1) and (P3), every feasible start obeys $0\le G_n(s,U)-g_n\le B_U$. Splitting a trajectory after $m$ placements yields
$$
 g_m+g_n\le g_{m+n}\le g_m+g_n+B_U.
$$
As $0\le g_n\le nU$, superadditivity gives a limit $H_L(U)=\lim_n g_n/n$. Applying the upper bound to multiples of $n$ gives
$$
 0\le H_L(U)-g_n/n\le B_U/n,\qquad
 \left|G_n(s,U)/n-H_L(U)\right|\le B_U/n. \tag{P4}
$$
The function $H_L$ is convex, nondecreasing and 1-Lipschitz by (P1). From empty, $\mathbb E F(s_t)=\mathbb E J_{t+L}$ and $\mathbb E W_t=U$ for $t\ge L$. The average expected cost therefore converges to
$$
 C_L(U)=p(\mu-U)+(h+p)H_L(U).
$$
In particular $C_L$ has Lipschitz constant $\max(h,p)$ and is at least $h(U-\mu)$ by the carry identity. The cost at zero is $p\mu$, so a minimum is attained in $[0,(1+p/h)\mu]$.

**Window bound.** Given the state at the first placement in any window of length $n$, let $\bar q$ be the mean of orders placed in it. The conditional expectation of
$$
 Z=hU+p\mu-(h+p)\bar q=p(\mu-U)+(h+p)A_n/n
$$
differs from the long-run cost by at most $(h+p)B_U/n$. This follows directly from (P4). For the original empty start and first scored placement at deterministic time $t\ge1$, the unconditional expectation equals the mean expected cost over periods $t+L-1,\ldots,t+L+n-2$. This last equality uses $\mathbb E W_j=U$ on the aligned cost window.

For the three-point law of [Yuan, Guan and Jiang, Section 6](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7442398), at $U=1$, $L=2$, $h=1$, $p=5$, a window of 50,000 placements has a bound of $0.00036$ in cost units, less than $0.012$ percentage points of the matched constant cost. Sampling error and errors from an approximate forecast or an approximate match are separate.

A distribution-free sampling bound also follows. Replacing one demand changes the next state's first coordinate by at most $B_U$ and leaves its other coordinates unchanged. Thus (P1) bounds the change to $A_n$ by $B_U$. Conditional on the start there are $n-1$ relevant independent demands. The bounded differences inequality gives, for $n\ge2$ and $\epsilon>0$,
$$
 \Pr\!\left(|Z-C_L(U)|>(h+p)(B_U/n+\epsilon)\mid s\right)
 \le 2\exp\left(-\frac{2n^2\epsilon^2}{(n-1)B_U^2}\right).
$$
For the mean of $R$ independent replications, conditioning jointly on their initial states, the exponent acquires a factor $R$.

**Tuning a continuum of targets on one path.** Set $R=(1+p/h)\mu$ and $B_R=R+L\mu$. Use the same $n-1$ demands from empty to compute $Z_n(U)$ for every $U\in[0,R]$, without warm-up. Let $\widehat U$ be any minimizer of this convex sample objective. For $n\ge2$ and $\epsilon>0$,
$$
 \Pr\!\left\{C_L(\widehat U)-\min_V C_L(V)>
   (h+p)(B_R/n+\epsilon)\right\}
 \le 2\exp\left(-\frac{2n^2\epsilon^2}{(n-1)B_R^2}\right). \tag{P5}
$$
The bound has no factor for the number of candidate targets.

To prove this, fix a true optimizer $U_*$ in the interval. At any fixed pair $u,U_*$ one demand increase can only decrease either cumulative forecast by (P1), and the decrease for each is in $[0,B_R]$. Consequently the difference of their cumulative forecasts changes in absolute value by at most $B_R$. By the *one-sided* empty-start bias in (P4),
$$
 \mathbb E[Z_n(u)-Z_n(U_*)]\ge
 C_L(u)-C_L(U_*)-(h+p)B_R/n.
$$
Consider the deterministic sublevel interval where true excess cost is at most $(h+p)(B_R/n+\epsilon)$. If a sample minimizer is outside, the boundary point $u$ between it and $U_*$ has excess cost equal to the threshold by continuity. By sample convexity $Z_n(u)\le Z_n(U_*)$. The bounded differences inequality for this single difference gives the one-sided exponential bound. There are at most two such boundary points, yielding (P5). The result also bounds the event that *any* sample minimizer violates the threshold. With $\mu$ fixed, large penalties or leads can make the bound conservative.

**Realized costs.** For any fixed target, (P4) and the sampling bound imply almost sure convergence of $Z_n$ by summability. Realized average cost converges almost surely to the same value even with only a first moment of demand. To see this, put $E_t=J_{t+L}-F(s_t)$. These variables are bounded martingale differences along each residue class of $t$ modulo $L$, because $E_t$ is known by $t+L$ and has conditional mean zero given the history at $t$. Hence their average tends to zero almost surely. Now $W_{t+L}=U+E_t$. Averaging the cost over periods $L,\ldots,L+n-1$ gives exactly
$$
 Z_n + h\,\frac1n\sum_{t=0}^{n-1}E_t
 +p\left(\frac1n\sum_{t=0}^{n-1}D_{t+L}-\mu\right)
 +(h+p)\frac{J_{L+n}-J_L}{n}.
$$
Use the strong law for demands and bounded stock to conclude.

## Two deterministic approximations

**Rounding down.** Use a grid of width $\eta>0$. From a feasible grid state keep the exact forecast as the immediate reward. Round down the first and last coordinates of the next state to grid points, using only one rounding for $L=1$. Other coordinates already lie on the grid. The new state is still feasible by monotonicity of $F$. For the resulting expected sum $G_n^\downarrow$ one has
$$
 0\le G_n(s,U)-G_n^\downarrow(s,U)\le 2n\eta. \tag{P6}
$$
At each step the exact continuation loses between zero and $2\eta$ when its initial state is rounded down, by (P1). Induction gives (P6). There are at most $(1+\lfloor B_U/\eta\rfloor)^L$ feasible grid states. At any such state $F$ for a demand law of support size $m$ can be computed by enumerating $m^L$ strings.

For rational finite input and fixed $L$ and $p/h$, this gives a deterministic additive approximation scheme. For $0<\epsilon\le1$ set
$$
 \eta=\epsilon\mu/16,\qquad n=\left\lceil 8(1+p/h+L)/\epsilon\right\rceil .
$$
Minimize $p(\mu-U)+(h+p)G_n^\downarrow(0,U)/n$ over multiples of $\eta$ from zero to $(1+p/h)\mu$. By (P4) and (P6) the surrogate underestimates the true cost by at most $(h+p)(2\eta+B_U/n)$. Rounding a true optimizer down changes its cost by at most $\max(h,p)\eta$. Hence the selected policy is within $\epsilon(h+p)\mu$ of the true minimum. The state and target counts and number of arithmetic operations are polynomial in input length and $1/\epsilon$ for the stated fixed parameters. Bit lengths are polynomial too. Take common denominators for grid and demand values and for probabilities. Forecasts involve only $L$ successive demands, and the horizon recursion adds at most $n$ powers of the common probability denominator. All quantities are rational and bounded in magnitude by the input scales times a polynomial in the horizon. The guarantee is additive on the stated scale. It gives no uniform relative error when the optimal cost is close to zero.

**Rounding an order with its mean preserved.** Suppose instead that demands and target lie on a grid of width $\eta$. Use the auxiliary signed recursion. At each step replace $z=U-F(s)$ by the adjacent grid points with probabilities $1-f,f$, where $f$ is the fractional part of $z/\eta$. Conditional on the state this draw is independent of demand. Only the last coordinate of the next state changes. The expectation of the exact continuation rises by at most $\eta f(1-f)$, since the downward change can only reduce it and the upward change is at most $\eta(1-f)$. It cannot decrease by convexity. Thus, writing $G_n^\uparrow$ for the expected sum under this rounding, induction gives
$$
 0\le G_n^\uparrow(s,U)-G_n(s,U)\le n\eta/4. \tag{P7}
$$
For $L=1$ the rounded order is added to the residual stock. This has the same effect on the sole coordinate.

From zero the auxiliary graph is finite. Indeed (P2) gives $F(s^+)\le\max(F(s),U+\eta)$, so every rounded order is at least $-\eta$. Every coordinate is then at least $-\eta$, and the first inequality of (P3) bounds each above by $U+L\mu+L\eta$. A negative order here is an auxiliary value in an expectation bound. The genuine inventory policy used for the cost comparison always orders a nonnegative amount.

If a bounded function $b$ on the rounded graph satisfies
$$
 F(s)+\mathbb E[b(s^+)\mid s]-b(s)\le\gamma
$$
at every reachable node, telescoping and (P7) give $H_L(U)\le\gamma$. This form often improves on applying (P4) at a modest horizon. The [price comparison](PRICE_TURNS.md) supplies separate global lower bounds on unrounded targets.

[Exact finite checks](scripts/position_check.py) test the inequalities on signed and feasible states as well as the two rounding schemes. The [record](evidence/position_check.json) describes their finite scope. The proofs above apply to arbitrary horizons.
