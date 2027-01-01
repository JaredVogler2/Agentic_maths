# The latency cost of perfect prefix reuse

## Abstract

How much waiting can a serial scheduler avoid by permitting a little repeated work? We study a batch whose only reusable state is the last root-to-leaf path. Among minimum-work orders take the one with least total completion time. Its worst ratio to unrestricted minimum latency has an exact formula requiring at most three candidate integer triples. With $n$ requests this price is $(1-\sqrt{2/3})n+\sqrt{3/8}+O(1/n)$. Extremal instances need only three principal groups. If the shortest path has at least a fraction $\rho$ of the longest path and total work may exceed the minimum by a fraction $\delta$, the worst ratio has order $\min(n,\sqrt{n/\rho},1/\delta)$ for $0\le\delta\le1$, with a zero denominator interpreted as infinity. For equal heights and zero allowance the worst ratio divided by $\sqrt n$ converges to $2\sqrt[4]{3}/15\approx0.1754765$. Five groups attain this limit. A polynomial tree algorithm obtains the stated order. On 105,420 groups of eight requests from two 2026 traces, allowing 1% extra work reduces the count with a latency penalty from 21,880 to 2,433. Simple exchanges recover most of the available savings in these instances, with concrete local failures. These are offline path costs. Live serving adds queueing, hardware and memory effects.

## 1. A scheduling question shared by routing and inference

A machine finishes one job and retains its current setup. If the next job follows the same sequence of setup steps up to a branch point, only the new suffix must be built. A programmer processing prompts with a single retained prefix path faces the same abstraction. A scheduler can avoid every repeated setup by finishing one branch before moving to another. The cost is that a long tail may hold up many short jobs elsewhere.

This question has a close routing analogue. Mark the $n$ customers on the leaves of a rooted tree with positive edge lengths. A delivery vehicle starts at the root and uses shortest paths in its chosen visit order. Subtract from each travel time its upward component. Summing these downward times until each delivery gives our objective. Section 2 makes the transformation exact.

- Averbakh and Berman [1] treat tour length as the primary objective and waiting time as secondary. Webb [2] evaluates depth-first delivery routes on trees and cacti. Alpern and Lidbetter [3] study conditions for depth-first optimality. We use the classical tree structure and adjacent-interchange argument.
- Zheng et al. [4, Theorem 3.1] link offline depth-first ordering to maximal prefix reuse when the longest request fits. Qu et al. [5] study the interaction of scheduling and reclamation, including variations in latency at equal work. Their system includes features absent here.
- Geometric tours are standard in minimum latency approximation [6]. Our algorithm allocates a **hard** extra-work budget across geometric targets. It works on selected paths of a tree with zero return cost.

The results to check for priority are the exact finite supremum for the specific downward-time objective, the sharp equal-height limit, the joint order in height spread and work slack, and the constructive guarantee. Merely finding an example where minimum work delays small jobs would be insufficient. The sources ledger distinguishes full texts from abstract screens.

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

The last step maximizes the fraction at $x=\sqrt{\rho^2+2n\rho}$. Section 4.4 determines the sharp limiting coefficient at equal heights.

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

### 4.4 Equal heights and the sharp square-root coefficient

Let $R_{n,\mathrm{eq}}$ be the supremum of $D/O$ when the leaf heights are equal and positive.

**Theorem 3.** The limit and a separate finite bound are
$$
\lim_{n\to\infty}\frac{R_{n,\mathrm{eq}}}{\sqrt n}
=\frac{2\sqrt[4]{3}}{15}=0.17547653506033\ldots,
\qquad
R_{n,\mathrm{eq}}\le \frac{3}{16}\sqrt n+2n^{1/4}+\frac52.
$$

The equal-height coefficient in (6) is $1/(2\sqrt2)$, more than twice the sharp value. The theorem leaves the finite optimum at equal heights undetermined. The [equal-height supplement](HEIGHT.md) gives the full arguments. Here we explain the construction and the main obstacle in the upper bound.

**Why five groups appear.** Scale the height to one. Fix decreasing positive proportions $x_i$ summing to one and write $R=\sum i x_i$. Group $i$ has $nx_i+O(1)$ leaves. After a shared entering edge of length $n^{-3}$, give $x_i\sqrt{2Rn}+O(1)$ leaves separate tails of length $1-n^{-3}$. The others share a path of length $1-2n^{-3}$ with terminal edges of length $n^{-3}$. Round the counts to integers preserving the total. A minimum-work order must finish one group before leaving it.

The root terms in (1) alone give $D\ge n\sqrt{2Rn}(1-\sum x_i^2)/2-O(n)$. With repeated work, serve the shared paths in descending group size, then all the separate tails. The first phase contributes at most $nR+O(1)$ to total latency. The $\sqrt{2Rn}+O(1)$ separate tails contribute at most $nR+O(\sqrt n)$ including their wait through the first phase. Hence the leading coefficient is at least
$$
\frac{1-\sum_i x_i^2}{2\sqrt{2R}}.
$$
For fixed mean rank $R$, minimizing the sum of squares gives an affine sequence truncated at zero. Optimizing over $R$ gives five positive entries,
$$
x_i=\frac15+(3-i)\frac{3-\sqrt3}{15},\quad 1\le i\le5.
$$
Their mean rank is $1+2\sqrt3/3$. Substitution gives the claimed limit from below.

**Why a deeper hierarchy cannot improve it.** A late split can reduce the number of distinct branches an unrestricted tour must enter at an early cut. At equal heights it also leaves less length on which to place the work below that split. The proof keeps both effects.

Consider terminal groups listed by first visit in a tour. Give each group a height $t_i$ where its parent splits. At any horizontal cut merge adjacent groups whose parents both split later. Every remaining boundary forces a change of cut branch between first visits. Write $x_i$ for these ordered masses. Define
$$
R'=\sum_i x_i\left(i-\sum_{j<i}\min(t_j,t_{j+1})\right),\qquad
J'=1+\int_0^1\frac{(\sum_{t_i>t}x_i)^2}{(1-t)^2}\,dt.
$$
The first expression integrates the mean rank after merging. The second accounts for mass still awaiting a split. Section 2 of the supplement shows that for any such list
$$
1-\sum_i x_i^2\le 2\sqrt{\kappa R'J'},\qquad \kappa=\frac{8\sqrt3}{225}.
$$
This is sharp at the five entries above with all split heights zero.

On an arbitrary tree the fractions of leaves and work in a branch can differ. To relate them, the proof chooses a random set of splits closed under taking ancestors. The expected value of $1-\sum_i x_i^2$ then bounds $Q=2(D-n)/(nW)$ from above up to a vanishing error. A concavity argument after optimizing the spacing of the height levels lets us average the list inequality. Clipping ranks reserves a separate charge for the many small branches.

More precisely, put $\omega=W/\sqrt n$. On any sequence where $D/(O\sqrt n)$ stays bounded away from zero, Sections 3 and 4 of the supplement produce an integrated clipped rank $L\ge1$ and a work term $J\ge1$ such that
$$
Q\le 2\sqrt{\kappa L J}+o(1),\qquad O/n\ge L+\omega^2 J/2-o(1).
$$
Here $\omega$ stays bounded by (6) and the bounds leading to it. The arithmetic-geometric mean inequality now gives the upper coefficient $\sqrt{\kappa/2}$. Section 5 of the supplement gives the finite estimate by a different calculation. $\square$

## 5. Attempts to falsify the bounds

For Theorem 3, exact rational interpolation checks all 20 Bernstein coefficients in the supplement. Separate tests include 274,625 evaluations of its adjacent-pair inequality, 1,300 ordered lists, 800 exact integrations of the auxiliary maximum and 20,772 cut comparisons after pruning 480 trees. Another 900 concavity tests enumerate all consecutive partitions of small instances, using 50-digit decimal square roots. These are internal checks of the proof.

For the finite estimate a second integer calculation on a different grid of dimensions $224,320,288$, at scale $1,000,003$, gives smallest margin $349261/40000120$. Rational tests on 672 generated trees compare 4,368 cut layers, including 1,115 with pending work, with 504 subset optima. A separate recurrence optimizes the cross count at each rank cost for sizes through 128. Its 11,017,632 state transitions recover the unrestricted prices from Theorem 1.

The numerical tests have finite coverage. Further checks of Theorems 1 and 2 follow.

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

A theoretical next question is whether one can characterize the exact equal-height optimum at finite batch sizes. For the operational interpretation, does repeated work help under **causally available** batches on a modern engine after fixing the scheduling rule? A prospective test should record waiting to form a batch, use distinct ready sessions, compare the same engine at the same memory cap, and report total prefill work, median and tail time to first token, and throughput. Vary the number of simultaneously retained paths. The three-triple formula assumes one path. The next section describes the effect of relaxing this condition.

### 6.5 When a server retains multiple prefixes

Here $H$ is the maximum root-to-request path length. A finite cache can be constrained by handles, by distinct tokens, or by both. The [finite-cache supplement](CACHE.md) counts the active path in both resources and allows eviction and truncation at will. On arbitrary heights, two handles leave worst-case growth linear in $n$. A token budget of $2H$, with shared lengths counted once, changes this growth to $\Theta(\sqrt n)$. With $k$ handles, every instance through $2k$ requests has zero penalty. Equal heights extend this boundary to $3k+1$. Both boundaries are sharp.

A different transition concerns [exact optimization](HARDNESS.md). For equal-height prompts, the minimum-work objective at total token cap $H$ can be minimized in polynomial time by (1). At cap $(1+b)H$ for **any fixed positive rational** $b$, the decision problems for both optima are NP-complete even on depth-four trees. Deciding if the minimum-work penalty is strictly positive is NP-hard. There can be [exponentially many](SWITCHES.md) separate budget intervals with a penalty, although the individual gains in that construction may be tiny. The [joint-resource examples](JOINT.md) show that two individually sufficient budgets can conflict.

In the [finite-cache calculations](CACHE_TESTS.md), two handles reduce the count of affected primary groups from 21,880 to 4,263. At a token cap of $H$ archived blocks with no handle limit, 2,610 groups have a penalty. At $1.01H$ the count falls to 1,844, yet 17 previously unaffected groups acquire a penalty. These percentages concern memory, distinct from the one-percent **work** experiment. All primary groups reach the unlimited first-use optimum at $1.5H$. The trace geometry gives no device-level speed claim.

## References

1. Igor Averbakh and Oded Berman (1995). [Sales-delivery man problems on treelike networks](https://doi.org/10.1002/net.3230250204). *Networks* 25. Abstract screen.
2. Ian R. Webb (1996). [Depth-First Solutions for the Deliveryman Problem on Tree-Like Networks. An Evaluation Using a Permutation Model](https://doi.org/10.1287/trsc.30.2.134). *Transportation Science* 30. Abstract screen.
3. Steve Alpern and Thomas Lidbetter (2020). [Search and Delivery Man Problems. When Are Depth-First Paths Optimal?](https://arxiv.org/abs/1910.13178) *European Journal of Operational Research* 285.
4. Lianmin Zheng et al. (2024). [SGLang. Efficient Execution of Structured Language Model Programs](https://arxiv.org/abs/2312.07104). Theorem 3.1 and its discussion.
5. Xingyu Qu, Tianhao Lin, Yiqi Li, Zhiyu Chen and Sheng Wang (2026). [HAServe. Horizon-Aware Scheduling and Memory Co-Design for Efficient LLM Serving](https://arxiv.org/abs/2605.08581). Preprint, version 2.
6. Avrim Blum, Prasad Chalasani, Don Coppersmith, Bill Pulleyblank, Prabhakar Raghavan and Madhu Sudan (1994). [The minimum latency problem](https://doi.org/10.1145/195058.195125). *STOC*.
7. Yiyu Liu, Minlan Yu and Juncheng Yang (2026). [When Fancy Eviction Fails. Rethinking Cache Replacement For LLM Prefix Reuse](https://arxiv.org/abs/2609.28870). [Prefix-block data](https://huggingface.co/datasets/harvardMadsys/2026_prefixcache/tree/ba89a343a048073dda72617bb6087910da6214d0). Trace geometry adapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
