# The latency cost of perfect prefix reuse

## Abstract

How much waiting can a serial scheduler avoid by permitting a little repeated work? We study a batch whose only reusable state is the last root-to-leaf path. Among minimum-work orders take the one with least total completion time. Its worst ratio to unrestricted minimum latency has an exact formula requiring at most three candidate integer triples. With $n$ requests this price is $(1-\sqrt{2/3})n+\sqrt{3/8}+O(1/n)$. Extremal instances need only three principal groups. If the shortest path has at least a fraction $\rho$ of the longest path and total work may exceed the minimum by a fraction $\delta$, the worst ratio has order $\min(n,\sqrt{n/\rho},1/\delta)$ for $0\le\delta\le1$, with a zero denominator interpreted as infinity. At equal heights and zero allowance, the limiting lower and upper ratios on the $\sqrt n$ scale lie between 0.17547 and 0.1875. A polynomial tree algorithm obtains the stated order. On 105,420 groups of eight requests from two 2026 traces, allowing 1% extra work reduces the count with a latency penalty from 21,880 to 2,433. Simple exchanges recover most of the available savings in these instances, with concrete local failures. These are offline path costs. Live serving adds queueing, hardware and memory effects.

## 1. A scheduling question shared by routing and inference

A machine finishes one job and retains its current setup. If the next job follows the same sequence of setup steps up to a branch point, only the new suffix must be built. A programmer processing prompts with a single retained prefix path faces the same abstraction. A scheduler can avoid every repeated setup by finishing one branch before moving to another. The cost is that a long tail may hold up many short jobs elsewhere.

This question has a close routing analogue. Mark the $n$ customers on the leaves of a rooted tree with positive edge lengths. A delivery vehicle starts at the root and uses shortest paths in its chosen visit order. Subtract from each travel time its upward component. Summing these downward times until each delivery gives our objective. Section 2 makes the transformation exact.

- Averbakh and Berman [1] treat tour length as the primary objective and waiting time as secondary. Webb [2] evaluates depth-first delivery routes on trees and cacti. Alpern and Lidbetter [3] study conditions for depth-first optimality. We use the classical tree structure and adjacent-interchange argument.
- Zheng et al. [4, Theorem 3.1] link offline depth-first ordering to maximal prefix reuse when the longest request fits. Qu et al. [5] study the interaction of scheduling and reclamation, including variations in latency at equal work. Their system includes features absent here.
- Geometric tours are standard in minimum latency approximation [6]. Our algorithm allocates a **hard** extra-work budget across geometric targets. It works on selected paths of a tree with zero return cost.

The results to check for priority are the exact finite supremum for the specific downward-time objective, the joint order in height spread and work slack, and the constructive guarantee. Merely finding an example where minimum work delays small jobs would be insufficient. The sources ledger distinguishes full texts from abstract screens.

## 2. Normalization and the best contiguous order

Let $T$ be a finite rooted tree with $n\ge1$ labeled leaves of positive height, all requested at time zero. Traversing an edge downward costs its length. Returning upward is free. No parallelism, arrivals, decoding stage or voluntary waiting are modeled. The path to $i$ has length $h_i$ and the common path of $i,j$ has length $L_{ij}$. With no saved work at the start, serving $i$ first costs $h_i$, and serving $j$ immediately after $i$ costs $h_j-L_{ij}$. Write $C_i$ for the time of completion in the chosen order and latency for $\sum_i C_i$.

Let $W$ be the sum of all edge lengths, $I=\sum_i h_i$, $O$ the minimum latency over all permutations, and $O_\delta$ the minimum under a total-work limit $(1+\delta)W$ for $\delta\ge0$. Write $D=O_0$. In the symmetric tree metric a leg from $i$ to $j$ has length $d_{ij}=h_i+h_j-2L_{ij}$. Its downward cost is $(d_{ij}+h_j-h_i)/2$, also for the first leg if the starting height is zero. If $B$ is total symmetric delivery latency for the same order, then

$$
\sum_i C_i=(B+I)/2 .
$$

Thus unconstrained optimal orders agree under both metrics. Ratios of objective values can differ. In the symmetric closed walk, add the final return to the root. Its total length is twice our total work.

Each edge is built once per run of descendant requests in the order. Since all lengths are positive, work $W$ is necessary and sufficient for **contiguity** of every descendant set. Such orders are precisely depth-first orders. For sibling subtrees $v,w$, let $n_v,n_w$ count their leaves and $W_v,W_w$ include their entering edges. Putting $v$ before $w$ contributes $W_v n_w$ in cross-delay. Sorting children at each vertex by increasing $W_v/n_v$ chooses the smaller term for every pair. Consequently

$$
D=I+K,\qquad K=\sum_{\{v,w\}\text{ siblings}}\min(W_v n_w,W_w n_v). \tag{1}
$$

The $I$ term counts the cost of each edge for all its own descendants. Every other delay in a contiguous order comes from a preceding sibling at exactly one branching point.

For limiting arguments allow zero edge lengths and keep $D$ defined by (1) on the **same hierarchy**. This is the best contiguous latency even if free edges would allow extra minimum-work orders. Both $D$ and $O$ are continuous in the lengths. The trace application suppresses redundant zero branches, except for terminal markers naming duplicate requests or paths ending at internal nodes. Each remaining nonterminal separating edge has positive length. A marker alone cannot split a descendant set, so (1) still gives the true minimum-work latency there.

## 3. The exact price

For nonnegative integer counts $a=(a_1,a_2,\ldots)$ summing to $n$, define

$$
C(a)=\sum_{i<j}a_i a_j,\qquad T(a)=\sum_{i\ge1} i a_i .
$$

The use of $C(a)$ as a pair count is distinct from the completion time $C_i$. We can take vectors of length $n$ and pad with zeros.

**Theorem 1.** Over all positive length trees with $n$ requests the sharp supremum is

$$
R_n=\sup D/O=\max_a \frac{n+C(a)}{T(a)}. \tag{2}
$$

A maximizing vector is decreasing in the weak sense and has at most three nonzero entries. For $n=1,2,3,4$ the answers are $1,1,5/4,7/5$. For $n\ge5$ put

$$
r=n-\sqrt{2n^2/3-n},\qquad \mu=(n/3+r,\ n/3,\ n/3-r).
$$

It suffices to try floor or ceiling in each coordinate of $\mu$, keeping triples of sum $n$ in decreasing order. At most three survive. Furthermore

$$
r-\frac{1}{3n}\le R_n\le r,\qquad
R_n=(1-\sqrt{2/3})n+\sqrt{3/8}+O(1/n). \tag{3}
$$

The supremum is unchanged if lengths must be positive integers.

### 3.1 Removing shared positive costs

Consider a positive edge with cost $c$ whose strict descendants have total cost $b>0$. Hold the rest of the tree fixed. In one auxiliary tree put all $c+b$ on that edge and zero its descendants. In a second set the edge to zero and multiply all its descendants by $(c+b)/b$. The original is the weighted average with weights $c/(c+b)$ and $b/(c+b)$.

The latency $D$ is affine on this segment. In (1) comparisons at ancestors see an unchanged subtree total, internal comparisons among descendants scale together, and $I$ is linear. For the unrestricted optimum $O$, every permutation gives a linear form, so their minimum is concave. Each endpoint has positive total cost. The original ratio is no larger than the larger endpoint ratio. At either endpoint the number of positive edges decreases. Iteration ends with positive costs on pairwise incomparable edges.

Call the remaining positive costs $q_i$, covering disjoint groups of $m_i$ leaves. Some leaves can be free. Upon first paying for a group, all its leaves can be completed immediately at no further cost. Removing their later visits cannot hurt anyone. Thus the unrestricted optimum is

$$
\sum_i m_iq_i+\sum_{i<j}\min(m_j q_i,m_i q_j).
$$

Now put each $q_i$ on just one leaf edge in its group, making the other leaves free. The new $D$ falls by exactly $\Delta=\sum_i(m_i-1)q_i$. Ancestor comparisons in (1) see unchanged totals, and inside each group only one path has positive cost. The new unrestricted optimum is $\sum_i q_i+\sum_{i<j}\min(q_i,q_j)$, a drop of at least $\Delta$. Since $D\ge O>0$ and the new optimum is positive, the ratio has not decreased. It suffices to bound leaf costs alone.

### 3.2 An integer interpolation for cross-delay

Normalize the remaining leaf costs to a probability vector $p$ of sum one, including free leaves. In descending cost order $p_1\ge p_2\ge\cdots$, shortest job first gives $O=\sum_i i p_i$ and $D=1+K$. For an arbitrary finite probability vector $p$ and integer $k\ge1$ define

$$
G(k,p)=\frac1k\max \mathbb E C(A),
\quad A_i\in\mathbb Z_{\ge0},\quad \sum_i A_i=k,\quad \mathbb E A=kp .
$$

An independent sample of $k$ draws supplies a feasible count vector. A maximizer exists by finiteness of its support space. Mixing distributions shows concavity in $p$. Padding with zero coordinates has no effect.

For fixed $p$, $G$ is nondecreasing in $k$. Append one independent draw with law $p$ to an optimizer. The expected increment in $C$ is $k(1-\sum_i p_i^2)$. By $\mathbb E A_i^2\ge(\mathbb E A_i)^2$ this is at least $2\mathbb E C(A)/k$. Dividing the enlarged expected pair count by $k+1$ proves the assertion.

We claim $K\le G(n,p)$ on every hierarchy. Refine any multiple split to binary splits with zero extra edge cost. This can only restrict contiguous orders, so an upper bound for the refinement suffices. At a binary split let child sizes be $a,b$, normalized local mass vectors $u,v$, and left mass $x$. If a mass vanishes, choose any conditional vector there. Then

$$
K=x K_u+(1-x)K_v+\min(x b,(1-x)a).
$$

Use induction from one leaf, where both sides are zero. Compare this piecewise affine function to the concave function $G(n,(xu,(1-x)v))$. At $x=0,1$ the claim follows by induction and monotonicity in count. At $x=a/n$, concatenate optimizing counts of sizes $a$ and $b$ on their disjoint supports. The expected pair count gains exactly $ab$ beyond the two internal terms. After division by $n$ it bounds the displayed expression. The three points suffice by concavity on each segment.

Choose a maximizing random $A$ for $G(n,p)$, with coordinates kept in the fixed order of $p$. Then

$$
\frac{D}{O}\le\frac{n+\mathbb E C(A)}{\mathbb E T(A)}
\le\max_a\frac{n+C(a)}{T(a)} .
$$

The last comparison is a weighted average with weights proportional to $\Pr(A=a)T(a)$.

### 3.3 Attaining the bound in the limit

Sort the nonzero entries $a_i$ in descending order. Form root branches with $a_i$ leaves each. Give each entering edge length one, one terminal edge length $M a_i$ and the other $a_i-1$ terminal edges length one. After division by $M$ and passage to the limit, each branch has just one charged leaf. Formula (1) gives $D/M\to n+C(a)$. The unrestricted optimum tends after scaling to the shortest-first cost $T(a)$. Finite integral $M$ uses only positive integers. A bounded branching factor of at least two also suffices by binary refinement with negligible extra lengths and the same upper bound.

For seven leaves take $(4,2,1)$ and $M=10{,}000$. Enumerating all $5{,}040$ orders gives $W=70{,}007$, $D=210{,}032$ and $O=110{,}039$. The ratio is 1.908705, just below $21/11$. The first three values refer to the actual integer tree, and the fraction to the supremum.

### 3.4 Why three groups suffice

Sorting improves the denominator without changing $C$. At the maximum ratio $R$ the same vector minimizes $\sum_i [\binom{a_i}{2}+R i a_i]$ subject to the count constraint, since $C(a)=\binom{n}{2}-\sum_i\binom{a_i}{2}$. Select the $n$ smallest marginal costs $j+Ri$ with $i\ge1$ and integer $j\ge0$. The first two balanced parts in (2) already give $R>n/6$. Indeed the numerator is $n+\lfloor n^2/4\rfloor$ and the denominator is $n+\lfloor n/2\rfloor$. Before cost $4R$ the first three coordinates supply $\lceil3R\rceil+\lceil2R\rceil+\lceil R\rceil>n$ increments. No fourth part is needed.

Direct comparison resolves $n\le4$. For $n\ge5$ all coordinates of $\mu$ are nonnegative, and on triples of sum $n$ one has

$$
n+C(a)-rT(a)=n+n^2/3-2nr+r^2-\tfrac12\|a-\mu\|^2
=-\tfrac12\|a-\mu\|^2 . \tag{4}
$$

Some integer rounding of $\mu$ preserves the sum and has squared error at most $2/3$. If the fractional parts sum to one, round the largest fraction $z$ up. The squared error is at most $1-2z+z=1-z\le2/3$. For sum two use complements. A sum of zero needs no rounding. Sorting cannot increase squared error relative to the ordered center. Since $T(a)\ge n$, (4) proves the bounds in (3).

For any sorted optimal triple, $T(a)\le2n$. Equations (3) and (4) give squared error at most $4/3$. An error of magnitude at least one in a single coordinate forces total squared error at least $3/2$ because errors sum to zero. Thus only the indicated floors and ceilings can occur. Expanding the radical in $r$ completes the proof.

## 4. A little repeated work and a floor on path lengths

Assume $h_i\in[\rho H,H]$ where $H=\max_i h_i$ and $0\le\rho\le1$. Use infinity for reciprocals at zero. Theorem 1 allows extremely unequal lengths. The next result changes one or both assumptions responsible for its linear growth.

**Theorem 2.** For $0\le\delta\le1$, let $M=\max(1/n,\sqrt{\rho/n},\delta)$. Uniformly in these parameters,

$$
\frac{1}{600M}\ \le\ \sup_T\frac{O_\delta}{O}\ \le\ \frac{3}{M}. \tag{5}
$$

A polynomial algorithm attains at most $4/M$ times $O$ without violating the work cap. In particular, equal leaf depths give growth of order $\sqrt n$ at zero slack. Any fixed positive allowance gives a constant bound. For $\delta>1$ the ratio is between 1 and $1+1/\delta$.

### 4.1 Upper bounds

First, $O_\delta\le D$, so $R_n\le n$ suffices for the linear term. In a uniformly random sibling order every edge delays each outside leaf with probability $1/2$. The best contiguous order therefore satisfies $D\le I+nW/2$. The $i$th completion in any order is at least $\rho H$, and also at least $W-(n-i)H$ since each remaining transition costs at most $H$. As $W\le nH$, summing and bounding a decreasing positive part by its integral gives

$$
O\ge n\rho H+\sum_{j=0}^{n-1}(W-\rho H-jH)_+
\ \ge\ n\rho H+\frac{(W-\rho H)^2}{2H}.
$$

Use $I\le O$ and write $x=W/H$. For $\rho>0$ it follows that

$$
\frac{D}{O}\le 1+\frac{nx}{2n\rho+(x-\rho)^2}
\le 1+\frac{1+\sqrt{1+2n/\rho}}4. \tag{6}
$$

The last step maximizes the fraction at $x=\sqrt{\rho^2+2n\rho}$. At equal heights Section 4.4 improves this coefficient strictly.

For $\delta>0$, take the longest prefix of an unrestricted optimum finishing by $\delta W$. Append a depth-first order restricted to the remaining leaves. Its extra work is at most $W$. Each new tail completion is at most $(1+\delta)W$ while the corresponding order statistic in the unrestricted solution exceeded $\delta W$. Thus $O_\delta/O\le1+1/\delta$. Taking the best of the three bounds proves the right side of (5).

### 4.2 Constructing the schedule without the optimal tour

Compute $f(k)$, the least total length of a rooted subtree spanning $k$ leaves, and a witnessing leaf set for each $k$. For a leaf use costs zero and its entering length. Internally combine counts by minimizing sums over allocations among the children, adding the entering length once for each positive total. The root has no entering charge. This is a tree knapsack with polynomially many count pairs, and $f(n)=W$. In any order the $k$th completion costs at least $f(k)$.

If $\delta=0$, return the sorted depth-first order. Otherwise put $\beta=\max(2,1+1/\delta)$ and initialize a threshold $b=\delta W(\beta-1)/\beta$. While some $k\ge1$ has $f(k)\le b$, record the largest such $k$, its witness and cost $B=f(k)$, then replace $b$ by $B/\beta$. The next count is strictly smaller, so there are at most $n$ passes even for lengths of very different magnitudes.

Reverse the recorded list. Visit only the previously unserved leaves of each witness in a contiguous order and finish the remaining leaves by an ordinary depth-first traversal. Restricting a traversal to a subset only removes edges. Starting warm can only help. The successive charges $B_j$ in this forward list grow by at least $\beta$, so their sum is at most $\delta W$. At the end of a stage with count $k_j$, at least $k_j$ leaves have finished regardless of overlaps.

For $k_{j-1}<i\le k_j$ (with initial count zero), the previous smaller-budget stage was maximal at $B_j/\beta$, or no leaf fit. Hence $f(i)>B_j/\beta$ while the new $i$th completion is at most $\beta B_j/(\beta-1)$. For any $i$ beyond the largest count, $f(i)$ exceeds the initial threshold. This also covers an empty list. The ratio of every completion order statistic to its unrestricted counterpart is bounded by

$$
\max\left(\frac{\beta^2}{\beta-1},\frac{\beta(1+1/\delta)}{\beta-1}\right)
=\frac{\beta^2}{\beta-1}.
$$

At $0<\delta\le1$ this equals $1/\delta+2+\delta$. Returning the better latency of this order and the best contiguous order proves the constructive bound in Theorem 2. The algorithm optimizes for a guarantee. At small allowances the first threshold can be too small to afford even one leaf. Section 6 tests a separate local policy.

### 4.3 A uniform lower construction

The trivial ratio one suffices when $n<64$ or $\delta>1/16$. Otherwise take

$$
s=\min\!\left(\max(1,\lceil\sqrt{\rho n}\rceil),\left\lfloor\frac{1}{16\delta}\right\rfloor\right),
\quad p=(2s+3)\delta+n^{-4},\quad d=\max(\rho,2p),\quad e=n^{-5},
$$

omitting the second count bound when $\delta=0$. Then $p<1/3$, $d\le1$ and $s$ leaves room for cheap jobs in both of two nearly equal root groups. Each group pays $p$ on entry. It has $s$ heavy leaves on separate tails of length $1-p$. The remaining leaves share an additional segment of length $d-p-e>0$ and each has a terminal tail of length $e$. Thus $H=1$ and the minimum height is $d$.

The tree has $W=2s(1-p)+2d+(n-2s-2)e<2s+3$. Because $p>\delta W$, no order respecting the cap can reenter a group. Every job in the second group waits through at least $s(1-p)$ work in the first, giving $O_\delta\ge ns/4$.

Unrestricted service can finish both cheap sets before the $2s$ heavy leaves. The cheap phase costs at most $2d+ne\le3d$, and the heavy suffix contributes at most $1+\cdots+2s\le3s^2$ beyond that phase. Therefore

$$
O\le3nd+3s^2\le3n\rho+30ns\delta+6n^{-3}+3s^2 .
$$

Now $\rho/s\le\max(\sqrt{\rho/n},32\delta)$ because the floor of a number at least one is at least half the number, and $s/n\le\sqrt{\rho/n}+1/n$. Dividing by $ns$ bounds $O/(ns)$ by $138M$. This gives (5) with room to spare. Rounding $p$ and then $d$ upward by arbitrarily small rational amounts while maintaining $d\le1$ and $d\ge2p$ preserves the strict work barrier and the height floor. Scaling then gives the same order with integer lengths.

### 4.4 Equal path lengths force a smaller coefficient

Let $R_{n,\mathrm{eq}}$ denote the supremum of $D/O$ for equal positive leaf heights.

**Equal-height bound.** One has
$$
0.17547<\liminf_{n\to\infty} \frac{R_{n,\mathrm{eq}}}{\sqrt n}
\le\limsup_{n\to\infty}\frac{R_{n,\mathrm{eq}}}{\sqrt n}\le\frac{3}{16}.
$$
In fact $R_{n,\mathrm{eq}}\le (3/16)\sqrt n+2n^{1/4}+5/2$ for every $n$. This makes the coefficient $1/(2\sqrt2)$ in (6) strictly too large at equal heights. Determining the sharp coefficient remains open. The upper bound uses a small exact integer certificate.

**Cross-delay and imbalance.**

Scale the common height to one. Write $x_v=n_v/n$ and $y_v=W_v/W$, including the entering edge in $W_v$. Both fractions are one at the root. Let $e_v$ be the entering edge length divided by $W$, with $e_{\mathrm{root}}=0$. Define
$$
s=\sum_{\{v,w\}\text{ siblings}}\left|x_v y_w-x_w y_v\right| .
$$
Expanding the minimum in (1) gives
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

**When does the work enter small branches?**

Put $\varepsilon=1/\sqrt W$ and call an edge small if its descendant leaf fraction is below $\varepsilon$. Otherwise call it large. There are at most $1/\varepsilon$ large edges across each cut. Thus the total length of large edges divided by $W$ is at most $1/(\varepsilon W)=\varepsilon$. Group all small edges into maximal subtrees, each beginning at the upper endpoint of the first small edge on a path. Use $t_j$ for the starting height of subtree $j$, $w_j$ for its total work divided by $W$, and
$$
\sigma=\sum_j w_j\ge1-\varepsilon,\qquad
q(t)=\sum_{j:t_j>t} w_j .
$$

Two bounds connect this still-pending work to the cost of a schedule. First,
$$
\frac1{W^2}\int_0^1 k(t)^2\,dt
\ge \sigma^2+\int_0^1\frac{q(t)^2}{(1-t)^2}\,dt . \tag{P2}
$$
Indeed let $k_j(t)$ count the branches of small subtree $j$ across the cut, zero before $t_j$. These functions are nondecreasing, since no leaf finishes before height one. For any pair $j,l$, apply the integral form of Chebyshev's sum inequality on $[\min(t_j,t_l),1]$ to get
$$
\int_0^1 k_j(t)k_l(t)\,dt\ge \frac{W^2 w_j w_l}{1-\min(t_j,t_l)} .
$$
Summing proves (P2) since $\int_0^a (1-t)^{-2}dt=1/(1-a)-1$ and $k\ge\sum_j k_j$.

Second, at a cut assign each pending subtree to its containing cut branch. Call these total assigned fractions $p_i$, so $\sum_i p_i=q(t)$. On cut branches reached by large edges, $y_i-p_i$ counts only remaining large edges. Their combined contribution to $\sum x_i(y_i-p_i)$ is at most $\varepsilon$. On cut branches reached by small edges, $x_i<\varepsilon$, so that part of the sum is also at most $\varepsilon$. Consequently (P1) gives
$$
\sum_i(x_i-p_i/2)^2\le u^2+q(t)^2/4,
\qquad
u^2=s+1/W+2/\sqrt W . \tag{P3}
$$

**A lower bound on unrestricted latency.**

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

**An integer integral certificate.**

For $z\ge1$ the integrand is exactly $1/(2z^2)$ as $f\ge1$. The tail contributes $1/2$. Split each of $u,z,q$ on $[0,1]$ into $d=256$ closed intervals. In each box use the right endpoints for $u,z$ and the right endpoint of $q$ in $f$, since these terms are nonincreasing. Use the left endpoint of $q$ in the positive penalty $q^2/(2z^2)$. This bounds the integrand below throughout the box. The target $(8/3)(1-u^2)$ uses the left endpoint of $u$.

The integer certificate script uses only integers and exact fractions. Multiply all integrand bounds by $N=2^{24}$. For the interval with right endpoints $i/d,j/d$ for $u,q$, take the largest of the integers
$$
(1+a)N-a j b-
\left\lceil\sqrt{B_a(4i^2+j^2)b^2}\right\rceil,\qquad b=N/(2d),\quad 0\le a\le5.
$$
For each right endpoint $l/d$ of $z$, add $\lfloor N(j-1)^2/(2l^2)\rfloor$, take the minimum over $j$, and cap this by $\lfloor Nd^2/(2l^2)\rfloor$. Summing over $l$, dividing by $Nd$ and adding the tail gives a lower integral for each interval of $u$. The smallest margin over the target is $38721309/4294967296>0.009$, on the interval $[128/256,129/256]$.

**A five-group lower bound.**

For any fixed finite list of decreasing proportions $x_i>0$ summing to one, let $R=\sum i x_i$. Use one root branch of size $n_i=n x_i+O(1)$ per proportion. Give it $k_i=x_i\sqrt{2Rn}+O(1)$ separate heavy leaves, with the rest sharing a long common path. Specifically use an entering edge of length $n^{-3}$, heavy terminals of length $1-n^{-3}$, and a common cheap path of length $1-2n^{-3}$ followed by cheap terminals of length $n^{-3}$. All heights are one. Scaling gives integers. Each branch has work $k_i+O(1)$. The root terms in (1) alone give
$$
D\ge n\sqrt{2Rn}\sum_{i<j} x_i x_j-O(n).
$$
Serving all cheap groups in descending size and then all heavy leaves gives $O\le 2Rn+O(\sqrt n)$. Let $g$ be the fixed number of groups. The cheap requests in group $i$ finish by time $i+O(n^{-2})$, so their total completion time is at most $nR+O(1)$. The $K=\sqrt{2Rn}+O(1)$ heavy leaves begin the second phase at time at most $g+O(n^{-2})$. Each transition takes at most one. Their total completion time, including the wait during the cheap phase, is at most $K(g+O(n^{-2}))+K(K+1)/2=nR+O(\sqrt n)$. Hence the leading coefficient is at least
$$
\frac{1-\sum_i x_i^2}{2\sqrt{2\sum_i i x_i}} .
$$
Taking $(369,285,200,115,31)/1000$ makes this strictly larger than $0.17547$.

**Optimization within this construction.**

For $R>1$, the best coefficient in this family is about $0.1754765351$. For fixed $R$ minimize $\sum_i x_i^2$. Choose $k\ge2$ with $(k+1)/3\le R\le(k+2)/3$. Put $M=k(k^2-1)/12$ and $\gamma=((k+1)/2-R)/M$. The optimum is
$$
x_i=\max\{0,1/k+((k+1)/2-i)\gamma\}.
$$
Indeed $2/[k(k+1)]\le\gamma\le2/[k(k-1)]$, making the positive part supported within the first $k$ coordinates. The vector has sum one and mean rank $R$. In the quadratic expansion against any feasible alternative, the linear term is nonnegative because the affine expression before taking positive parts gives exactly zero linear term, and all changes on negative coordinates of that expression are nonnegative.

Thus $\sum x_i^2=1/k+M\gamma^2$. The derivative of the resulting coefficient in $R$ has the sign of $2(k+1)\gamma-3M\gamma^2-1+1/k$. This expression decreases with $R$ on each interval. Its left endpoint value is $(-k^2+5k+2)/[k(k-1)]$, and its right endpoint agrees with the next interval's left value. The maximum therefore occurs at $k=5$ and $\gamma=(3-\sqrt3)/15$. This optimizes the stated lower family only. $\square$

## 5. Attempts to falsify the bounds

The equal-height argument was checked by a second integer calculation on a different grid of dimensions $224,320,288$, at scale $1,000,003$. Its smallest margin is $349261/40000120$. Rational tests on 672 generated trees compare 4,368 cut layers, including 1,115 with pending work, with 504 subset optima. A separate recurrence optimizes the cross count at each rank cost for sizes through 128. Its 11,017,632 state transitions recover the unrestricted prices from Theorem 1. These computational checks are internal to the study.


The numerical tests below are checks on the proofs. Their finite coverage cannot establish Theorems 1 and 2.

1. Direct evaluation of (2) over 215,307 integer partitions, covering all $1\le n\le40$, agreed with the rounding rule. For 10,015 counts, including 15 around powers of ten up to $10^{120}$, we also checked the largest used increment against the smallest unused one by integer arithmetic.
2. A separate numerical search covered all 11,464 labeled binary hierarchies for $2\le n\le7$, each with and without equal path lengths. It fixes service order $0,\ldots,n-1$, since all labelings are present. If a subtree starts a run at position $i$, its entering length receives coefficient $n-i$ in this order's latency. Normalize the resulting linear form to one. Maximize (1) with nonnegative lengths and an auxiliary variable per pair bounded by both products. Taking the maximum over labelings implements optimization over service permutations in the denominator. The 22,928 linear programs reproduced the unrestricted formula within $10^{-7}$. At equal heights the observed maxima were $1,1,1,31/29,11/10,29/26$ to that tolerance. These last values are numerical leads.
3. A backward subset solver stores nondominated pairs of remaining work and remaining latency. Choosing the next leaf at cost $t$ with $k$ requests outstanding adds $(t,kt)$. On 314 seeded trees with two through twelve jobs, including duplicates and nested paths, it checked the upper bounds and 1,884 constructive budget cases. For at most eight leaves the checks also enumerated 686,976 complete permutations across the generated cases.

## 6. What happens on recent prompt geometries?

### 6.1 Protocol and scope

We used Liu, Yu and Yang's 2026 public prefix-block archive [7] at the revision pinned in the source ledger. FreeInference contains 327,548 coding and assistant requests from July 11–17. Chutes contains 515,817 chat and roleplay requests from March 10–July 19. The archive tokenizes with Qwen3-Coder-30B-A3B, filters by context length and uses 16-token blocks. We count an archived block as one unit, including a partial end block when present. No model weights, prompts or text judgments entered this calculation. Only lengths, common-prefix lengths and two diagnostic flags are redistributed.

In supplied completion order take consecutive disjoint groups of eight within each source, dropping a final incomplete group. Also take the first twelve of each run of 192 requests if twelve remain. Repeat both schemes after globally sorting each trace by arrival, breaking ties by file position. The alternate clock and larger groups reuse the same data. A narrower diagnostic requires distinct nonzero session IDs and the latest arrival strictly before the earliest completion. This tests overlap of recorded intervals. It cannot establish a common device, a common model, or availability for reordering.

**Every group is treated as an isolated simultaneous batch.** A grouping based on completions can use future information. Even arrival groups may include follow-up requests dependent on earlier replies. These experiments sample prefix shapes. They do not simulate elapsed service, observed provider choices, cache eviction, or benefits of holding real users in a queue. We make finite descriptive comparisons with neither independence assumptions nor population confidence intervals.

For each geometry a forward subset program with last leaf and served set computes $O$ and the least work $H_*$ attaining it. On a transition at cost $t$, latency increases by the number still unserved times $t$. If $H_*>1.01W$, an additional nondominated frontier solves both work limits. For a served set $S$, any excess above the length of its induced rooted subtree is already spent. Discarding excess above $0.05W$ cannot lose a needed order. Once accumulated latency reaches $D$, the known contiguous incumbent suffices. For $H_*\le1.01W$ both constrained values already equal $O$.

### 6.2 Exact results

The three middle columns count groups whose best permitted latency still exceeds $O$ at zero, one and five percent extra work. The last column is $100(\sum D/\sum O-1)$, a ratio of sums over each row. The unweighted counts and that aggregate answer different questions.

| Clock and source | Jobs | Groups | 0% | 1% | 5% | Excess |
|:-----------------|-----:|-------:|---:|---:|---:|-------:|
| End, FreeInference | 8 | 40,943 | 11,999 | 1,507 | 55 | 0.875% |
| End, Chutes | 8 | 64,477 | 9,881 | 926 | 166 | 0.611% |
| Start, FreeInference | 8 | 40,943 | 11,931 | 1,422 | 58 | 0.871% |
| Start, Chutes | 8 | 64,477 | 9,838 | 945 | 148 | 0.612% |
| End, FreeInference | 12 | 1,706 | 748 | 108 | 3 | 1.421% |
| End, Chutes | 12 | 2,687 | 715 | 96 | 15 | 1.028% |
| Start, FreeInference | 12 | 1,706 | 760 | 102 | 5 | 1.438% |
| Start, Chutes | 12 | 2,687 | 729 | 101 | 22 | 1.067% |

For the primary eight-request groups the maximum $D/O$ was 25,363/15,225 in FreeInference and 25,813/17,160 in Chutes. The theoretical supremum is $23/11$. Allowing 1% extra work reduced aggregate excess to 0.085% and 0.069% respectively. Among the 36 FreeInference and 4,499 Chutes groups passing the distinct-session overlap check, 418 initially had a penalty and 15 still had one at 1%. The narrow FreeInference subset is particularly small.

![Fraction of the initially affected eight-request groups still unable to attain minimum latency. The steps use the exact least work at minimum latency for each group. The two clocks nearly coincide.](figures/allowance.pdf)

### 6.3 A constructive test and a local failure

Start with (1), breaking equal ratios by the smallest original leaf index in each child. At each step choose three distinct ordered cuts $0\le i<j<k\le n$ and exchange adjacent segments $[i,j)$ and $[j,k)$. Only strict latency improvements respecting $100\,\mathrm{work}\le101 W$ are eligible. Choose lexicographically by latency, work and the three cuts. Stop on no improvement or after $n$ steps. This deterministic search has a direct $O(n^5)$ implementation and never reads the exact optimum. We evaluated it after the exact calculations, so these data are exploratory.

Set $U=O_{0.01}$ and let $A$ be policy latency. Over primary groups with $D>U$, count exact hits $A=U$ and compute the aggregate fraction of attainable improvement captured, $\sum(D-A)/\sum(D-U)$. The table gives hits and savings after one move and at termination. Savings here are a share of the constrained opportunity. They do not measure device speed.

| Source | Cases | Hits (1) | Hits (end) | Share (1) | Share (end) |
|:-------------|-----:|--------:|----------:|---------:|-----------:|
| FreeInference | 11,203 | 6,224 | 10,255 | 90.492% | 99.971% |
| Chutes | 9,042 | 6,085 | 9,000 | 86.124% | 99.979% |

The combined savings are 15,902,453 of 15,906,536 possible completion-block units. Repeating with arrival ordering gives 19,146 exact hits among 20,133 opportunities and 15,971,694 of 15,975,267 units. In primary twelve-request groups the corresponding exact count is 1,263 of 1,355. A small residual in the sum can conceal outright local failures.

For example, row 19,930 in the supplied FreeInference geometry file has $W=312$ and $D=1{,}372$. On zero-based positions the start order $(7,4,1,5,2,6,3,0)$ has no improving feasible exchange. Yet $(5,7,4,1,6,3,0,2)$ pays 315 and reaches the unrestricted latency 1,365. In all, 170 of the 20,245 primary opportunities admit no first improvement from the prescribed start. The test supports further study of a local rule and gives no approximation guarantee for it.

### 6.4 Independent checks and next tests

A second reader compared the complete common block sequences up to the claimed split and the first differing ID, if present, on 6,483,396 pair occurrences across both clocks. The offline replay rebuilds all 219,626 group records and the exchange statistics. The backward solver independently reproduces 160 selected groups, including extreme ratios, worst local misses and a deterministic sample. For 19 of them all 40,320 orders were checked as well.

Two questions could materially change the interpretation. First, can the upper and lower coefficients in Section 4.4 be brought together at equal heights? Second, after fixing the scheduling rule, does repeated work help under **causally available** batches on a modern engine? A prospective test should record waiting to form a batch, use distinct ready sessions, compare the same engine at the same memory cap, and report total prefill work, median and tail time to first token, and throughput. Vary the number of simultaneously retained paths. The proofs here require one, and their lower examples may disappear with a second.

## References

1. Igor Averbakh and Oded Berman (1995). [Sales-delivery man problems on treelike networks](https://doi.org/10.1002/net.3230250204). *Networks* 25. Abstract screen.
2. Ian R. Webb (1996). [Depth-First Solutions for the Deliveryman Problem on Tree-Like Networks. An Evaluation Using a Permutation Model](https://doi.org/10.1287/trsc.30.2.134). *Transportation Science* 30. Abstract screen.
3. Steve Alpern and Thomas Lidbetter (2020). [Search and Delivery Man Problems. When Are Depth-First Paths Optimal?](https://arxiv.org/abs/1910.13178) *European Journal of Operational Research* 285.
4. Lianmin Zheng et al. (2024). [SGLang. Efficient Execution of Structured Language Model Programs](https://arxiv.org/abs/2312.07104). Theorem 3.1 and its discussion.
5. Xingyu Qu, Tianhao Lin, Yiqi Li, Zhiyu Chen and Sheng Wang (2026). [HAServe. Horizon-Aware Scheduling and Memory Co-Design for Efficient LLM Serving](https://arxiv.org/abs/2605.08581). Preprint, version 2.
6. Avrim Blum, Prasad Chalasani, Don Coppersmith, Bill Pulleyblank, Prabhakar Raghavan and Madhu Sudan (1994). [The minimum latency problem](https://doi.org/10.1145/195058.195125). *STOC*.
7. Yiyu Liu, Minlan Yu and Juncheng Yang (2026). [When Fancy Eviction Fails. Rethinking Cache Replacement For LLM Prefix Reuse](https://arxiv.org/abs/2609.28870). [Prefix-block data](https://huggingface.co/datasets/harvardMadsys/2026_prefixcache/tree/ba89a343a048073dda72617bb6087910da6214d0). Trace geometry adapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
