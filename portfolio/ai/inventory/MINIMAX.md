# A worst demand law and a strict limit of scalar forecasts

Suppose a forecast comes with a known mean, a range and a bound on distributional error. Demand may depend on the past as long as its conditional law stays within these bounds. The resulting inventory problem has an exact saddle point. A single independent demand law suffices for the adversary, and a controller optimized for that law can guard against the entire class.

In one example a policy with two inventory constraints has worst-case cost $9/10$. Every fixed projected inventory level (PIL) policy has worst-case cost at least $9/10+1/170$, even if its own forecast is chosen freely. The separation survives caps and exogenous changes in the target. The proof uses a three-state auxiliary chain to measure how decisions differ at two inventory states.

## An extremal law

Keep the model of [Theorem A](ROBUST.md). Fix $B>0$, $\mu\in[0,B]$, a reference law $Q$ on $[0,B]$ and a radius $\epsilon\ge|\mu-\mu_Q|$. Let $\mathcal P$ consist of laws $P$ on this interval of mean $\mu$ with $W_1(P,Q)\le\epsilon$. Nature may use any process whose conditional law given past demands belongs to $\mathcal P$ at each date. Denote the collection of these processes by $\mathcal D$. In particular the conditional means are fixed, even though the shape of the law may vary predictably. This differs from imposing the restriction on one-date histograms alone.

For a law $P$ let $A_P(u)=\int_0^u F_P^{-1}(t)\,dt$ be its integrated quantile on $0\le u\le1$, with $F_P$ denoting its distribution function in this paragraph. Set $d=(\epsilon+\mu_Q-\mu)/2$. Define $R$ by the integrated quantile
$$
 A_R(u)=\max\{0,\ A_Q(u)-d,\ \mu-B(1-u)\}. \tag{M1}
$$

**Lemma.** This law belongs to $\mathcal P$ and dominates each member in convex order.

*Proof.* The right side of (M1) is convex, nondecreasing, $B$-Lipschitz and has endpoints $0,\mu$. Its right derivative on $[0,1)$ is a quantile up to null sets, defining a law with the required support and mean. The difference $A_R-A_Q$ starts at zero and is the maximum of a nonincreasing function, the constant $-d$ and a nondecreasing function. It decreases and then increases, allowing flat pieces. Its total downward variation is therefore at most $d$. Its total variation, which equals $W_1(R,Q)$ by the quantile formula, is at most $2d+\mu-\mu_Q=\epsilon$.

Every $P\in\mathcal P$ satisfies $A_P\ge A_Q-d$ since the total downward variation of $A_P-A_Q$ is at most $d$. The support and mean give the other two lower bounds in (M1). Thus $A_P\ge A_R$. In particular
$$
 \mathbb E_P(y-X)^+=\max_{0\le u\le1}\{uy-A_P(u)\}\le\mathbb E_R(y-Y)^+.
$$
The identity follows by integrating the quantile up to where it reaches $y$. Together with equal means these hinge inequalities give the stated convex order by linear interpolation of convex functions. $\square$

For instance with $B=1$, $\mu=1/2$, point forecast $Q=\delta_{1/2}$ and $\epsilon=1/8$, the extremal law has probabilities $1/8,3/4,1/8$ at $0,1/2,1$. At radius $1/2$ the class allows every law of the specified mean and support. The extremal law gives equal probabilities to zero and one.

**Theorem D.** Write $C_{\mathcal X}(\pi)$ for cost under process $\mathcal X$. For the unrestricted policy class,
$$
 \inf_\pi\ \sup_{\mathcal X\in\mathcal D} C_{\mathcal X}(\pi)=O(R).
$$
The stationary policy selected for $R$ by Theorem A and independent draws from $R$ attain the upper and lower sides. For PIL with forecast fixed to $R$ and any target $u$, its worst cost is exactly $C_R(u)$. Consequently optimizing that target gives $V(R)$.

Indeed, independent $R$ supplies the lower bound. At every date the upper endpoint of the conditional comparison in Theorem A relative to $R$ is zero by the lemma. This gives the upper bounds. The same argument applies under a smaller ambiguity set whenever it contains independent $R$ and the other conditional laws are smaller in convex order. In particular the value is unchanged when restricting to a single unknown independent demand law in $\mathcal P$.

For a finite approximation, apply [the grid algorithm](LEARNING.md) with a positive grid approximation $\widehat R$ of $R$ in place of its fitted law. The worst average cost is at most
$$
 O(R)+\Lambda\omega(R,\widehat R)+(1-\beta)(p+hL)NB.
$$
The discounted Bellman expression in a demand is convex, as in the proof of (A2). Thus each conditional expectation in the upper bound (L5) is bounded by the one under $R$. Rounding $R$ to a nearest grid point and mixing in weight $\lambda>0$ of the uniform grid law gives $\omega(R,\widehat R)\le B/(2K)+\lambda B$. The fixed mean assumption in (M1) matters. No saddle point is asserted here for a Wasserstein ball with unrestricted mean.

## An explicit two-period case

Take $B=1$, $\mu=1/2$ and allow every conditional law on $[0,1]$ with this mean. Set $L=2$, $h=1$, $p=3$. Write the state as $s=(x,v)$, position as $S=x+v$ and new order as $z$. The successor is $s'=((x-d)^++v,z)$.

**Theorem E.** The minimax cost is $9/10$. An attaining policy from empty is
$$
 q^*(s)=\big(1-v-(x-1)^+\big)^+
       =\min\{(1-v)^+,(2-x-v)^+\}. \tag{M2}
$$
Against independent fair binary demand, every fixed PIL policy has average cost at least $9/10+1/170$, allowing arbitrary nonnegative targets and arbitrary independent identically distributed forecast demands. With the correct binary forecast the lower bound is $9/10+3/340$. The best ordinary base-stock policy under this binary law costs $13/14$.

The form of (M2) belongs to the nested inventory restrictions studied by [Ou, Bi and Li](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7711960). We do not claim priority for that form, for instances where integer PIL is suboptimal or for a Bernoulli example of base-stock suboptimality. The point here is a minimax certificate against real demand and a positive gap for **all** fixed scalar projections, including incorrectly specified ones.

### Certificate of the value

Define
$$
 5b(x,v)=-6x-3v+4(S-1)^++8(x-1)^+ .
$$
Use a fair binary demand $D$ and write $u=v+(x-1)^+$. For arbitrary nonnegative $x,v,z$,
$$
 \begin{aligned}
 \mathbb E[g(x,D)+b(s')]-b(s)-9/10
 &=\tfrac15 |z-q^*(s)|+\tfrac25(1-S-z)^++(u-1)^+ .
 \end{aligned}\tag{M3}
$$
For direct verification the two possible next stocks are $S,u$. Use $(q^*-z)^+=(1-u-z)^+$ and $(z-q^*)^+=(u+z-1)^+-(u-1)^+$. The [exact coefficient check](scripts/minimax.py) also verifies this identity.

The nonnegative residual proves a lower bound of $9/10$ by telescoping. For comparison with arbitrary policies one can first cap post-order position at three by deferral as in [Theorem C](LEARNING.md), so the terminal bias is bounded. Under (M2), $v\le1$ and $S\le2$ are invariant. Indeed on this set $q^*=1-u$, and the next position is at most $S+1-u=1+\min(x,1)$. Every term on the right in (M3) vanishes. The function $g(x,d)+b((x-d)^++v,z)$ is convex in $d$. To see this write it as $3(d-x)+4w+b(w+v,z)$ with $w=(x-d)^+$. The last two terms together are convex and nondecreasing in $w$ because the first-coordinate slopes of $b$ are at least $-6/5$. Under any allowed conditional law its expectation is bounded by the average at the two endpoints. This proves attainment and gives a direct verification of the minimax value independent of Theorem D.

### The gap for scalar forecasts

At time $t$ let $a_t(s)$ denote the nonnegative order as a function of the state. The following argument permits a deterministic schedule of such functions, or a random schedule drawn independently of all demands. Write $A=(1,0)$ and $B'=(0,1)$. Assume a common $c<1$ bounds the differences in every function as follows.
$$
 \begin{aligned}
 a_t(s')-a_t(s)&\le \sigma(s-s'),\qquad
 \sigma(y)=\max(0,y_2,y_1+y_2),\\
 a_t(A)-a_t(B')&\le c.
 \end{aligned}\tag{M4}
$$
We claim a lower bound of $9/10+(1-c)/85$ under fair independent binary demand.

A fixed PIL satisfies (M4) with $c=1/2$. More generally take $a_t(s)=f_t(F_t(s))$ with $f_t$ nonincreasing and 1-Lipschitz, including a positive part or an order cap. Here $F_t(s)$ is expected carry after two forecast demands $Y_1,Y_2$ with the **same marginal law**. They need not be independent inside the forecast. The first inequality follows from the suffix bound on terminal carry. Moreover
$$
 F_t(B')-F_t(A)
 =\mathbb E\min((1-Y_2)^+,Y_1)\le\frac12 .
$$
The expectation is at most both $\mathbb E(1-Y_2)^+$ and $\mathbb E\min(1,Y_1)$, which sum to one. For the correct independent fair binary forecast the difference is exactly $1/4$. This proves the two numerical claims once the gap under (M4) is established. If the forecast has different marginals at its two dates the argument can fail. In fact deterministic forecasts $1,0$ in that order give $F_t(s)=u$, so a target of one implements (M2).

**Proof of the gap.** Introduce an auxiliary marker $r\in\{a,b,c_0\}$, initialized independently with probabilities $2/5,1/5,2/5$. It follows the actual demand but never affects the order. Its transition at demands zero and one, and its reward $w_r$, are

| $r$ | At zero | At one | $w_r(s,z)$ |
|:--|:--|:--|:--|
| $a$ | $c_0$ | $b$ | $1-z+(1-S)^+$ |
| $b$ | $a$ | $a$ | $2[z+(S-1)^+]$ |
| $c_0$ | $c_0$ | $a$ | $0$ |

The displayed probabilities are invariant. The marker may be dependent on the inventory. The first inequality in (M4) still gives $w_a\ge 1-a_t(A)$ and $w_b\ge2a_t(B')$ at the actual order. Indeed $\sigma(A-s)=(1-S)^+$ and $\sigma(s-B')=(S-1)^+$. Conditional only on the exogenous schedule the two reference actions are fixed. Hence
$$
 \mathbb E w_r\ge (2/5)(1-c). \tag{M5}
$$

For the certificate let $\Psi_r$ be a linear combination of $1,x,v,(S-1)^+,(x-1)^+$ with the following coefficients in order.

| Marker | Constant | $x$ | $v$ | $(S-1)^+$ | $(x-1)^+$ |
|:--|--:|--:|--:|--:|--:|
| $a$ | $-9$ | $-195$ | $-125$ | $135$ | $240$ |
| $b$ | $-42$ | $-200$ | $-60$ | $110$ | $310$ |
| $c_0$ | $-20$ | $-200$ | $-90$ | $140$ | $280$ |

Let $H=((1-S-z)^+,(q^*-z)^+,(z-q^*)^+,(u-1)^+)$. For every state and order, with the expectation over the single next demand,
$$
 170\big(\mathbb E g(x,D)-9/10\big)
 +\mathbb E\Psi_{r'}(s')-\Psi_r(s)-5w_r(s,z)=k_r\cdot H, \tag{M6}
$$
where
$$
 k_a=(70,0,55,210),\quad k_b=(135/2,135/2,0,120),\quad
 k_{c_0}=(70,75/2,30,150).
$$
Substitute the two successors and expand as for (M3). The two sides have identical coefficients on $1,x,v,z,(x-1)^+,(S-1)^+,(u-1)^+,(S+z-1)^+,(u+z-1)^+$. Thus the right side is nonnegative.

For bounded paths telescope (M6) and apply (M5). To cover unbounded schedules, suppose liminf expected average cost is finite and choose horizons $T$ approaching it. Then the sum of expected holdings through $T$ is $O(T)$. Each arrival $q_i$ is at most $J_{i+1}+D_i$, where $J_{i+1}$ is carry after demand. Consequently $\sum_{t=0}^{T-2}\mathbb E S_t=O(T)$. One can stop the telescope at a deterministic date $n$ in the last $\lceil\sqrt T\rceil+2$ dates with $n\le T-2$ and $\mathbb E S_n=O(\sqrt T)$. The terminal potential has at most linear growth. Since costs are nonnegative and $n/T\to1$, the same lower bound follows even for liminf expected average cost. Combining (M5) and (M6) gives $(5/170)(2/5)(1-c)=(1-c)/85$ above the optimum. The schedule restriction matters. A new rule chosen from the observed history could depend on the marker through that history.

### Ordinary base stock

A constant post-order position $s_0$ replenishes realized sales. From the first arrival onward let $Y_t$ be sales with the preceding two sales initialized at zero. Then $Y_t=\min(D_t,s_0-Y_{t-1}-Y_{t-2})$. For integer positions $j$ and $j+1$, every sale under $j$ also occurs under $j+1$, and at most one extra sale occurs in any three consecutive dates. By induction the extra prior sales in the previous two dates number at most one. An extra sale now requires that the smaller system already used $j$ units over those dates and the larger used no more than $j$. This proves both assertions. In the extra-sale case current availability is exactly zero and one respectively. Consequently for a position between $j$ and $j+1$ sales interpolate linearly, by the same recursion. Holding and cost interpolate as well.

At positions $0,1,2,3$ the limiting expected sales per date are $0,1/4,3/7,1/2$. For position one the probabilities of previous sales $00,01,10$ are $1/2,1/4,1/4$. For position two the probabilities at $00,01,10,11$ are $2/7,2/7,2/7,1/7$. These distributions are invariant by substitution, and two consecutive zeros reset the previous sales. At sales rate $y$, cost is $s_0-3y+3(1/2-y)$. The four costs are $3/2,1,13/14,3/2$. Positions above three add holding without improving sales. This gives the last claim of Theorem E. $\square$

## Reproduction

The [rational checks](scripts/minimax.py) compare formal coefficients, test invariant states and endpoint inequalities, and compare (M1) with enumerated finite laws. See the [check record](evidence/minimax.json) and [prior work](ROBUST_SOURCES.md). The lower bound on the gap is a certificate. It is not asserted to give the exact best PIL value.

