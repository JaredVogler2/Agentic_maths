# Equal heights and the cost of perfect prefix reuse

This supplement gives the full proof of Theorem 3 in [the manuscript](paper.md). Sections 1 through 4 establish the sharp limit. Section 5 proves a separate bound for every finite batch. It includes an integer certificate that the asymptotic proof does not need.

## 1. Model and sharp lower bound

A finite rooted tree has $n$ requested leaves with equal positive heights. All edge lengths are positive. Throughout, $s_+=\max(0,s)$. Scale each path from the root to a leaf to length one by a common factor. The first visit costs one. Each later visit costs the path length from the previous and current leaves' lowest common ancestor down to the current leaf. Total latency is the sum of cumulative costs at the visits. Let $O$ be the smallest total latency over all orders and $D$ its minimum among orders with least total work $W$.

The work $W$ is the sum of edge lengths. Each downward edge is built once per consecutive run of requests below it. Therefore minimum work requires exactly the orders keeping every descendant set contiguous. For node $v$ let $n_v$ be the number of leaves below it and $W_v$ its subtree work, including the entering edge when present. In a contiguous order the cost of an earlier sibling delays all leaves of a later one. Sorting children by increasing $W_v/n_v$ minimizes each such term. Each leaf also pays the unit length of its own path, so
$$
D=n+\sum_{\{v,w\}\ \mathrm{siblings}}\min(n_v W_w,n_w W_v). \tag{H1}
$$

Let $R_{n,\mathrm{eq}}$ be the supremum of $D/O$ over such trees. Put
$$
\kappa=\frac{8\sqrt3}{225},\qquad c_*=\sqrt{\kappa/2}=\frac{2\sqrt[4]{3}}{15}=0.17547653506033\ldots.
$$

**Theorem 3.** The sharp limit and a finite bound are
$$
\lim_{n\to\infty}\frac{R_{n,\mathrm{eq}}}{\sqrt n}=c_*,
\qquad
R_{n,\mathrm{eq}}\le \frac{3}{16}\sqrt n+2n^{1/4}+\frac52.
$$

The lower example uses five groups. A general tree can split a large group late, reducing the time that its children contribute separate delays to a traversal. This defers some work to the short remaining length of the paths. Section 2 measures both effects in an inequality for ordered groups. Section 3 handles random choices of which splits to retain. Section 4 connects these tools to an arbitrary traversal.

### The construction

For any fixed finite list of decreasing proportions $x_i>0$ summing to one, let $R=\sum i x_i$. Use one root branch of size $n_i=n x_i+O(1)$ per proportion. Give it $k_i=x_i\sqrt{2Rn}+O(1)$ separate heavy leaves, with the rest sharing a long common path. Specifically use an entering edge of length $n^{-3}$, heavy terminals of length $1-n^{-3}$, and a common cheap path of length $1-2n^{-3}$ followed by cheap terminals of length $n^{-3}$. All heights are one. Scaling gives integers. Each branch has work $k_i+O(1)$. The root terms in (H1) alone give
$$
D\ge n\sqrt{2Rn}\sum_{i<j} x_i x_j-O(n).
$$
Serving all cheap groups in descending size and then all heavy leaves gives $O\le 2Rn+O(\sqrt n)$. Let $g$ be the fixed number of groups. The cheap requests in group $i$ finish by time $i+O(n^{-2})$, so their total completion time is at most $nR+O(1)$. The $K=\sqrt{2Rn}+O(1)$ heavy leaves begin the second phase at time at most $g+O(n^{-2})$. Each transition takes at most one. Their total completion time, including the wait during the cheap phase, is at most $K(g+O(n^{-2}))+K(K+1)/2=nR+O(\sqrt n)$. Hence the leading coefficient is at least
$$
\frac{1-\sum_i x_i^2}{2\sqrt{2\sum_i i x_i}} .
$$
Taking $(369,285,200,115,31)/1000$ makes this strictly larger than $0.17547$.

### The static optimum

Take $R>1$ fixed and minimize $\sum_i x_i^2$. Choose $k\ge2$ with $(k+1)/3\le R\le(k+2)/3$. Put $M=k(k^2-1)/12$ and $\gamma=((k+1)/2-R)/M$. The optimum is
$$
x_i=\max\{0,1/k+((k+1)/2-i)\gamma\}.
$$
Indeed $2/[k(k+1)]\le\gamma\le2/[k(k-1)]$, making the positive part supported within the first $k$ coordinates. The vector has sum one and mean rank $R$. In the quadratic expansion against any feasible alternative, the linear term is nonnegative because the affine expression before taking positive parts gives exactly zero linear term, and all changes on negative coordinates of that expression are nonnegative.

Thus $\sum x_i^2=1/k+M\gamma^2$. The derivative of the resulting coefficient in $R$ has the sign of $2(k+1)\gamma-3M\gamma^2-1+1/k$. This expression decreases with $R$ on each interval. Its left endpoint value is $(-k^2+5k+2)/[k(k-1)]$, and its right endpoint agrees with the next interval's left value. The maximum therefore occurs at $k=5$ and $\gamma=(3-\sqrt3)/15$. At that point $R=1+2\sqrt 3/3$ and
$$
\frac{(1-\sum_i x_i^2)^2}{4R}=\frac{8\sqrt3}{225}=\kappa.
$$
This proves the limiting lower bound $c_*$ and the inequality $1-\sum_i x_i^2\le 2\sqrt{\kappa R}$ for every ordered probability vector of finite support. Indeed sorting in decreasing mass minimizes $R$, and $R=1$ gives zero on the left.

## 2. An inequality for ordered terminal masses

Let $x_1,\ldots,x_m\ge0$ sum to one, in an arbitrary order. Attach a height $t_i\in[0,1)$ to each. These heights record where groups separate in a tree. All jobs are still available at the start. At height $t$ merge consecutive entries whose times both exceed $t$. Keep the remaining entries separate. Put $d_i=\min(t_i,t_{i+1})$ for $i<m$, and define

$$
R=\sum_i x_i\left(i-\sum_{j<i}d_j\right),\qquad
q(t)=\sum_{t_i>t}x_i,\qquad
J=1+\int_0^1\frac{q(t)^2}{(1-t)^2}\,dt.
$$

Number the resulting groups from one in their given order, counting each merged run as a single group. The expression for $R$ integrates the mass-weighted rank after this merging, since a boundary between successive entries is absent for length $d_i$. We prove

$$
1-\sum_i x_i^2\le 2\sqrt{\kappa R J}. \tag{A}
$$

It suffices to show $\sum x_i^2+A R+B J\ge1$ whenever $A,B>0$ and $A B=\kappa$, since the minimum of $A R+B J$ is $2\sqrt{\kappa R J}$. This is immediate for $A\ge1$. Otherwise let $h=A/2$ and choose $p$ with $b_i=(p-(i-1)h)_+$ summing to one over $i\ge1$. Define

$$
u_i=\left(p-h\sum_{j<i}(1-d_j)\right)_+\quad (i\le m).
$$

The $u_i$ are nonincreasing. Completing squares gives

$$
\sum x_i^2+A R \ge 2p+A-\sum_{i\le m}u_i^2+\sum_{i\le m}(u_i-x_i)^2.
$$

The change from $b$ to $u$ satisfies

$$
\sum_{i\le m}u_i^2\le \sum_{i\ge1}b_i^2+\sum_{i<m} d_i\left(\frac{u_i+u_{i+1}}2\right)^2. \tag{B}
$$

Indeed let $H(v)=\sum_{j\ge0}(v-jh)_+^2$. Telescope $u_i^2=H(u_i)-H(u_i-h)$, dropping the final subtracted term. For each intervening difference $H(u_{i+1})-H(u_i-h)$ with $u_{i+1}>0$, put $w=(u_i+u_{i+1})/2$. The difference integrates the convex function $2z_+$ over the centered fraction $d_i$ of each interval $[w-(j+1)h,w-jh]$, $j\ge0$. The average on a centered subinterval is at most that on the whole interval. Summation gives the corresponding term of (B), since the integral over the full intervals is $w^2$. If $u_{i+1}=0$ the difference vanishes.

### The cost of delayed boundaries

For any nonincreasing nonnegative $u_i$, we claim

$$
\sum_i(u_i-x_i)^2+B(J-1)\ge
\sum_{i<m}d_i\left(\frac{u_i+u_{i+1}}2\right)^2
-\frac{(1/B-3)_+}{8}u_1^2. \tag{C}
$$

Set $G(t)=1-\sqrt{1-t}$, $g_i=G(t_i)$ and

$$
P(t)=\max_i u_i\min(g_i,G(t)).
$$

This nondecreasing absolutely continuous function has $P(0)=0$. A square completion in $q$ and then in the nonnegative $x_i$ bounds the left side of (C) below by

$$
\sum_i [u_i^2-(u_i-P(t_i))_+^2]\ -\ \frac1B\int_0^1 (1-t)^2 P'(t)^2\,dt.
$$

To see this, use $B q^2/(1-t)^2\ge 2qP'-(1-t)^2(P')^2/B$ at each height. The mixed term is $2\int qP'=2\sum x_i P(t_i)$. For fixed $u_i$ the minimum of $(u_i-x_i)^2+2x_iP(t_i)$ over $x_i\ge0$ is attained at $(u_i-P(t_i))_+$. The integral of $(1-t)^2(P')^2$ is at most $u_1^2/8$ since $P'\le u_1 G'$. It now suffices to use multiplier 3 on this integral.

Write $T(g)=1-(1-g)^2$ and $F(g)=3[1-(1-g)^4]/8$. A rising piece of $P$ contributed by index $i$ must have $G(t)\le g_i$ and $u_i G(t)\ge u_{i-1}g_{i-1}$, taking the first index in a tie and setting the predecessor value to zero at $i=1$. If the predecessor were still rising, it would dominate this index by monotonicity of $u$. Using $3\int_0^{T(g)} (1-t)^2 G'(t)^2\,dt=F(g)$ to bound the integral over rising pieces gives

$$
3\int (1-t)^2 P'(t)^2\,dt\ \le\
\sum_i u_i^2\left[F(g_i)-F\left(\min\left(g_i,\frac{u_{i-1}g_{i-1}}{u_i}\right)\right)\right].
$$

Terms with $u_i=0$ are zero. The nonnegative summands $u_i^2-(u_i-P(t_i))_+^2$ are at least $t_i u_i^2$, with extra credit at $i+1$ from the $i$th term of the maximum defining $P$.

To check this accounting, divide by $u_i^2$ and put $g=g_i$, $z=g_{i+1}$ and $v=u_{i+1}/u_i\in[0,1]$. It is enough on each adjacent pair to verify

$$
\begin{aligned}
T(g)&-T(\min(g,z))(1+v)^2/4\\
&+[(1-z)^2v^2-(v-\min(g,z))_+^2]_+\\
&\ge F(g)-v^2 F(\min(z,g/v)).
\end{aligned} \tag{D}
$$

The bracket bounds from below the extra credit at $i+1$ beyond $t_{i+1}u_{i+1}^2$. Each credit is used once. After summing (D), the last index needs just $T(g)\ge F(g)$. If $u_i=0$, this and all later adjacent pairs contribute zero. Zero denominators are interpreted by continuity after multiplication by $v^2$.

If $z\le g$, the slack in (D) is nondecreasing with $g$ at fixed $z$, since $T'\ge F'$. Thus it suffices to consider $z\ge g$. As $z$ increases from $g$ to $\min(1,g/v)$, the slack is nonincreasing since its derivative is $v^2(F'(z)-T'(z))\le0$. Beyond this point it stays constant. It remains to check

$$
T(g)(1-(1+v)^2/4)\ge F(g)-v^2F(\min(1,g/v)).
$$

For $v\le g$, multiply the difference by $8/3$ and put $t=T(g)$. This gives $t^2-4tv/3+(1-2t/3)v^2\ge(t-v)(t-v/3)\ge0$. For $g\le v$, put $g=a v$. The scaled difference is

$$
g v (1-v)\left[4/3-2a-(2/3)av+4a^2-(1+v)a^3\right].
$$

The bracket is at least $4/3-(8/3)a+2a^2>0$. This proves (D) and (C).

### Checking the static minimum

Combining (B) and (C) reduces the desired bound to

$$
2p+A-\sum_{i\ge1} b_i^2+B-1 \ \ge\ \frac{(1/B-3)_+}{8}p^2. \tag{E}
$$

For $B\ge1/3$, the left side equals $\sum b_i^2+A\sum i b_i+B-1\ge0$ by the static optimization in Section 1 above and $AB=\kappa$. That optimization gives $1-\sum b_i^2\le2\sqrt{\kappa\sum i b_i}$.

For $B<1/3$, replace $\kappa$ by $k=123/2000<\kappa$ at fixed $A$, so the left side decreases and the right side increases. Then $3k\le A\le1$. With $l$ positive static entries, $p=1/l+(l-1)A/4$ and $4/(l(l+1))\le A\le4/(l(l-1))$. At a shared endpoint either expression works. Multiply (E) by $8kA$ after moving everything to the left. The polynomial to check is

$$
8kA\left[1/l+(l+1)A/2-l(l^2-1)A^2/48-1\right]+8k^2-(A-3k)A p^2.
$$

Here is a small rational check. For each interval $[a,b]$ in the table, substitute $A=a+(b-a)y$ to get $\sum_{j=0}^4 c_j y^j$. The degree-four Bernstein coefficients are $\sum_{j=0}^i c_j\binom{i}{j}/\binom4j$ for $0\le i\le4$. The last column shows the floors after multiplication by $10^5$. They are positive, as required.

| $l$ | interval | scaled coefficient floors |
|---:|---|---|
| 5 | $[3k,1/5]$ | 15, 15, 16, 19, 24 |
| 4 | $[1/5,1/3]$ | 24, 67, 278, 580, 874 |
| 3 | $[1/3,2/3]$ | 874, 1713, 2986, 3891, 3317 |
| 2 | $[2/3,1]$ | 3317, 3635, 3524, 2550, 203 |

This proves (E), hence (A).

## 3. Concavity after changing the level heights

Take a fixed ordered list of levels $0=t_0<t_1<\cdots<t_l<1$. Use a nondecreasing step function $L(t)$ constant on the intervals starting at these levels, with increments $a_j\ge0$ from zero just before the first level. Use also a nonincreasing step function $q(t)$ in $[0,1]$ with corresponding values $q_j$, and write $q_{-1}=1$, $q_l=0$. With $r_j=1-t_j$,

$$
\int_0^1 L(t)\,dt=\sum_j a_j r_j,\qquad
1+\int_0^1 q(t)^2/(1-t)^2\,dt
=\sum_j(q_{j-1}^2-q_j^2)/r_j.
$$

Let $V(q)$ be the infimum of the square root of the product of these two expressions when the levels vary but their order stays fixed. The product is invariant under common scaling of all $r_j$. This lets us free $r_0$ and minimize the arithmetic mean of the two factors over their common scale, giving

$$
V(q)=\inf_{r_0\ge\cdots\ge r_l>0}
\frac12\sum_{j=0}^l\left(a_j r_j+\frac{q_{j-1}^2-q_j^2}{r_j}\right). \tag{F}
$$

Allowing ties does not change the infimum by continuity. The function $V$ is concave in $q$.

First suppose all increments and all drops are positive. The minimizer is unique by strict convexity in $r_j$ and varies continuously, since minimizers stay in a compact positive box locally. On each maximal contiguous block $[i,j]$ of equal $r$ at the minimizer, vary that common value. Its square must be $(q_{i-1}^2-q_j^2)/\sum_{k=i}^j a_k$. Thus the value is a sum over such blocks of

$$
\sqrt{\sum_{k=i}^j a_k}\ \sqrt{q_{i-1}^2-q_j^2}.
$$

Each block expression is concave by the concavity of the geometric mean of $q_{i-1}-q_j$ and $q_{i-1}+q_j$. Along any line segment in the strict region, (F) is continuously differentiable. Indeed the two difference quotients obtained by keeping the old or new minimizer fixed bound its difference quotient and converge to the same continuous partial derivative. The value is piecewise one of finitely many analytic block sums. There are only finitely many switches on a closed segment in this region, as distinct analytic sums have isolated intersections and all are analytic on a neighborhood of the segment. The derivative is nonincreasing between switches and continuous at switches, hence nonincreasing on the whole segment. This proves concavity there.

To include zeros use $a_j+\eta$ and mix $q$ with any strictly decreasing sequence with the same prescribed endpoints, with weight $\eta\downarrow0$. In the mixed sequence each squared drop is at least $(1-\eta)^2$ times its original value, by factoring it as difference times sum. Hence the perturbed infimum is at least $(1-\eta)V(q)$. Conversely every fixed positive test vector in (F) gives the corresponding upper limit by continuity. This proves convergence and concavity at the boundary too.

## 4. Reducing a tree to the ordered inequality

### Pending work and cut counts

For a horizontal cut at height $t$ away from vertices let $k(t)$ be the number of crossing branches. Write $x_v=n_v/n$. Put $\varepsilon=1/\sqrt W$ and call an edge small if its descendant leaf fraction is below $\varepsilon$. Otherwise call it large. There are at most $1/\varepsilon$ large edges across each cut. Thus the total length of large edges divided by $W$ is at most $1/(\varepsilon W)=\varepsilon$. Group all small edges into maximal subtrees, each beginning at the upper endpoint of the first small edge on a path. Use $t_j$ for the starting height of subtree $j$, $w_j$ for its total work divided by $W$, and
$$
\sigma=\sum_j w_j\ge1-\varepsilon,\qquad
q(t)=\sum_{j:t_j>t} w_j .
$$

We need the following lower bound on the cost of this pending work.
$$
\frac1{W^2}\int_0^1 k(t)^2\,dt
\ge \sigma^2+\int_0^1\frac{q(t)^2}{(1-t)^2}\,dt . \tag{P2}
$$
Indeed let $k_j(t)$ count the branches of small subtree $j$ across the cut, zero before $t_j$. These functions are nondecreasing, since no leaf finishes before height one. For any pair $j,l$, apply the integral form of Chebyshev's sum inequality on $[\min(t_j,t_l),1]$ to get
$$
\int_0^1 k_j(t)k_l(t)\,dt\ge \frac{W^2 w_j w_l}{1-\min(t_j,t_l)} .
$$
Summing proves (P2) since $\int_0^a (1-t)^{-2}dt=1/(1-a)-1$ and $k\ge\sum_j k_j$.

### Work concentrated on a smaller tree

With $x_v=n_v/n$ and $y_v=W_v/W$, equation (H1) gives
$$
D=n+(nW/2)Q,\qquad
Q=2\sum_{\{v,w\}\ \mathrm{siblings}}\min(x_v y_w,x_w y_v).
$$

Refining a cut preserves every transition between branches. At each cut, count branch entries up to and including each visit and sum these counts over visits. Integrating that sum gives total latency. Just the first appearances of the $k(t)$ branches contribute at least $k(t)(k(t)+1)/2$ in this integrand. Thus $O\ge\int_0^1 k(t)^2\,dt/2\ge W^2/2$, since $\int_0^1 k(t)\,dt=W$. Also $O\ge n$ and $Q\le1$, the latter by summing the two unsigned products in place of twice the minimum. Each pair of a work element and a leaf can be charged only at its separating vertex.

It is enough to consider sequences with $W/\sqrt n$ bounded above and away from zero, and $O/n$ bounded. Indeed $D\le n+nW/2$ and $O\ge\max(n,W^2/2)$, so any subsequence with positive limiting ratio on the $\sqrt n$ scale satisfies these restrictions.

Collapse each maximal small subtree to a terminal of the same leaf mass and deposit its entire normalized work $w_j$ there. All remaining large edges have their original branching heights but now carry zero work. Their discarded fraction is at most $\varepsilon$. The reduced tree has terminal work mass $\sigma\ge1-\varepsilon$. For this tree $y_v$ henceforth means total deposited work below or at $v$. Let $Q'$ be its sum as above. Then

$$Q\le Q'+3\varepsilon.$$

Inside each collapsed subtree the removed contribution is bounded by the sum of the unsigned cross terms, at most $x_j w_j\le\varepsilon w_j$. Removing a work atom of mass $b$ from a large edge can decrease the remaining sum by at most $2b$ since the other-side leaf masses on its ancestor path are disjoint.

### A random choice of splits

For a node $v$ write $x_v$ for its mass and $\Delta_v=x_v^2-\sum_{i\text{ child of }v}x_i^2$. There are numbers $a_v\in[0,1]$ on internal nodes, nonincreasing down each path, such that

$$
a_v x_v\le y_v,\qquad Q'\le\sum_{v\ \mathrm{internal}} a_v\Delta_v. \tag{G}
$$

Here is a constructive induction. At the current node use its current work $y_v$ and set $a_v=y_v/x_v$. This is at most one at the root. For each child $i$, scale its current descendant work down proportionally if necessary to cap $y_i$ at $a_v x_i$ before recursing. This makes the new ratios nonincreasing. The sum strictly inside child $i$ is at most $x_i y_i$ by the unsigned cross terms. Its loss is at most $x_i(y_i-a_v x_i)_+$ by homogeneity.

To pay for this loss put $e_i=y_i-a_v x_i$ before scaling, so $\sum e_i=0$. The gain from replacing the immediate sibling contribution by $a_v\Delta_v$ equals

$$
\sum_i x_i e_i+\sum_{i<j}|x_i y_j-x_j y_i|.
$$

For a negative $e_i$ and positive $e_j$ the determinant in absolute value is $x_i e_j+x_j(-e_i)$. Summing just the first term over $j$ pays at least $x_i(-e_i)$ because the positive excesses cover all deficits. Summing over $i$ leaves at least $\sum_i x_i(e_i)_+$ of the gain, as needed. This proves (G). Equivalently, for the inequalities we may increase each activation to the smallest *unscaled* ratio $y_u/x_u$ on the path from the root through $v$. This only increases the sum in (G) and preserves the path and mass constraints.

Choose one uniform $U\in[0,1]$ and split at every internal node with $a_v\ge U$. Stop at the others. The split nodes are ancestor closed. Write $x_i$ for the masses of the resulting terminals and give terminal $i$ the height $t_i$ of its parent split, using zero for an unsplit root. Telescoping yields

$$
Q'\le\mathbb E\left[1-\sum_i x_i^2\right].
$$

Each resulting terminal represents all leaves of its subtree. For this random pruning define $q_U(t)=\sum_{t_i>t}x_i$. Its expectation is at most the pending work $q(t)=\sum_{j:t_j^{\rm small}>t}w_j$ from (P2). Indeed, on a cut away from vertices, each internal node $v$ of the reduced tree immediately below the cut contributes $x_v$ precisely if it splits. Its expected contribution is $x_v a_v\le y_v$. A collapsed terminal immediately below the cut contributes nothing. The counted work belongs to disjoint subtrees whose small edges all start after the cut. Consequently the comparison holds simultaneously on every interval between successive original heights.

### Keeping both the traversal and the work charges

Fix an optimal unrestricted visit order and a positive integer rank cap $M$. Keep this order fixed in the argument below. At height $t$ record the sequence of its cut branches. For each visit its rank equals one plus the number of changes of branch so far. This is exactly the number of downward traversals of the cut to that point. Let $L(t)$ be the mean of the ranks clipped at $M$. It is nondecreasing in $t$, since refining a cut preserves every change. It lies between 1 and $M$.

If $k(t)$ branches cross this cut, the excess over clipped ranks is at least $k(t)^2/2-M k(t)$ by using the first occurrence of each branch. With $\omega=W/\sqrt n$ and $\int k=W$, (P2) gives

$$
O/n\ \ge\ \int L+\frac{\omega^2}{2}\left[1+\int q(t)^2/(1-t)^2\,dt\right]-o(1), \tag{H}
$$

provided $M\to\infty$ and $M=o(\sqrt n)$. The dropped amounts are bounded by $MW/n+\omega^2\varepsilon$.

Apply Section 3 to $L$ and $q_U$ on the common list of original internal heights. We claim uniformly in the pruning

$$
1-\sum_i x_i^2\le 2\sqrt{\kappa}\, V(q_U)+24 M^{-1/3}. \tag{I}
$$

If $V\ge1/(2\sqrt{\kappa})$ the bound is immediate. Otherwise vary the heights toward an infimum with the square root of the product less than 3. Keep the original tree, visit order, initial choice of small subtrees and realized pruning fixed. Only the lengths between distinct internal levels change. Compute ranks on the original tree, including all branches inside the small subtrees. This preserves the list of ranks and the relative order of the split levels. Both factors in the product are at least one, hence at most nine. Use $\eta=M^{-2/3}$ and retain the first $M$ pruning terminals with $t_i\le 1-\eta$, taking them in order of first appearance and keeping all such terminals if fewer. The omitted mass $\delta$ is at most

$$
\delta\le 3\sqrt\eta+9/(M\eta)=12M^{-1/3}.
$$

In fact $q_U(1-\eta)^2/\eta\le 1+\int q_U^2/(1-t)^2$. To see this, use monotonicity up to $1-\eta$ and $q_U(1-\eta)^2\le1$. After height $1-\eta$, all the early terminals are mutually separated. Each omitted early terminal is first visited after at least $M$ distinct retained terminals, so all its visits have clipped rank $M$ throughout this interval. This proves the second term using $\int L\le9$.

For retained terminals in first-appearance order use the merged ranks of Section 2. Each boundary counted at a height $t$ has at least one neighbor whose parent already split. Thus the two representatives lie on distinct original cut branches, forcing a change between their first appearances. The intervals between successive representatives do not overlap in their transitions. Consequently each merged rank is at most the actual rank of the corresponding first visit, and at most $M$. Every visit to that terminal has at least this clipped rank. The integrated retained mass-weighted rank is therefore at most $\int L$.

Apply (A) to the retained masses divided by their sum $m'=1-\delta$, then multiply by $(m')^2$. The unnormalized retained rank is at most $\int L$ and the unnormalized work term $(m')^2+\int q_{\rm retained}^2/(1-t)^2$ is at most $1+\int q_U^2/(1-t)^2$. The remaining factor $\sqrt{m'}$ is at most one. Adding $1-(m')^2\le 2\delta$ proves (I) on passage to the infimum. If no mass remains it is immediate.

Take expectations, use concavity of $V$ and bound its product infimum by the product at the actual heights. With $\overline L=\int L$ and $J=1+\int q^2/(1-t)^2$, (G) and (I) give

$$
Q\le 2\sqrt{\kappa}\,V(\mathbb E q_U)+o(1)
\le 2\sqrt{\kappa\overline L J}+o(1).
$$

The error includes $3\varepsilon+24 M^{-1/3}$, which tends to zero, for example with $M=\lfloor n^{1/4}\rfloor$. The last inequality uses $\mathbb E q_U\le q$ at the actual heights. The bounds on $O/n$ and $\omega$ imply by (H) that $\overline L,J$ stay bounded. Finally (H) and arithmetic-geometric mean give

$$
\frac D{O\sqrt n}\le
\frac{\omega\sqrt{\kappa\overline L J}}{\overline L+\omega^2 J/2}+o(1)
\le \sqrt{\kappa/2}+o(1).
$$

Together with the construction in Section 1, this establishes the claimed limit. $\square$

## 5. A separate estimate for finite batches

We retain a bound that is explicit in $n$. It uses the same small subtrees and inequality (P2) as the limit proof. The rank estimate changes. The goal here is
$$
R_{n,\mathrm{eq}}\le \frac{3}{16}\sqrt n+2n^{1/4}+\frac52.
$$

### An imbalance bound

Return to the original unit-height tree. The sum of all leaf heights is $I=n$. Write $x_v=n_v/n$ and $y_v=W_v/W$, including the entering edge in $W_v$. Both fractions are one at the root. Let $e_v$ be the entering edge length divided by $W$, with $e_{\mathrm{root}}=0$. Define
$$
s=\sum_{\{v,w\}\text{ siblings}}\left|x_v y_w-x_w y_v\right| .
$$
Expanding the minimum in (H1) gives
$$
D=\frac n2\left(1+W(1-s)\right).
$$
Indeed the sum of the unsigned cross terms before subtracting absolute differences counts each edge against every leaf outside its subtree. This total is $nW-I=nW-n$ before normalization.

Cut the tree horizontally at height $t\in(0,1)$ away from vertices. Split each crossing edge by inserting a unary vertex. This does not change $s,D,W$. Use the original child below each new vertex as a cut branch, so its entering edge is the part below the cut. The $k(t)$ branches partition all leaves. List their leaf fractions $x_i$ in nonincreasing order, with $y_i$ the work fractions counting only the parts below the cut. Then
$$
\sum_i x_i(x_i-y_i)\le s+1/W. \tag{P1}
$$

For the proof, for a parent $a$ and child $b$,
$$
x_b y_a-x_a y_b=x_b e_a+\sum_{c\ne b}(x_b y_c-x_c y_b),
$$
where $c$ ranges over the other children. Along the path to branch $i$,
$$
x_i(x_i-y_i)=
\sum_{a\to b}\frac{x_i^2}{x_a x_b}(x_b y_a-x_a y_b).
$$
Sum over cut branches. For each parent-child pair the sum of the weights is at most $x_b/x_a\le1$, since $\sum_{i\subset b} x_i^2\le x_b^2$. Each sibling determinant can contribute positively on only one side and is charged at most its absolute value. The edge terms at parent $a$ contribute at most $e_a\sum_b x_b^2/x_a\le e_a x_a$. Their total is at most $\sum_a e_a x_a=I/(nW)=1/W$. This proves (P1).

At a cut assign each pending subtree to its containing cut branch. Call these total assigned fractions $p_i$, so $\sum_i p_i=q(t)$. On cut branches reached by large edges, $y_i-p_i$ counts only remaining large edges. Their combined contribution to $\sum x_i(y_i-p_i)$ is at most $\varepsilon$. On cut branches reached by small edges, $x_i<\varepsilon$, so that part of the sum is also at most $\varepsilon$. Consequently (P1) gives
$$
\sum_i(x_i-p_i/2)^2\le u^2+q(t)^2/4,
\qquad
u^2=s+1/W+2/\sqrt W . \tag{P3}
$$

### Unrestricted latency

Every order must enter each cut branch at least once. At first entry all leaves there and in branches entered later are unfinished. Ignoring repeated entries bounds the latency cost per unit height below by $n\sum_i i x_i$, since the best order at this cut alone visits larger groups first.

For any integer $0\le a\le5$ put $B_a=\sum_{j=1}^a j^2$. Use (P3) and Cauchy–Schwarz to obtain
$$
\begin{aligned}
1+\sum_i\min(i-1,a)x_i
&=1+a-\sum_{i=1}^a(a-i+1)x_i\\
&\ge1+a-\frac{a q(t)+\sqrt{B_a(4u^2+q(t)^2)}}{2}.
\end{aligned}
$$
Pad the cut by zeros if needed. Let $f(u,q)$ be the maximum of these six lower bounds. One leaf per branch can be charged its full excess rank $i-1$ instead of the truncated rank. This gains at least $k(k-1)/2-5k$ at a cut with $k=k(t)$. Integrating and using (P2), with $\sigma^2\ge 1-2/\sqrt W$, gives
$$
O+\frac{11}2W+W^{3/2}
\ge n\int_0^1 f(u,q(t))\,dt
+\frac{W^2}2\left(1+\int_0^1\frac{q(t)^2}{(1-t)^2}\,dt\right).
$$

Divide by $\sqrt n W$ and change variables to $z=(1-t)\sqrt n/W$. The constant contribution $W/(2\sqrt n)$ becomes the integral of $1/(2z^2)$ from $\sqrt n/W$ to infinity. The right hand side after division therefore dominates
$$
J(u)=\int_0^\infty
\min\left\{\frac1{2z^2},\
\min_{0\le q\le1}\left[f(u,q)+\frac{q^2}{2z^2}\right]\right\}\,dz .
$$
The certificate below gives $J(u)\ge(8/3)(1-u^2)$ for $0\le u\le1$. For $u>1$ this is immediate.

Using $D=n+n\sqrt W+(nW/2)(1-u^2)$ we conclude
$$
D\le n+n\sqrt W+\frac{3\sqrt n}{16}\left(O+\frac{11}2W+W^{3/2}\right).
$$
Directly from the rank bound, $O\ge n$ and $O\ge\frac12\int k(t)^2dt\ge W^2/2$. These give
$$
\frac{n\sqrt W}O\le(2n)^{1/4},\quad
\frac{\sqrt n W}O\le\sqrt2,\quad
\frac{\sqrt n W^{3/2}}O\le 2^{3/4}n^{1/4},
$$
which imply the stated finite bound.

### The integer certificate

For $z\ge1$ the integrand is exactly $1/(2z^2)$ as $f\ge1$. The tail contributes $1/2$. Split each of $u,z,q$ on $[0,1]$ into $d=256$ closed intervals. In each box use the right endpoints for $u,z$ and the right endpoint of $q$ in $f$, since these terms are nonincreasing. Use the left endpoint of $q$ in the positive penalty $q^2/(2z^2)$. This bounds the integrand below throughout the box. The target $(8/3)(1-u^2)$ uses the left endpoint of $u$.

The integer certificate script uses only integers and exact fractions. Multiply all integrand bounds by $N=2^{24}$. For the interval with right endpoints $i/d,j/d$ for $u,q$, take the largest of the integers
$$
(1+a)N-a j b-
\left\lceil\sqrt{B_a(4i^2+j^2)b^2}\right\rceil,\qquad b=N/(2d),\quad 0\le a\le5.
$$
For each right endpoint $l/d$ of $z$, add $\lfloor N(j-1)^2/(2l^2)\rfloor$, take the minimum over $j$, and cap this by $\lfloor Nd^2/(2l^2)\rfloor$. Summing over $l$, dividing by $Nd$ and adding the tail gives a lower integral for each interval of $u$. The smallest margin over the target is $38721309/4294967296>0.009$, on the interval $[128/256,129/256]$.

All cell bounds and the final margin are checked by integer arithmetic in [equal_integer.py](equal_integer.py). This proves the displayed finite estimate. The smaller sharp coefficient in the limit was proved separately in Sections 1 through 4. $\square$

## 6. Reproducing the checks

The [sharp-limit tests](equal_sharp.py) interpolate all four polynomials directly from (E), test (D) on a $65^3$ grid and integrate the maximum defining $P$ independently on 800 rational examples. They also compare direct merged ranks with (A) and (B), test the value in (F) by enumerating contiguous partitions, and compare pruning against original visits on 480 trees. The concavity tests use 50-digit decimal square roots. The other tests here use integers or exact fractions. See the [stored results](evidence/equal_sharp.json).

For the finite estimate, [the integer check](equal_integer.py) and [a separate implementation](equal_grid.py) recompute the integral certificate. [Cut tests](equal_cuts.py) check (P1) through (P3) on rational trees. Both replay modes run all these tests. The [instructions](REPLAY.md) describe the coverage and separate the finite experiments from the mathematical claims.
