# The cost of fixing an inspection order in trees and monotone formulas

## Abstract

How much can an inspector save by adapting the next test to previous results? An adaptive plan may choose any test. A fixed plan must follow a permutation without skipping until the answer is certified. For read-once AND/OR formulas with $n$ independent tests of unit cost, the worst ratio of optimal fixed to optimal adaptive cost is $\Theta(n/\log^2 n)$. The upper bound admits arbitrary alternation, arity and pass probabilities strictly between zero and one. We divide tests into disjoint groups and estimate the cost of finding a single missing certificate by separating ranges of the number of groups that can complete it. A binary branching system of independent fair tests attains the lower bound in order. A separate analysis of fixed orders gives an approximation scheme for read-once formulas and symmetric functions with unequal prices, and strong NP-completeness for exact symmetric evaluation even when test probabilities and costs are nearly equal. Allowing shared components changes the answer. For monotone disjunctive normal form with fair unit-cost tests we prove a sharp worst-case factor $\Theta(n/\log n)$ using $n^{1+o(1)}$ positive terms. For a budget of $n$ terms the sharp factor falls to $\Theta(n\log\log n/\log^{3/2}n)$. We give the joint order for every term budget and also consider a limit on total literal occurrences. With at most $M$ terms and arbitrarily many variables, the worst factor is $\Theta(M(\log\log M)^2/(\log M)^{3/2})$. Separate comparisons for parallel production lines give sharp orders for unequal line lengths and for heterogeneous test costs.

## The inspection question

Consider a process with alternative downstream branches. An inspector may test any component, including one whose upstream components have yet to be checked. A route works if every test along it passes. A system works if any route works. The inspector may stop only when every completion of the unobserved outcomes gives the same answer.

A fixed inspection sheet specifies a permutation. The inspector pays for every test in the prefix up to certification. In particular, a failure does **not** allow deletion of subsequent tests from the sheet. This distinction matters operationally. A prescribed priority list with permission to discard irrelevant work can be much more powerful. The calculations concern exact decisions, independent test outcomes and per-test costs. They do not model simultaneous batch costs, noisy readings or the expense of walking to a component.

Write $A$ for the minimum expected cost of a fully adaptive strategy and $F$ for the minimum expected cost among fixed sheets. Randomization over fixed sheets cannot improve their minimum. The adaptivity gap is the worst ratio $F/A$ over the stated class of systems. Unless specified otherwise, all logarithms are base two.

### Relation to prior work

Hellerstein, Kletenik, Liu and Witter [1] study these same strategy classes for stochastic Boolean function evaluation. Their Theorem 6 gives a near-linear lower bound on a binary tree with pass probabilities slightly above one half. In Section 5 they conjecture a similar or better lower bound for independent fair bits. The 2025 review by Ünlüyurt [2] describes the read-once and disjunctive normal form bounds. A read-once formula has one occurrence of each variable in an AND/OR expression. Our route test is read-once, since at each node it takes the OR over children of the edge test AND the expression below the child.

The main contribution proposed here is a fair-bit construction with an explicit $n/\log^2 n$ lower bound, together with a matching upper bound for every rooted path tree with independent, possibly nonidentical edge probabilities. The construction changes the last several generations of branching. It still uses independent fair tests throughout. This supplies the kind of uniform-distribution example sought in [1]. Theorem 1d extends the matching upper bound to every read-once AND/OR formula under the independent unit-cost assumptions. Its proof is self-contained apart from the lower construction.

A second question in [1, Section 5] concerns monotone disjunctive normal form (DNF), where the same control can appear on many routes. Theorem 3 below obtains the order of their general DNF bound while using only positive literals. The construction allows subpolynomial overhead in the number of terms. Its proof uses random overlapping test groups to make every short fixed prefix miss a whole row of tests on a positive fraction of control states. Theorem 4 determines how many terms are necessary and sufficient for the full gap. Theorem 4a covers fewer terms than variables. Both upper bounds look at which tests a short adaptive decision can locate after a small change in the pass probabilities.

The first upper bound uses the established connection between percolation and effective resistance [3,4]. We give a finite argument to make the constants checkable. Theorem 1c handles unrestricted branching and probabilities on path trees. Theorem 1d uses a different argument for general formulas and can be read directly after the binary example. An intermediate argument in Theorem 1b removes the branching limit by charging for compulsory tests on a separate comparison event. A separate section uses the classical optimal adaptive ordering of parallel series systems [1,5] to bound fixed orders. It removes an equal-length restriction in one upper bound and gives matching order for fair bits with arbitrary test costs. These are proposed mathematical findings for independent verification. The search for overlapping results is necessarily incomplete.

## A sharp bound on branching systems

**Theorem 1.** Fix an integer $B\ge2$. Consider all finite rooted trees with $n\ge1$ edges, outdegree at most $B$, one independent unit-cost test per edge, and edge pass probabilities $p_e$ such that
$$
0<p_e\le1/2,\qquad
\sum_{e\ \text{out of}\ v}p_e\le1\quad\text{for every vertex }v . \tag{1}
$$
The worst ratio $F/A$ is $\Theta_B(n/\log^2 n)$ as $n$ grows. The lower bound already holds for binary trees with all $p_e=1/2$. The upper bound uses a fixed breadth-first prefix, followed by an arbitrary order of the remaining edges.

The conditions allow uneven branch lengths and arbitrary heterogeneity subject to (1). They hold for every binary tree with independent fair edges. Unary nodes are allowed.

### A tree with a rare, uniquely located decisive test

Choose an integer $d\ge1$, then set
$$
r=\lceil\log(4d)\rceil,\qquad
N=2^{d+r},\qquad \lambda=2^{-r}.
$$
Start with a complete binary tree of $d$ levels, each edge a fair test. Continue for $r$ binary generations, replacing each new branch by a chain of two independent fair tests. Append one final fair edge to each of the resulting $N$ terminal parents. All bits are independent. There are
$$
n_d=(2^{d+1}-2)+2\sum_{j=1}^r 2^{d+j}+N
=5N-2^{d+1}-2
$$
tests. In the top part a reached vertex has a binomial number of reached children with parameters $(2,1/2)$. In the lower part, counting the two-test chains as branches, the parameters are $(2,1/4)$. The per-test probabilities remain one half.

![One outcome for $d=1$, $r=2$ and 34 independent fair tests. An adaptive inspection finds six passes and three failures before the last decisive test. All other terminal routes have already failed. A fixed sheet must pay through the position of the decisive test.](figures/branch.pdf)

Let $Z$ count reached terminal parents, before any final edges. Let $m$ and $b$ denote the mean and second factorial moment of the current count. For independent offspring $\operatorname{Bin}(2,p)$ they update as
$$
m'=2pm,\qquad b'=4p^2 b+2p^2 m .
$$
Starting with $(1,0)$ gives $(1,d/2)$ through the top part and
$$
\mathbb E Z=\lambda,\qquad
\mathbb E[Z(Z-1)]=\lambda^2d/2+\lambda(1-\lambda)/2 .
$$
As $1/(8d)<\lambda\le1/(4d)$,
$$
\Pr(Z=1)\ge\mathbb E Z-\mathbb E[Z(Z-1)]\ge3\lambda/8>3/(64d). \tag{2}
$$
This is the purpose of the two-test branches. They reduce the second factorial moment enough to retain a single reachable terminal parent with probability of order $1/d$.

On $Z=1$ the unique reached terminal parent is uniform among the $N$ choices by symmetry. Its last edge alone determines the system outcome once the upstream tests are specified. Every correct sheet must reach that edge, since changing that bit alone changes the answer. For any sheet the mean position of these $N$ distinct tests is at least $(N+1)/2$. Therefore
$$
F\ge \tfrac12(N+1)\{\lambda-\lambda^2d/2-\lambda(1-\lambda)/2\}.
\tag{3}
$$

An adaptive procedure tests only branches whose parents have been reached, stopping a chain on its first failure. Exploring all reachable branches bounds the cost even if one could stop earlier. At each top level the expected number of reached parents is one. In the lower part the mean is halved each generation, and two branches together require three tests in expectation at a reached parent. Final edges cost at most $\lambda$ in expectation. Thus
$$
A\le 2d+3\sum_{j=0}^{r-1}2^{-j}+\lambda=2d+6-5\lambda .\tag{4}
$$

The following figures are analytical bounds. The lower bounds on costs and ratios are rounded down, and the upper bounds on costs are rounded up.

| $d$ | $r$ | Tests | Lower bound on $F$ | Upper bound on $A$ | Lower bound on $F/A$ |
|---:|---:|---:|---:|---:|---:|
| 8 | 5 | 40,446 | 50 | 21.85 | 2.28 |
| 12 | 6 | 1,302,526 | 848 | 29.93 | 28.34 |
| 16 | 6 | 20,840,446 | 12,544 | 37.93 | 330.78 |
| 20 | 7 | 668,991,486 | 223,232 | 45.97 | 4,856.99 |

For every large $n$, take the largest $d$ with $n_d\le n$ and lengthen one final edge into a chain with the extra tests. On $Z=1$ at least one bit of the corresponding final group must be tested. The first positions of these groups are distinct, so (3) still applies. The adaptive cost of testing even the longer group is at most two in conditional expectation. Thus $A\le 2d+8$. Since $r$ increases by at most one when $d$ increases by one, $n<n_{d+1}<20N$. This gives $F/A=\Omega(n/\log^2 n)$ for every sufficiently large $n$.

## An upper bound from an inspection prefix

We first work on a tree pruned to a common depth $t$, so each vertex above that depth has a descendant at depth $t$. Write $Z_j$ for the number of reached vertices at depth $j$, $m_j=\mathbb E Z_j$, and $s=\Pr(Z_t>0)$. The next estimate does not assume that all edges at a level have the same probability.

### Survival estimate

Under (1),
$$
s\le\frac4{t^2}\sum_{j=1}^t m_j\le\frac4t .\tag{5}
$$
For a short proof, send a nonnegative unit flow from the root to level $t$, splitting flow at interior vertices. Let $r_v$ be the probability of reaching vertex $v$. Let $R$ be the minimum over such flows of
$$
\sum_{e=(w,v)} (1-p_e)\frac{\theta_e^2}{r_v}.
$$
Cauchy–Schwarz at each level gives $R\ge\frac12\sum_{j=1}^t 1/m_j$. To see the classical finite-tree capacity bound $s\le2/(1+R)$ [3,4], define $R_v,s_v$ analogously in the subtree starting at $v$ with reach probabilities relative to $v$. At level $t$ these are zero and one respectively. Minimization over how to split the unit flow gives
$$
\frac1{R_v}=\sum_{e=(v,w)}\frac{p_e}{1-p_e+R_w}.
$$
Indeed putting flow $x$ through a child costs $x^2(1-p_e+R_w)/p_e$ in that branch. Set $g(x)=x/(2-x)$. Inductively $R_w\le2/s_w-1$, so each term on the right is at least $g(p_e s_w)$. Since
$$
g(x+y-xy)=\frac{g(x)+g(y)}{1+g(x)g(y)}\le g(x)+g(y)
$$
and the child branches are independent, $1/R_v\ge g(s_v)$. This proves the bound at the root. A second application of Cauchy–Schwarz to the $m_j$ proves the first part of (5). The sum constraint in (1) makes $m_j$ nonincreasing from $m_0=1$, giving the second part.

### Conditioning away the shallow routes

Return to an arbitrary tree. Test all edges through depth $t$, or stop on certification. If the tree has height below $t$, this determines the outcome. Otherwise let $H$ be the event that no leaf of depth strictly below $t$ has a passing path. Prune to the paths that reach level $t$ in the underlying tree, irrespective of realized outcomes, cutting those paths at that level.

Under $H$ the reached part of this pruned tree has the law of an independent percolation with modified probabilities. To verify this, let $q_v$ be the probability, given $v$ is reached, of no successful shallow continuation below it. Set $q_v=1$ at depth $t$ and zero at any shallower leaf. At internal vertices,
$$
q_v=\prod_{e=(v,w)}(1-p_e+p_e q_w).
$$
For a retained child of a reached vertex the conditional pass probability is
$$
p'_e=\frac{p_e q_w}{1-p_e+p_e q_w}\le p_e .\tag{6}
$$
The conditioning factors over child branches. Upon passing an edge its subtree is conditioned by its own shallow-failure event. This proves the assertion recursively for the reached cluster. No assertion of full independence of all hidden bits under $H$ is needed. On retained edges $p'_e>0$ since the original probabilities are strictly below one and retained children are not shallow leaves. Thus (1) and (5) still apply. In the rest of this proof $m_i,s$ refer to this conditional cluster.

### Compulsory failures

If no depth-$t$ vertex is reached under $H$, the whole system fails. In the pruned tree consider the failed outgoing edges of reached vertices. Each owns a disjoint continuation to some leaf in the original tree. On that root-to-leaf route all edges before the failed edge pass. Any correct failure certificate must identify a failure on or below the edge. Otherwise all untested bits there could pass. Thus every adaptive policy must pay for at least one failure in each such disjoint set. Counting the outgoing edges of reached vertices minus the number of reached nonroot vertices gives the compulsory count
$$
1+\sum_{v\ \text{reached}}(\deg(v)-1) \tag{7}
$$
on the stated failure event, where degree means outdegree in the pruned tree.

Assume $t\ge32$ and let $j=\lfloor t/16\rfloor+1$. For each $i<j$ and any specific vertex $v$ at level $i$, conditional on it being reached the expected number of reached vertices at that level is at most $1+i$. Every other reached vertex diverges from the path to $v$ at one ancestor. At each of the $i$ ancestors, the other child branches have total expected initial successes at most one, with no growth in expected count thereafter. Independence in the cluster representation justifies this argument after conditioning on the path to $v$.

Given the cluster through level $i$, each reached vertex can continue to level $t$ with probability at most $4/(t-i)$ by (5). A union bound shows that, conditional on reaching $v$, the probability of any depth-$t$ path is at most $4(1+i)/(t-i)\le 2/5$. Write $b_i$ for the expected sum of $\deg(v)-1$ over reached vertices at depth $i$, conditional on $H$. Applying the weaker failure bound $1/2$ to each summand and the root in (7) gives
$$
A\ge\frac{\Pr(H)}{2}\left(1+\sum_{i=0}^{j-1} b_i\right). \tag{8}
$$

Every retained edge passes with probability at most $1/2$, so $2m_{i+1}\le m_i+b_i$. Sum over $i<j$ to obtain $\sum_{i=1}^j m_i\le1+\sum_{i=0}^{j-1}b_i$. The $m_i$ are nonincreasing, so their sum through $t$ is at most 16 times their sum through $j$. Combining (5) and (8),
$$
\Pr(H)s\le 128 A/t^2 . \tag{9}
$$
The sheet can still be unresolved after the prefix only if $H$ holds and level $t$ was reached. This proves
$$
F\le\frac{B^{t+1}}{B-1}+\frac{128n A}{t^2}.
$$
Take $t=\lfloor(\log_B n)/2\rfloor$. For sufficiently large $n$ the first term is at most $2\sqrt n$. Since $A\ge1$, the upper half of Theorem 1 follows. The displayed constants favor an elementary proof and can give loose estimates at moderate sizes.

## Extension to arbitrary outdegree

**Theorem 1b.** There is an absolute constant $C$ such that every rooted inspection tree on $n\ge2$ edges with independent unit-cost tests satisfying
$$
0<p_e\le 1/2,\qquad \sum_{e\ \text{out of}\ v}p_e\le 1
$$
satisfies $F/A\le C n/\log^2 n$. There is no maximum degree parameter. Together with the fair binary lower bound this gives the sharp worst order throughout this class. Logarithms of probabilities and tree sizes below have base two.

The proof allows a very unlikely edge to account for many units of depth. A complication is that conditioning on system failure can strongly reduce the number of reached vertices, precisely where we hope to count mandatory tests. We account for that reduction in the induction.

### The fixed prefix

Set $L=\lfloor(\log n)/2\rfloor$ and assume $n\ge4$. Traverse the underlying tree without using outcomes. Stop a branch at its first vertex $v$ with either of these properties, in the order listed.

1. The product of edge pass probabilities from the root to $v$ is at most $2^{-L}$. Call $v$ rare.
2. Its outdegree exceeds $L^9$. Call $v$ large.

The fixed sheet starts with every outgoing edge of each vertex visited before these stops. It tests edges into stops, omitting their outgoing edges from this first block. The order within this block is immaterial. The root has reach probability one, and the sum of reach probabilities at each depth is at most one. Every expanded vertex is at depth less than $L$ and has reach probability above $2^{-L}$. Thus this block has size at most $2^L L^{10}$.

Let $H$ denote the event that no root-to-leaf path ending without a stop passes. Equivalently we forbid success at the ordinary leaves of the truncated tree, treating a rare original leaf as a stop. Prune to paths leading to stops. If there are no stops, the prefix suffices. Otherwise, conditional on $H$, the reached part of this pruned tree has the independent branching description (6), with the boundary value one at stops and zero at ordinary leaves. Use $p_i$ below for these modified probabilities. They are positive and no greater than their original values. Outgoing edges of large stops have their original independent law.

### A comparison event and a necessary cost

Consider the following auxiliary notion of success conditional on $H$. At a reached rare stop declare success. At a reached large stop declare success if at least one outgoing edge passes or an independent auxiliary fair coin passes. Success above the stops means some reached stop succeeds. This is a coupling for the proof. The sheet does not inspect the coins. If the prefix is unresolved, some stop is reached, so the probability of remaining unresolved is at most $2\Pr(H)s$, where $s$ is the conditional probability of auxiliary success.

On auxiliary failure the original system fails. Count failed edges from reached vertices in the pruned tree, including all outgoing edges of every reached large stop. Each owns a disjoint continuation to an original leaf and its preceding path passes. Every valid failure certificate must contain some failed test on or below each of these edges. This count therefore lower bounds the number of tests, even for a policy allowed to inspect edges in arbitrary order.

For a subtree entered at $v$ write $s_v$ for its auxiliary success probability and $K_v$ for the expectation of this failed-edge count times the indicator of auxiliary failure in that subtree, starting from $v$. Thus $A\ge\Pr(H)K_{\mathrm{root}}$. At a rare stop $s_v=1$ and $K_v=0$. At a large stop of degree $d$ we have $K_v\ge d/8$, since the probability all its outgoing edges fail is at least $1/4$. Indeed $\log(1-p)\ge-2p$ on $[0,1/2]$ by concavity.

At a regular vertex write $d$ for its number of retained children, $s_i$ for their success probabilities and
$$
q=1-s_v=\prod_i(1-p_i s_i)\ge 1/4,\qquad
w_i=\frac{q p_i}{1-p_i s_i}.
$$
On failure the chance of a failed edge $i$ is $(1-p_i)/(1-p_i s_i)\ge1/2$. Summing contributions and using independence of different branches gives
$$
K_v=q\sum_i \frac{1-p_i}{1-p_i s_i}+\sum_i w_i K_i
\ \ge\ d/8+\sum_i w_i K_i. \tag{10}
$$
Here $w_i$ includes passage of edge $i$ and failure of every other branch. Failure within the selected child is already counted in $K_i$.

### An inequality for the conditional branches

Put $h(x)=x/(1-x/2)$, $h=h(s_v)$ and $h_i=h(s_i)$ when working at a regular vertex. Thus $0\le h\le6/5$ and $0\le h_i\le2$. We use
$$
\sum_i w_i h_i\ge h-h^2,\qquad
\sum_i w_i h_i^8\ge h^8+\frac{h^9}{8}+\frac1{16}\sum_i w_i h_i^9. \tag{11}
$$

To verify (11), the identity $h(x+y-xy)=(h(x)+h(y))/(1+h(x)h(y)/4)$ gives, with $\mu=\sum_i p_i h_i$,
$$
h\le\sum_i h(p_i s_i)
=\sum_i\frac{p_i h_i}{1+(1-p_i)h_i/2}
\le\frac{\mu}{1+\mu/4}.
$$
The last step uses concavity with weights $p_i$ and the remaining mass at zero. Thus $\mu\ge h/(1-h/4)$ and $\sum_i w_i h_i\ge q\mu\ge h-h^2$. For the second claim, $\phi(x)=x^8(1-x/16)$ is convex, nonnegative and increasing on $[0,2]$. Jensen's inequality yields
$$
\sum_i w_i\phi(h_i)\ \ge\ q\phi(\mu)\ \ge\
q\left(\frac h{1-h/4}\right)^8
\left(1-\frac h{16(1-h/4)}\right).
$$
Since $q=(1-h/2)/(1+h/2)$, the derivative of $-\ln q$ with respect to $h$ is at most $25/16$ on $[0,6/5]$. The inverse eighth power factor is at least $\exp(2h)$, while the final parenthesis is at least $1-h/8\ge\exp(-h/4)$. The display is at least $h^8\exp(3h/16)\ge h^8(1+h/8)$, proving (11).

### Induction on the remaining tree

Assign remaining length $\ell=L$ at the root. If a vertex has length $\ell$, its child $i$ gets $\ell_i=(\ell-x_i)^+$, where $x_i=\log(1/p_i)\ge1$. Since conditioning can only reduce pass probabilities, every rare stop has remaining length zero. Define
$$
V_\ell(h)=\ell^2 h+\ell^9 h^8 .
$$
We claim $V_\ell(h(s_v))\le C_0 K_v$ with an absolute constant $C_0$. At a rare stop both sides vanish. At a large stop $V_\ell(h(s_v))\le 258 L^9\le258 d\le2064 K_v$.

At a regular vertex, use $\ell^j-\ell_i^j\le j x_i\ell^{j-1}$ for $j=2,9$ and then (11). With $u=\ell h$ and $u_i=\ell h_i$ we have
$$
\begin{aligned}
\sum_i w_i V_{\ell_i}(h_i)-V_\ell(h)
&\ge u^9/8-u^2\\
&\quad+\sum_i w_i\left(u_i^9/16-2x_i u_i-9x_i u_i^8\right).
\end{aligned}
$$
The first line is bounded below by a negative absolute constant. Each parenthesis is at least $-C_1 x_i^9$ by setting $u_i=x_i y$ and using $x_i\ge1$ and $\inf_{y\ge0}(y^9/16-2y-9y^8)>-\infty$. Since $w_i\le p_i$ and $\sup_{x\ge1}2^{-x}x^9<\infty$, the whole expression is at least $-C_2 d$ for an absolute constant $C_2$. Taking $C_0\ge\max(2064,8 C_2)$ proves the induction by (10).

At the root, $L^2 s\le V_L(h(s))\le C_0K_{\mathrm{root}}$. Completing the fixed sheet arbitrarily after the prefix therefore gives
$$
F\le 2^L L^{10}+ 2 C_0 n A/L^2 .
$$
Since $A\ge1$ and $2^L L^{10}=o(n/\log^2 n)$, this proves the upper bound. The powers eight and nine simplify the induction, and the resulting constants are not intended as operational estimates.

This theorem treats unbounded numbers of children under a local constraint on their expected number of passes. With fair tests the local constraint itself forces degree at most two. The repeated use of a component on different routes in a general monotone DNF requires a separate analysis.


## Arbitrary independent pass probabilities

**Theorem 1c.** The worst fixed-to-adaptive ratio on $n$-edge rooted trees, with independent tests at unit cost and arbitrary probabilities in $(0,1)$, is $\Theta(n/\log^2 n)$. Both constants are absolute.

The lower bound is the fair binary example of Theorem 1. This result removes both the degree and the expected branching restrictions in the preceding upper bounds. These more limited arguments illustrate why a proof based solely on reaching a specified generation becomes difficult. With many passing children, the probability of reaching that generation can stay high even when it is easy to find a successful route.

The [complete proof](FREE.md) uses a sheet with two short lists followed by a random order of blocks. It treats two reasons to keep testing separately.

- On failure, contract nearly certain edges for a comparison. The probability of altering the decision is controlled by the original adaptive policy's chance of actually seeing a failure there. Weight each remaining failed cluster by $(m/(m+1))^B$ where $B$ counts failed edges at its boundary and $m$ is of order $\log^2 n$. This law preserves independent branching on reached vertices. The finite resistance bound applied with logarithmic edge lengths now controls the probability that a short list misses a necessary edge.
- On success the issue is the number of usable routes. The second list exposes a tree down to a cut defined by the probabilities of successful continuations, with a depth limit. Each remaining branch at the cut is one block. If $K>0$ such blocks can certify success and the prefix is still unresolved, the mean remaining cost over block permutations is at most $n/K$.

For an edge $e$, let $Q_e$ mean all strict ancestors passed and an optimal adaptive policy touched its branch. The first touch is decided outside. Failed edges with $Q_e$ are incomparable and charge disjoint sets of paid tests. Thus
$$
 \sum_e (1-p_e)\Pr(Q_e)\le A.
$$
Choose a path certified by the adaptive policy. Write $D$ for the sum of $\ln(1/p_e)$ to the cut along this path. In the truncated tree also count successful leaves inside the list as terminals in $K$. The exponential estimate in (S2) of the proof applies simultaneously to all successful paths and implies
$$
 \mathbb E[D^2/K\,;\ K>0]\le 32\exp(1/4)A.
$$
A further bound controls the cost of distinguishing among siblings. The combined estimates bound the expected cost after the lists by $O(n A/\log^2 n)$, including the probability of needing the remaining tests. The full sheet is selected without observing outcomes. The proof gives a worst-case order, with no claim that this rule has good constants for modest instances.

## All read-once AND/OR formulas

**Theorem 1d.** For read-once AND/OR formulas on $n\ge2$ independent tests of unit cost, each passing with probability strictly between zero and one, the worst $F/A$ is $\Theta(n/\log^2 n)$ with absolute constants. Requiring every probability to be exactly one half gives the same sharp order.

The binary example in Theorem 1 gives the lower bound. A negated literal, if allowed, can be replaced by a new bit with complementary pass probability because the variable occurs just once. De Morgan's rules move negations to the leaves. Thus it suffices to study monotone expressions.

### Why both gates matter

The [read-once proof](FULL.md) applies even when a formula alternates repeatedly between AND and OR and no path interpretation is available. Here is its organizing idea. Partition the formula into groups of at most $2\lceil n^{19/20}\rceil$ tests. Each group has either no input from below or a single bit on which its output may depend. At each of several geometrically spaced budgets, expose fixed subsets in all groups. Compare them with the requirements of a certificate found by an adaptive strategy. Two or more missing requirements are charged to the smaller formulas by induction. The factor of two pays for the difference in logarithms between the original and smaller formulas.

When one requirement is missing, that group alone could finish the certificate. There can be other groups that would also finish the decision. Count them. At an OR, a single group's success can propagate when no other branch has certified truth. At an AND, it needs the other branch already certified true. These different rules give a recursion for the number of ways to finish. We use the count in each child to group the links of a selected proof path into ranges $[k,2k)$ for powers of two $k$. Within a range the path can follow only one large child. The second moment bound (11) in the supplement is uniform in $k$. A binary counterexample there shows why combining the ranges before taking second moments fails.

This yields fixed subsets that cover the adaptive strategy's true certificates in the aggregate, allowing abstention and an additional input that may be specified after testing. Complementation gives the analogous schedules for false certificates. Concatenating the lists for both outcomes at every scale, removing duplicate tests and appending any remainder produces a fixed permutation.

## How hard is it to print the sheet?

What can one compute if adaptation is unavailable? Two questions posed in [6, Section 5] concern symmetric rules. Such a rule accepts specified counts of successes. The costs and probabilities need not be symmetric. The questions concern a polynomial-time approximation scheme with unequal prices and the complexity of computing the exact optimum. Here are our proposed answers. They concern the fixed-order benchmark $F$.

**Theorem 1e.** For each fixed $\epsilon>0$ there is a deterministic polynomial-time procedure producing an order with expected cost at most $(1+\epsilon)F$ for any symmetric rule or read-once AND/OR formula. Prices can be arbitrary positive rationals and probabilities arbitrary rationals strictly between zero and one. Costs are encoded in binary. This result includes binary trees of Boolean gates applied to disjoint count modules. Each module uses a bounded number of types, with an arbitrary function of their success counts.

The [approximation proof](SCHEME.md) restarts a partial order at selected multiples of the cost scale, following [6,8]. The challenge is the number of price classes in a window. A swap argument shows that an optimum for a small number of deadlines can be encoded using two ends of each probability list. Rounding the endpoints outwards and bounding the *total* description length avoids guessing a position among $n$ choices separately for each of order $\log n$ classes. The algorithm involves large polynomials.

**Theorem 1f.** The decision version of exact optimization for fixed orders is NP-complete even when there are $2m+1$ independent tests, integer costs, and the symmetric rule accepts exactly the success counts $1,\ldots,m+2$. The [reduction](HARD.md) uses strictly interior rational probabilities. After $m$ tests only one observed success can certify the answer. The probability of that event, together with the prices, encodes a squared distance to an integer target. The reduction does not settle the complexity of a single threshold.

**Proposition 1g.** On unit-cost read-once AND/OR formulas a [simpler construction](ORDER.md) achieves expected cost at most $e F$ with $O(n^6)$ arithmetic operations. It combines the certificate recursions in [7] with geometrically spaced bids and a shortest path through the available budgets. It supplies an explicit algorithm of the sharp worst order relative to the adaptive benchmark by Theorem 1d. We do not claim that $e$ is sharp.

**Theorem 1h.** The decision in Theorem 1f is [strongly NP-complete](STRONG.md) for central intervals $a,\ldots,n-a$ even when $|2p_i-1|\le1/n$ and the largest price is at most $1+1/n$ times the smallest. Here the probability denominator is common and at most $2n^2$. Both integer costs and the budget are polynomially bounded. A reduction through a signed sequencing objective uses a price adjustment to cancel certain second-order terms in the uncertainty probability. A fully polynomial approximation scheme would imply $\mathrm P=\mathrm{NP}$. This leaves equal prices and single thresholds open here. [Checks on 814 orders](scripts/strong.py) condition on the exact job counts without using the expansion that proves the gap.

The [finite checks](scripts/scheme.py) compare 588,256 labeled assignments and test probability ties separately. The [exact test](scripts/exact_interval.py) uses a subset recursion to optimize all positions in 351 instances, checking 19,750 initial sets excluding the special test. Independent [unit-cost checks](scripts/order.py) verify the simpler construction against 5,034 exact optima. These tests check the implementations and specific inequalities. The polynomial bounds and hardness claim rest on the proofs.

The [independent checks](CHALLENGE.md) separate the time and price calculations from the proof about probability rounding. A short [applications note](COUPONS.md) studies a different problem posed by Brody et al. [9, Section 6]. In finite coupon collection we give a reduction from computing the permanent of a binary matrix to selecting the last die of an optimal order. Its approximation result uses the same method as Theorem 1e for a fixed number of colors. For a variable number of colors the [weighted approximation](WEIGHTED.md) gives a deterministic factor of 11 for ordinary finite collection with positive prices. [A separate reduction](DUPLICATES.md) still forces the last die to encode a counting problem when all input probabilities are arbitrarily close to uniform. The [early stopping analysis](EARLY.md) treats a first duplicate and, with full support, early impossibility. These applications can be read separately.

## Comparison with disjoint parallel lines

Suppose instead there are independent lines in parallel. Each line works only if all its tests pass. No test belongs to two lines. Equivalently the system is a read-once disjunctive normal form (DNF), an OR of disjoint AND terms. There is no bound on the number of lines. This comparison distinguishes the effect of a large number of alternatives from the repeated branching used in Theorem 1.

**Theorem 2.** For $n$ tests with arbitrary line lengths the following worst-case orders hold.

| Costs | Pass probabilities | Worst $F/A$ |
|---|---|---:|
| Unit | Arbitrary in $(0,1)$ | $\Theta(\sqrt n)$ |
| Arbitrary positive | All $1/2$ | $\Theta(n/\log n)$ |

The first upper bound in [1, Theorem 3] concerns equal lengths. Their Theorem 4 gives the corresponding square-root lower example. The second line sharpens the near-linear lower-bound scale reported in [1, Theorem 5] and gives a matching upper bound.

### The adaptive reference order

For test $j$ with cost $c_j$ and pass probability $p_j$, order each line by increasing $c_j/(1-p_j)$. Let $C_i$ be the expected cost of evaluating line $i$ until its first failure or last pass and $P_i$ its success probability. Order lines by increasing $C_i/P_i$ and finish each started line before moving on. This is the established adaptive optimum for these systems [1,5].

For clarity, induction on the remaining test count explains why interleaving cannot help. After the first test, an optimal continuation on failure discards that line and evaluates the others in their ranked order. On a pass, the residual line is inserted somewhere in that same ranked order by induction. A completed successful line is treated as an immediate stop. Ties among the other lines can be resolved identically in both branches. Delay the first test until the insertion point. The same prefix of other lines precedes that point on either branch, so this delay only saves cost when one of them succeeds. It yields a policy that evaluates whole lines. The two ranking rules now follow by adjacent exchanges. Within a line compare $c_i+p_i c_j$ with $c_j+p_j c_i$. Between lines compare $C_i+(1-P_i)C_j$ with $C_j+(1-P_j)C_i$.

### Unit costs and unequal lengths

Number a test by its adaptive line rank $i$ and its position $j$ within that line, both starting at one. Take a fixed sheet ordered by $i+j-1$, breaking ties arbitrarily. If the adaptive policy pays $T$ on an input, every test it used satisfies $i+j-1\le T$. Hence the sheet has a certificate after at most $\min(n,T(T+1)/2)$ tests. Dividing by $T$ and taking the intersection of $n/T$ and $(T+1)/2$ yields the pathwise factor
$$
\frac{\sqrt{8n+1}+1}{4}.
$$

For the lower order, use the rare first-test mechanism of [1]. Take $m$ lines each with one gate passing with probability $1/m$ followed by $m$ tests each passing with probability $1-m^{-3}$. The adaptive policy that tests a gate before its line costs at most $2m$ in expectation. With probability bounded below by a positive constant exactly one gate passes and its whole suffix passes. The index of this line is uniform. Every bit of that line must be tested, as changing any one changes the answer. The mean position of the last suffix tests of the $m$ lines in any sheet is at least $m(m+1)/2$, because completing $j$ suffixes requires at least $jm$ tests. This yields $\Omega(\sqrt n)$. For intermediate sizes take the largest $m$ with $m(m+1)\le n$ and lengthen one line with the extra high-probability tests. Restrict the event to the successful gate belonging to an unchanged line. Its probability stays bounded away from zero and the same argument uses $m-1$ lines.

### Arbitrary prices and fair bits

Choose $k=\max(2,\lfloor(\log n)/2\rfloor)$ and call a line long if it contains at least $k$ tests. There are $m\le n/k$ such lines. Concatenate the short lines in adaptive rank order, retaining their within-line order. Give each short test a key equal to its cumulative cost in this concatenation divided by $2^k$. Give each long test a key equal to its cumulative cost within its own line. Sort all tests together by increasing key to obtain a single sheet.

For a given input, let $T$ be the adaptive cost and $S$ the full cost of the short lines the adaptive procedure starts, including all tests it would skip after a failure. All used long tests have key at most $T$. The used short tests have key at most $S/2^k$. The total cost of all tests with key at most $z$ is bounded by $(m+2^k)z$, summing the cumulative costs within each long line and within the short concatenation. Therefore
$$
F\le (m+2^k)\mathbb E\max(T,S/2^k).
$$
Conditional on starting a short line, each test is reached with probability at least $2^{-(k-1)}$ because the line is independent of earlier ones. Thus $\mathbb E S\le 2^{k-1} A$. The preceding estimate gives $F\le\frac32(m+2^k)A=O(n/\log n)A$.

For the reverse bound let $m$ lines each have $\ell=\lceil\log m\rceil$ fair tests costing $m^{-3}$ followed by one fair test costing one. Check all cheap prefixes, then the surviving expensive tests as needed. The expected cost is at most $m\ell m^{-3}+m2^{-\ell}=O(1)$. With probability bounded below by a constant exactly one cheap prefix passes. The corresponding expensive test is uniform among $m$ choices and must be inspected. Its expected cost position among the expensive tests is at least $(m+1)/2$, giving $\Omega(m)=\Omega(n/\log n)$. For intermediate $n$ take the largest fitting $m$ and put the remaining cheap tests on one line. Use the event that one unmodified line passes its cheap prefix and all other original prefixes fail. This preserves the orders and proves Theorem 2.

## A boundary when lines share controls

Now let the same control occur in different terms, with every literal positive. A simple shared-control example gives a linear gap with arbitrary prices under the uniform law. The unit-cost version illustrates the obstruction overcome in Theorem 3.

Use $2k$ fair control bits and one independent fair test $y_S$ for each $k$-subset $S$ of the controls. Return true when more than $k$ controls pass, false when fewer pass and $y_S$ when exactly the set $S$ passes. This is monotone. It is the OR of the all-positive $(k+1)$-control terms and the terms $y_S\wedge\bigwedge_{j\in S}x_j$. It has a linear number of terms in the total variable count, with shared controls. Let
$$
M=\binom{2k}k,\qquad n=2k+M,\qquad q=M/4^k=\Theta(k^{-1/2}).
$$
With probability $q$ exactly one $y_S$ is decisive and is uniform among the $M$. Give each control cost $n^{-2}$ and the other tests cost one. Then $A\le2k/n^2+q$ and $F\ge q(M+1)/2$. This gives $\Omega(n)$, matching the universal factor $n$ from sorting by increasing price. Indeed by the price of the most expensive test in any adaptive certificate the sorted sheet can include all tests of at most that price, each costing at most the total certificate cost.

With unit prices, $A\le2k+1$ and the same position argument gives $\Omega(n/\log^{3/2}n)$. The examples extend to intermediate sizes by adding the extra variables as a conjunction on just one $y_S$ term. The event restricted to the other $M-1$ terms preserves the lower bound. The adaptive algorithm need only inspect that conjunction until its first failure, requiring at most two extra tests in conditional expectation.

This bound loses a factor of $\sqrt{\log n}$ relative to the general unit-cost DNF order. In the construction below many groups can be active at once. A short prefix is allowed to try to certify any of them.

## The sharp order for monotone DNF under fair tests

**Theorem 3.** For independent fair unit-cost tests on $n$ variables, the largest fixed-to-adaptive ratio for monotone DNF is $\Theta(n/\log n)$. The lower bound holds with every variable relevant and $n^{1+o(1)}$ positive terms. In particular for any fixed $\varepsilon>0$ one can use at most $n^{1+\varepsilon}$ terms for all sufficiently large $n$. This matches the general DNF order asked about in [1, Section 5]. This shorter proof permits a subpolynomial factor above linear size. Theorem 4 will show why linear size, counting terms as in [1], makes a difference.

The upper bound works for any nonconstant Boolean function. Start a sheet with the distinct variables in the first $u=\lfloor(\log n)/2\rfloor$ levels of an optimal adaptive decision tree. There are at most $2^u-1$. Only inputs with adaptive cost greater than $u$ can require more tests. Complete the sheet arbitrarily and use Markov's inequality to get $F\le 2^u+n A/u$.

### Many overlapping groups

For the lower bound use binary logarithms. For sufficiently large $n$ choose
$$
m=\lceil\log n\rceil+\lceil(\log n)^{3/4}\rceil,\qquad N=n-m,\qquad
k=\lfloor m/2\rfloor,\qquad r=\lceil m^{3/4}\rceil,\qquad w=\lceil4\log m\rceil .
$$
Use $m$ control tests $x_j$ and $N$ data tests $y_i$. For each $k$-subset $U$ of the controls take an independent uniform ordered sample of $rw$ **distinct** data labels. Split it into $r$ disjoint rows $R_{U,1},\ldots,R_{U,r}$ of size $w$. Different samples may share labels. Randomness here selects the formula. Once chosen, the formula and all its labels are known to both inspection strategies.

Write $X=\{j:x_j=1\}$ and return true if
$$
f(x,y)=\bigvee_{|U|=k}\left[
\left(\bigwedge_{j\in U} x_j\right)\wedge
\left(\bigwedge_{a=1}^r\bigvee_{i\in R_{U,a}} y_i\right)
\right]=1.
$$
Call $U$ eligible when $U\subseteq X$. Its data block succeeds if each of its rows contains a pass. Expansion into a positive DNF uses at most
$$
\binom mk w^r\le 2^{m+r\log w}=n^{1+o(1)}
$$
terms. Every control is relevant by taking $X=U$ and all data equal to one. Each sampled data label is relevant by taking $X=U$, making that label the only possible pass in its row, and making the other rows pass. With $M=\binom mk\ge2^m/(m+1)$, the probability some data label is unused is at most $N\exp(-Mrw/N)=o(1)$.

### An adaptive strategy

Test all controls, then eligible blocks in a predetermined order until one succeeds or all fail. Use already known outcomes at no extra cost. A block costs at most $rw=o(m)$ tests. Conditional on a fixed data vector with at most $3N/5$ zeros, the probability over a fresh sample that a given row is all zero is at most $(3/5)^w$, by sampling without replacement. A block thus fails with probability at most $r(3/5)^w=o(1)$. Given that data vector and the controls, the successive samples are independent, so the expected number of blocks examined over random designs is at most two for large $n$. For data vectors with more zeros simply bound the cost by $n$. Chebyshev's inequality gives probability at most $25/N$ for these vectors. Averaging over designs and inputs gives expected cost at most $m+2rw+25n/N=m+o(m)$. With probability bounded away from zero over designs, the chosen strategy therefore has input-averaged cost at most $3m$.

### A property that defeats every fixed prefix

Let $S$ be any set of at most $N/128$ data labels. Call a sample covered if $S$ meets every row. Exposing its slots in order, the conditional chance of avoiding $S$ at the next slot is at least $63/64$ even given all previously exposed slots, since $rw\le N/2$ for large $n$. Thus the probability of coverage is at most
$$
[1-(63/64)^w]^r\le \exp[-r(63/64)^w]\le\exp(-m^{3/5}).
$$
For the last inequality, $3/4+4\log(63/64)>3/5$.

Focus on control inputs with $k\le |X|\le k+\lceil\sqrt m\rceil$. Each $U$ is eligible on at most
$$
D=(m+1)^{\lceil\sqrt m\rceil+1}
$$
such inputs, by counting possible additions to $U$. Set $T=\lceil2^m/(16D)\rceil$. Independence across samples and a union bound over all $S$ give
$$
\Pr(\text{some such }S\text{ covers at least }T\text{ samples})
\le 2^N\binom MT\exp(-T m^{3/5})
\le 2^N\big[16e D\exp(-m^{3/5})\big]^T=o(1).
$$
Indeed $\ln D=O(\sqrt m\ln m)=o(m^{3/5})$ and $T/N\to\infty$ by the extra $(\log n)^{3/4}$ controls. Fix a design satisfying this simultaneous property, using all labels and meeting the adaptive cost bound. The three events intersect for all sufficiently large $n$.

For an arbitrary sheet let $S$ be the data labels among its first $\lfloor N/128\rfloor$ tests. We may even reveal all controls for free at this point. The control band above has probability at least $1/4$. Indeed $|X|\ge k$ with probability at least $1/2$, and being above the upper band requires a deviation exceeding $\sqrt m$ from the mean. The variance is $m/4$. Within the band, fewer than $T$ covered samples can affect at most $(T-1)D\le 2^m/16$ control inputs. On all other band inputs every eligible block has an entirely untested row. Setting all unobserved data to zero then makes **every** eligible block fail simultaneously. On the other hand at least one eligible block exists. For any such block chosen using the controls alone, its chance of actual failure is at most $r2^{-w}=o(1)$ under the fair data law, since its rows use distinct labels. Thus with probability at least $1/4-1/16-o(1)$ the actual output is true and the prefix still permits a false completion. Every fixed sheet costs $\Omega(n)$ in expectation, as required.

The cancellation of the extra square-root logarithm comes from permitting many eligible control sets at once. A single addressed fair variable would make those alternatives easy to search in a fixed order. Each block here usually succeeds at low adaptive cost, while even one wholly unexamined row prevents certification of its success.

## How many positive terms are needed for the full adaptivity gap?

All tests are independent, fair and of unit cost. A fixed sheet pays through the first prefix that certifies the answer. A monotone DNF is an OR of conjunctions of positive variables. Count each conjunction as one term regardless of width, with repeated literals removed. Write $A$ and $F$ for the optimal expected adaptive and fixed costs. Logarithms are base two except $\ln$.

**Theorem 4.** Let $L=\log n$ and $\ell=\log L$. Among nonconstant monotone DNFs on $n$ variables with at most $M$ terms, for $M\ge n$ the worst ratio is

$$
\Theta\!\left(\frac{n}{L}\min\left\{1,\frac{\ell+\log(M/n)}{\sqrt L}\right\}\right).
$$

The constants are absolute, uniformly over term budgets, for sufficiently large $n$. The lower examples use every variable. Consequently linear-term monotone DNFs have sharp worst ratio $\Theta(n\log\log n/\log^{3/2}n)$. Reaching order $n/\log n$ requires at least $n2^{\Omega(\sqrt{\log n})}$ terms, and $n2^{O(\sqrt{\log n})}$ suffice. The full gap for unrestricted monotone DNF answers the general monotone question of [1, Section 5]. Linear-term monotone DNF has a strictly smaller order under these assumptions.

### Why a compact monotone formula is restrictive

Split the variables into a small set of controls and the remaining data. The fixed sheet reads the controls first. A term is live if all its controls pass. On a false input each live term must eventually show a failed data variable. On a true input some term must be entirely known to pass. We keep the data incidence small, so a quick adaptive decision can touch few terms. To handle true inputs with many possible successful terms, the sheet also samples a fraction of the data.

Two obstacles remain. A few surviving terms may have long control requirements. In that case, shifting the pass probability of unread controls a little helps us bound their survival, while the adaptive decision changes rarely. The second obstacle is a rare term with few controls. Conditioning on its survival can force a few bits to pass, but on all other bits the event of being one of few survivors pushes probabilities downward. A quick strategy cannot frequently locate such a term if it was unlikely to touch it before conditioning. We first quantify this latter fact.

### How likely is a short search to find a rare term?

Let independent bits have probabilities $p_v\in[1/3,2/3]$. Run any deterministic adaptive strategy for at most $T\ge1$ distinct queries, possibly stopping early. For each $i$ suppose $B_i$ is a transcript event of probability at most $2^{-L/2}$. Also suppose $E_i$ is an event of the full input, decreasing outside a designated set of at most $L/16$ coordinates. This means that once those coordinates are fixed, changing any other coordinate from one to zero preserves the event. Assume no input belongs to more than $K$ events $E_i$. Then

$$
\Pr\!\left(\bigcup_i(E_i\cap B_i)\right)
\le(K+1)\exp\!\left(-\frac{L^2}{8192T}\right). \tag{A}
$$

**Proof of the lemma.** Let $P$ be the product law, and $Z=\sum_{\mathrm{queried}}(X_v-p_v)$. The queried labels are selected from the past, so the increments have conditional mean zero and absolute value at most one. Pad after stopping by zeros. For every real $t$ the conditional exponential moment of each centered increment at $t$ is at most $\cosh(t)\le\exp(t^2/2)$ by convexity on $[-1,1]$ and the power series. Iteration and exponential Markov with $t=-L/(64T)$ give $\Pr(Z<-L/64)\le\exp[-L^2/(8192T)]$.

Put $G_i=E_i\cap B_i\cap\{Z\ge-L/64\}$. When $P(G_i)>0$ use $Q=P(\cdot\mid G_i)$ and $R=P(\cdot\mid E_i)$. At a transcript history with positive $Q$ probability let $q,r,p$ be the next bit's probabilities under $Q,R,P$. Outside the designated coordinates, $r\le p$ by the decreasing property and independence before conditioning. In particular this applies after fixing any preceding outcomes.

Write $\mathcal T$ for the transcript. In natural logarithms the binary relative entropy satisfies
$$
2(q-r)^2\le d(q\|r),\qquad d(q\|p)\le 2|q-p|\quad(1/3\le p\le 2/3).
$$
The first follows from the lower bound four on the second derivative in $q$, and the second by convexity and the chords to zero and one. Relative entropy of the transcript is the expected sum of its one-step relative entropies, by factoring the probability of each history. Since $Q(B_i)=1$,

$$
\begin{aligned}
(L/2)\ln2
&\le D(Q_{\mathcal T}\|P_{\mathcal T})
\le 2\,\mathbb E_Q\sum |q-p|\\
&=4\,\mathbb E_Q\sum(q-p)_+-2\,\mathbb E_Q Z\\
&\le L/4+4\,\mathbb E_Q\sum |q-r|+L/32\\
&\le 9L/32+4\sqrt{(T/2)\ln[P(E_i)/P(G_i)]}.
\end{aligned}
$$

The penultimate step pays one for each designated coordinate. The last uses Cauchy–Schwarz and $D(Q_{\mathcal T}\|R_{\mathcal T})\le D(Q\|R)=\ln[P(E_i)/P(G_i)]$. Since $(\ln2)/2-9/32>1/16$, this proves $P(G_i)\le P(E_i)\exp[-L^2/(2048T)]$. Sum over $i$, using $\sum_iP(E_i)\le K$, and include the single martingale tail. $\square$

## Upper bound with a limit on the number of terms

A general decision-tree argument gives $F/A=O(n/L)$. Start with all distinct tests appearing in the first $\lfloor L/2\rfloor$ levels of an optimal adaptive tree. This costs at most $\sqrt n$ and leaves unresolved probability at most $A/\lfloor L/2\rfloor$. Complete the sheet arbitrarily and use $A\ge1$. Hence it suffices to treat

$$
0\le u=\log(M/n)\le\sqrt L,\qquad z=u+\ell.
$$

We assume $n$ sufficiently large throughout. Fix a deterministic optimal adaptive tree, using no repeated tests. Define
$$
h=\lfloor L/128\rfloor,\quad b=\lfloor L/32\rfloor,\quad
W=\lceil16L^3\rceil,\quad D=\lceil2^uL^6\rceil,\quad r=\lceil20z\rceil .
$$
Call a term short when its width is at most $W$. Take as controls $H$ all variables occurring in the first $h$ levels of the adaptive tree, together with all variables occurring in more than $D$ short terms. This costs at most $2^h+MW/D=O(n/L^3)$. Write $C_i$ and $R_i$ for the control and data sets of term $i$. Every data bit belongs to at most $D$ short terms. Every tested bit of any first-$h$ path is a control.

### Conditional experiments

A path that stops within $h$ steps is already certified by $H$. Otherwise condition on its first $h$ queries and answers, denoted by $\tau$. This fixes exactly the path bits. All unread bits remain independent and fair. Write $A_\tau$ for the conditional mean remaining cost of the adaptive tree. Across continuing prefixes,
$$
\sum_\tau P(\tau)\le A/h,\qquad \sum_\tau P(\tau) A_\tau\le A .
$$

Let $J=\lceil2\ell\rceil$. For each $j=1,\ldots,J$ put

$$
\delta=2^{-j},\quad T=\left\lceil\frac{L^{3/2}}{(j+1)z}\right\rceil,\quad
\epsilon=\frac{4096(j+1)z}{L},\quad K=\left\lceil2^{64(j+1)z}\right\rceil .
$$

Here and below the dependence on $j$ is implicit. Uniformly in $j$, $\epsilon=o(1)$, $b-h\ge L/64$, $b+r\le L/16$, $D\le2^{7z}$ and $T\le2^{2z}$. The choices make

$$
\begin{aligned}
DT\,2^{-r} &\le L^{-10},&
DT(1+2\epsilon)^{-(b-h)}&\le L^{-10},\\
K(1-2\epsilon)^{b-h}&\le L^{-10},&
(K+1)e^{-L^2/(8192T)}&\le L^{-10}.
\end{aligned} \tag{B}
$$

Indeed $\ln K\le45(j+1)z$, $\ln(1+2\epsilon)\ge\epsilon$ and $L^2/T\ge \tfrac12\sqrt L(j+1)z$ for large $n$.

Given $\tau$, couple the input $X$ to $X^-$ and $X^+$ by using the same independent uniforms for each unread bit and changing only the probabilities of unread controls to $1/2-\epsilon$ and $1/2+\epsilon$. Thus $X^-\le X\le X^+$. In the downward experiment a passing unread control survives with probability $1-2\epsilon$ given $X$. In the upward experiment conditional on $X^+$, any passing unread control there was passing in $X$ with probability $1/(1+2\epsilon)$. These conditional changes are independent across the unread controls.

For either sign the relative entropy from the fair continuation transcript to the shifted one is at most
$$
-\tfrac12\ln(1-4\epsilon^2)A_\tau\le 3\epsilon^2 A_\tau.
$$
Apply the transcript chain rule, since only a queried unread control contributes. Therefore any transcript event changes probability by at most $2\epsilon\sqrt{A_\tau}$, using the binary lower bound in the lemma on that event. Under the monotone coupling the chance the function changes is also at most this much, since it equals the absolute change in the probability of a true output. The shifted and unshifted strategies are the same exact decision tree evaluated on the respective inputs.

Summing over $\tau$ and using Cauchy–Schwarz, the chance of a changed output in either comparison, or of requiring more than $T$ continuation queries in any of the three experiments, is at most
$$
O(A/T+\epsilon A/\sqrt h)=O\left(\frac{(j+1)z A}{L^{3/2}}\right). \tag{C}
$$
Here the unshifted continuation tail costs at most $A/T$ by Markov's inequality. The other tails follow by the same comparison of transcript events. This estimate includes the probability of reaching a continuing prefix.

### The sheet and its extra tests

For every continuing prefix $\tau$, scale $j$ and either the fair or downward continuation law, mark every short term for which the adaptive continuation has probability greater than $2^{-L/2}$ of probing at least one bit of $R_i$ within its first $T$ queries. The sum of these probabilities over short terms is at most $DT$ for each such choice, pointwise before taking expectations. The sheet starts with $H$ and the complete data sets of all marked terms from every choice. The additional tests number at most
$$
2J\,2^h\,2^{L/2} D\,\lceil L^{3/2}\rceil W=o(n/L^2).
$$
They remain classified as data in the argument. Marking depends only on the formula and the adaptive decision tree.

Order the remaining data by independent uniform priorities in $[0,1]$. This randomizes the choice of a fixed sheet independently of the input. At scale $j$ consider the prefix consisting of the initial tests and all priorities at most $\delta$. We bound the probability that the answer on $X$ remains undetermined there, averaged over the priorities and the input. In both analyses below we can discard the event in (C) and any paths that stop by depth $h$.

### False inputs

Except with probability $M(1-\delta/2)^W\le M\exp(-4L)=o(L^{-3})$, every long term has displayed a zero. This follows by independence and $\delta\ge1/(2L^2)$. If the prefix is unresolved on a false input, some short term must then remain live and unmarked. Otherwise every term has displayed a zero.

Outside (C), $X^+$ is also false and has a failure certificate from the first $T$ continuation tests and the path prefix. Every live short term on $X^+$ requires a tested zero among its data. Hence there are at most $DT$ of them. Any term live on $X$ is also live on $X^+$. Given $X^+$ and $\tau$, the chance that one of those with more than $b$ controls is live on $X$ is at most $DT(1+2\epsilon)^{-(b-h)}$. For this estimate we restrict $X^+$ to having at most $DT$ live terms and simply use the reverse coupling on its pass coordinates. We do not condition on the good behavior of $X$.

At most $DT\le K$ short terms are live on $X$ when it has a quick failure certificate. For each unmarked short term with at most $b$ controls, let $E_i$ mean that it is live and at most $K$ short terms are live. This event is decreasing outside its controls, and at most $K$ such events hold. The fair continuation must touch the data of every live term to certify failure. Apply (A) conditional on $\tau$, with $B_i$ the touch event in the first $T$ continuation queries, whose probability is small by the marking rule. Equations (A) and (B) bound this last possibility by $L^{-10}$.

### True inputs

Call a successful short term with at most $r$ data bits a small witness. If $X$ has more than $K$ small witnesses, either one is control-only or we can greedily choose at least $K/(rD)$ with disjoint data sets. Indeed each choice intersects at most $rD$ terms in data. Given $X$, each chosen witness is fully exposed by the prefix with probability at least $\delta^r$, independently across choices. The chance none is exposed is at most $\exp[-K\delta^r/(rD)]\le L^{-10}$ for large $n$. Thus it remains to consider $X$ with at most $K$ small witnesses.

Outside (C) a true $X$ gives a true $X^-$ with a quick adaptive certificate. Every true certificate of a positive DNF contains an entirely tested successful term, by setting untested bits to zero. Given $\tau$, a long term on $X^-$ succeeds with probability at most $2^{-(W-h)}$ because all unread pass probabilities are at most $1/2$. Take a union bound over at most $M$ terms.

The chance of touching a successful short term with more than $r$ data bits within $T$ continuation queries is at most $DT\,2^{-r}$. At the first data query in that term, just before revealing the bit, all its data bits are unread and independently fair. At most $D$ terms have their first data query at that step. Sum the conditional probabilities over the steps. These estimates use the downward product law given $\tau$, without conditioning on success.

Every small witness on $X^-$ is a small witness on $X$. Given $\tau$ and $X$ with at most $K$ small witnesses, the chance that one with more than $b$ controls survives the downward change is at most $K(1-2\epsilon)^{b-h}$. A surviving marked term or control-only term certifies the original true input through the initial tests.

For each remaining unmarked term with at most $b$ controls and at most $r$ data bits, let $E_i$ on $X^-$ mean that this term is a small witness and that at most $K$ small witnesses exist. The event is decreasing outside that term and its designated set has size at most $b+r\le L/16$. The adaptive true certificate must touch the data of some witness, so apply (A) under the downward law conditional on $\tau$. The marking rule and (B) give probability at most $L^{-10}$. This argument concerns the existence of a witness touched by the strategy. It imposes no monotonicity on how the strategy selects that witness.

### From prefix tails to expected cost

Write $U_j$ for the event of being unresolved after the prefix at $\delta=2^{-j}$. The estimates give
$$
\Pr(U_j)=O\left(\frac{(j+1)zA}{L^{3/2}}+L^{-3}\right).
$$
The first tests and priorities through $2^{-J}$ cost $O(n/L^2)$ in expectation. For $j=J,J-1,\ldots,1$ the sheet needs the subsequent block of priorities $(\delta,2\delta]$ only on $U_j$. Conditional on the input and the set of priorities at most $\delta$, its expected size is at most $n\delta/(1-\delta)\le2n\delta$. Therefore
$$
F\le O(n/L^2)+2n\sum_{j=1}^J2^{-j}\Pr(U_j)
=O\left(\frac{nz A}{L^{3/2}}\right).
$$
At least one fixed permutation costs no more than this average. This proves the upper bound.

## Matching constructions with a term limit

Both constructions start with $4q$ fair controls for $q=2\lceil L/2\rceil$ and $N=n-4q$ fair data bits. A block becomes eligible when its control set is contained in the set $X$ of passing controls. The output is true if at least one eligible block succeeds on its data.

### A band of eligible control sets

Use $B$ distinct control sets of the same cardinality $k$. The constructions have $\log B=q+O(\sqrt q)$ and use a target $a$ with $a\to\infty$ and $\log a=O(\sqrt q)$. Conditional on $|X|=s$ the expected number of eligible sets for any such design is
$$
\mu_s=B\binom{s}{k}/\binom{4q}{k}.
$$
Choose $k$ so $a\le\mu_{2q}\le3a$. Indeed at $k=q/2$ the binomial ratio is at least $(3/8)^{q/2}$, while at $k=q$ it is at most $2^{-q}(6/7)^{q/2}$ by bounding the final $q/2$ factors by $3/7$. Each successive multiplier between these points is at least $1/3$. The chosen $k$ lies between $q/2$ and $q$, with at least $\binom{4q}{q/2}\ge8^{q/2}> B$ possible sets. As $s$ increases from $2q$ by $h$,
$$
a\le\mu_{2q+h}\le 3a\,2^h
$$
since each multiplier $(s+1)/(s+1-k)$ is at most two.

Take a band $2q\le |X|\le2q+H$, where $H\le\sqrt q$. Its probability is $\Omega((H+1)/\sqrt q)$ by the central binomial estimate and the ratios of consecutive masses. Each mass is at least the central mass times $[(2q-H)/(2q+H)]^H$. This last factor stays bounded away from zero. For either construction one can fix distinct sets using every control such that, conditional on this band, with probability at least $0.9$ the eligible count is between $\mu_s/2$ and $2\mu_s$ at the realized size $s$. To see this, sample $B$ distinct sets uniformly without replacement. For each fixed $X$ the count is hypergeometric with variance at most $\mu_s$. The expected conditional bad fraction is at most $4/a$. The chance of missing any control is at most $4q(1-k/(4q))^B=o(1)$. Apply Markov's inequality to the bad fraction and fix a design.

### Linear terms

Put $w=\lceil\log q\rceil$, $B=\lfloor N/w\rfloor$, $a=q^{1/4}$ and $H=\lfloor(\log q)/8\rfloor$. Partition the $N$ data bits into $B$ disjoint blocks of size $w$ or $w+1$. Each block requires all its bits to pass. Each contributes one monotone DNF term with its controls. All variables are relevant. Setting $X$ equal to one control set leaves exactly that block eligible, and any passing bit of its term can be made decisive.

Read the controls, then the eligible blocks in any predetermined order. A tested block costs at most two in expectation and passes with probability at least $2^{-(w+1)}$, independently across blocks. The expected cost is at most $4q+2^{w+2}=O(L)$.

Consider any sheet after $\lfloor 2^{-18}n\rfloor$ tests and reveal all controls as well, for free. Call a block heavy if more than $w/16$ of its data bits have been tested. Fewer than $B/100$ are heavy for large $n$. Given $s$, the expected number of eligible heavy blocks is at most $\mu_s/100$ since all control sets have the same width. With probability at least $0.96$ at most $\mu_s/4$ heavy blocks are eligible. Thus conditional on the band, with probability at least $0.86$, at least $\mu_s/4$ light blocks are eligible and at most $2\mu_s$ blocks in total are eligible.

Given such controls, the probability no light eligible block still permits success is at most
$$
\exp[-(\mu_s/4)2^{-w/16}]=o(1)
$$
by disjointness and $\mu_s\ge q^{1/4}$. Yet the probability of any actual success is at most $2\mu_s2^{-w}\le6q^{3/8}2^{-w}=o(1)$. Therefore on a fixed positive fraction of band inputs the answer is false and a true completion remains possible. This gives
$$
F/A=\Omega\left(\frac{n\ell}{L^{3/2}}\right)
$$
with only $O(n/\log\log n)$ terms. It supplies the lower bound for $\log(M/n)\le16\ell$.

### Using a larger term budget

Suppose $u=\min\{\log(M/n),\sqrt L\}>16\ell$. Set $d=\lfloor u/4\rfloor$, $B=n2^{2d}$, $a=2^{d/4}$ and $H=\lfloor d/4\rfloor$. Fix a control design as above. For each block independently sample a uniform $d$-subset of the $N$ data labels. A block succeeds with at least $t=\lceil d/4\rceil$ passes. This positive threshold expands into $\binom dt$ conjunctions of $t$ labels per block, each with its block controls. Hence the total number of terms is at most $n2^{3d}\le M$.

A particular set $S$ of at most $2^{-18}n$ data labels covers a block when it contains at least $t$ sampled labels. By sampling without replacement and a union bound, the probability of coverage is at most $2^d(|S|/N)^t\le2^{-3d}$. The chance any such $S$ covers at least $B2^{-d}$ blocks is therefore at most
$$
2^N\binom{B}{B2^{-d}}(2^{-3d})^{B2^{-d}}
\le 2^N(e2^{-2d})^{n2^d}=o(1).
$$
All data labels occur with probability at least $1-N\exp(-Bd/N)=1-o(1)$, since $d\ge4\ell-1$. As before, setting $X$ equal to any one control set isolates the block. Every variable used is relevant.

An adaptive strategy reads the controls, then tests eligible blocks in order until success, reusing observed data. For a fixed data vector with at least $2N/5$ passes, independent random blocks each succeed with probability at least $1-O(1/d)$ by the hypergeometric variance bound. Thus averaged over designs the expected number examined is at most two for large $n$. For the exceptional vectors simply bound the cost by $n$. Their probability is at most $25/N$ by Chebyshev's inequality. The mean cost over designs and inputs is at most $4q+2d+25n/N=O(L)$. By Markov's inequality we can fix a design satisfying coverage, relevance and $O(L)$ adaptive cost simultaneously.

Take any sheet's first $\lfloor 2^{-18}n\rfloor$ tests and reveal all controls for free. Given $s$ in the band, the expected number of covered eligible blocks is at most $\mu_s2^{-d}\le3\cdot2^{-d/2}$. Thus on at least a fixed fraction of band inputs there is an eligible block and no eligible block is covered. Setting all untested data to zero makes the answer false. Yet a particular eligible block chosen using controls alone actually succeeds with probability at least $1-4/d$, by the binomial variance bound. This makes the prefix unresolved with probability $\Omega(d/\sqrt L)$ and yields
$$
F/A=\Omega\left(\frac{n d}{L^{3/2}}\right).
$$
Together the two constructions and the upper bound prove the stated order. $\square$

## Fewer terms than variables

**Theorem 4a.** Consider nonconstant monotone DNFs with at most $M$ terms on $n\ge M$ independent fair variables of unit test cost. Here set $L=\log M$, $\ell=\log L$ and $V=\min\{n,M\ell\}$. As $M$ tends to infinity, uniformly over $n\ge M$, the largest ratio $F/A$ is
$$
\Theta\!\left(\frac{V\ell}{L^{3/2}}\right).
$$
The lower examples use every variable. The formula agrees with Theorem 4 at $M=n$. When $n\ge M\ell$, increasing the available number of variables cannot increase the order further. In particular the worst ratio under a budget of $M$ terms alone is $\Theta(M(\log\log M)^2/(\log M)^{3/2})$.

### Limiting the number of data labels

Use the upper bound parameters of Theorem 4 with $L=\log M$, $u=0$, $z=\ell$ and $W=\lceil4L\rceil$. In particular $D=\lceil L^6\rceil$ and $r=\lceil20\ell\rceil$. The estimates (A)–(C) still apply because they do not use the width cutoff $W$. We need to limit both the number of data labels sampled and the expected cost of finishing the sheet, even if a single term contains almost all variables.

Start the control set $H$ with the first $h$ adaptive levels. Call a term saturated once at least $W$ of its labels belong to $H$. Repeatedly add any label outside $H$ belonging to more than $D$ unsaturated terms. Charge each addition to every such incident term. No term receives more than $W$ charges. Thus
$$
|H|\le 2^h+MW/D=O(M/L^5).
$$
Every remaining data label occurs in at most $D$ unsaturated terms. The chance any saturated term is live on the original input is at most $M2^{-W}$. On the complementary event all saturated terms have shown a control zero, and they cannot succeed in the downward experiment.

Fix an order of the data labels of each unsaturated term. Its list consists of the first $r$ labels, or all of them if fewer. The union of lists contains at most $\min\{n,Mr\}=O(V)$ labels. Two bounds on the original fair input will control the cost of stopping at the lists.

* Let $g$ count live unsaturated terms. On a false input each needs a tested data zero, giving $\mathbb E[g\,\mathbf{1}_{\{\mathrm{false}\}}]\le DA$. Given the controls, liveness is fixed. For a particular live term with a full list, the probability of a false answer and all $r$ list labels passing is at most $2^{-r}$ times the conditional probability of a false answer. Forcing the list to pass can only reduce that probability. Sum over such terms and then average over controls. The probability of a false input with at least one live unsaturated term whose full list passes is at most $DA2^{-r}$.
* The chance the adaptive tree touches the data of any successful unsaturated term having more than $r$ data labels is at most $DA2^{-r}$. Immediately before a first data query in such a term, all its data are still independent fair bits given the current history. Each query can be the first data query for at most $D$ such terms. Sum over reached queries. A true certificate with no saturated success and no success using at most $r$ data labels requires this event.

### Prefix probabilities and the final rounds

Apply the marking rule of Theorem 4 to unsaturated terms, counting adaptive touches anywhere in their data. The sheet starts with $H$ and the lists of marked terms. This adds at most
$$
2J\,2^h\,2^{L/2}D\lceil L^{3/2}\rceil r=o(M/L^2)
$$
labels. Use independent random priorities on the remaining labels in the union of lists. The adaptive tree still evaluates the original formula.

For a priority threshold $2^{-j}$ discard the event in (C), the event of a live saturated term on $X$ and the first exceptional event above. An unresolved false input then has a live unmarked unsaturated term. Each marked one has shown either a failed control or a failed list label. A quick false certificate on $X^+$ gives at most $DT$ live unsaturated terms there, even if saturated terms are live. The reverse coupling in Theorem 4 bounds the probability of seeing a live unsaturated term with more than $b$ controls on $X$ under this count restriction. For the others apply (A) to liveness with at most $K$ live unsaturated terms.

On true inputs count only unsaturated small witnesses. Their data lie entirely in the lists, so the disjoint-set sampling estimate applies. A quick true certificate on $X^-$ must use an unsaturated success because $X^-\le X$. Given the path prefix, the chance of touching a successful unsaturated term with more than $r$ data labels within $T$ continuation queries is at most $DT2^{-r}$, by the same first-query estimate under the downward law. The remaining small witnesses use the original downward survival bound and (A). All these exceptions are bounded by union bounds, without conditioning the shifted product laws on the absence of other exceptions. Thus the unresolved probability at this priority threshold is
$$
O\!\left(\frac{(j+1)\ell A}{L^{3/2}}+L^{-3}+M2^{-W}+DA2^{-r}\right).
$$
Summing priority blocks as in Theorem 4 costs $O(V\ell A/L^{3/2})$ in expectation.

After all lists the two unconditional bounds and the saturated-term bound give unresolved probability at most $p=M2^{-W}+2DA2^{-r}$. Complete the sheet in rounds. In round $k$ take the $k$th literal, when present, of every term in a predetermined order within each term, omitting labels already listed. Append any unused variables at the end. Each round costs at most $M$. If the answer is unresolved after $k$ rounds, some term has no displayed failure and still has an unread literal. This term has width greater than $k$ and its first $k$ literals have all passed. By independence and a union bound the remaining expected cost after the lists is at most
$$
MWp+M\sum_{k=W}^\infty M2^{-k}
=O(L/M^2+MA/L^{13}).
$$
This fits the stated bound regardless of $n$. Averaging over priorities supplies a deterministic sheet. For bounded $M$ the same rounds from the start give $F=O(M\log(2M))$ independently of $n$.

### Using all the variables

For the lower bound use the linear-term construction of Theorem 4 on $n'=\lfloor V/2\rfloor$ labels. Then $\log n'=L+O(\log\ell)$ and the data block width is $(1+o(1))\ell$. The number of terms is at most $(1+o(1))M/2$. Add one conjunction on all remaining labels. Every label is relevant. After evaluating the first formula, testing the extra term costs at most two in expectation. On the independent event that the extra term fails, revealing all its labels for free leaves exactly the original fixed-sheet problem on the induced order. If $F',A'$ are the original optima, then $F\ge(1-2^{-(n-n')})F'$ and $A\le A'+2$. Since $A'\ge1$ the claimed lower bound follows. $\square$

## Counting literal occurrences

A term budget permits each term to contain arbitrarily many labels. A storage budget can instead charge one unit for each literal occurrence. The [literal-budget supplement](LITERALS.md) gives the following joint result under the same fair, independent, unit-cost model.

**Theorem 4b.** Take **at most** $n$ variables and at most $N\ge n$ positive literal occurrences. Write $L=\log n$, $\ell=\log L$, $u=\log(N/n)$ and $V=\min\{n,N\ell/L\}$. Uniformly as $n$ increases, the sharp worst ratio for nonconstant monotone DNFs is
$$
\Theta\!\left(\frac{V}{L}\min\left\{1,\frac{\ell+u}{\sqrt L}\right\}\right).
$$
In particular, at a budget of $N$ occurrences alone the sharp order is $\Theta(N(\log\log N)^2/(\log N)^{5/2})$. At most $N$ labels can occur, so this follows by putting $n=N$. This conclusion allows lower examples with fewer than $n$ relevant labels. If $N\ge(1+\eta)n$ with fixed $\eta>0$, one can additionally require all $n$ labels to be relevant, with constants depending on $\eta$.

The proof first resolves very short terms with a fixed set of labels outside a small exceptional event. It then samples lists for the two remaining ranges of term width at different rates. A second stage uses the longer fair continuation bound available when the entire term is short enough for (A). The details and the reason for distinguishing the two stages are in the supplement.

## Independent checks

For small trees the code enumerates every non-plane unary or binary rooted shape with one to eight edges. There are 190 shapes. Each has one fair and one heterogeneous probability assignment with values $1/4$ and $1/2$, giving 380 models and 65,860 weighted input assignments. A decision-tree recursion minimizes adaptive cost exactly. A different subset recursion for fixed sheets charges a test's price times the unconditional probability of remaining unresolved after the current subset. This works because the event that a subset certifies the answer depends only on its outcomes. All permutations are evaluated directly for the 46 models through five edges. The largest ratio among these 380 small models is $541/409$.

At 1,682 truncations the code independently conditions by enumerating input assignments, then compares the reached-cluster law with (6) on 10,586 possible clusters. In 752 edge occurrences the conditioning changes the pass probability. It also checks the energy bound and disjoint continuations on failures. An interval calculation checks the large-depth estimate on eight complete fair trees through depth 1,024. The latter tests use a recursive count of compulsory failed edges, without generating each node.

For the lower examples, the factorial argument is compared with a backward generating-function calculation on 18 parameter choices, including depth 1,024. The probability of a single reached terminal parent can be computed by propagating the generating function and its derivative at zero. For small parameters, forward enumeration of the frontier-size distribution gives another calculation. The scripts also check the parallel-line constructions on 17,188 assignments across 132 models and count 87,380 shared-control states. These are exact arithmetic or outward-rounded checks of stated examples and identities. They do not replace the asymptotic proofs.

For Theorem 1b the audit tests 6,791 rational branch configurations and 221,184 assignments across 106 settings, with 95,489 failure-certificate checks. Reduced degree thresholds permit mixed frontiers on small examples. The recurrence was also evaluated with high-precision arithmetic on 40 compressed trees at lengths through 1,024. These last calculations test the numerical recursion, with no claim to exhaust the full trees.

For Theorem 1c, optimal policy comparisons use 804 tree and probability settings with 94,952 assignments. A separate rational verification checks 111,240 branch events on 12,836 assignments and compares 340 weighted cluster probabilities. Ignoring the change of law alters 186 of these results.

For Theorem 1d the proof audit checks 19,218 partitions and 434,840 individual group completions. A separate [fair-bit census](evidence/census.json) covers 10,551 shapes through 11 leaves. It flattens consecutive equal gates and identifies isomorphic child orders, relabelings and whole-formula duals. For each shape, a recursion on residual expressions optimizes adaptive cost. A recursion on disclosed subsets minimizes fixed cost. An independent algorithm based on labeled truth tables checks both optima on all shapes through seven leaves and every maximizer at eight through eleven. It visits 445,457 adaptive states on 148 shapes. It also checks every permutation through six leaves.

| Tests | Shapes | Maximum $F/A$ | Tests | Shapes | Maximum $F/A$ |
|---:|---:|---:|---:|---:|---:|
| 4 | 5 | $25/21$ | 8 | 261 | $513/367$ |
| 5 | 12 | $53/43$ | 9 | 766 | $1299/887$ |
| 6 | 33 | $17/13$ | 10 | 2,312 | $2711/1779$ |
| 7 | 90 | $253/183$ | 11 | 7,068 | $193/123$ |

With 11 leaves the unique maximizing shape under these equivalences is
$$
(x_0 x_1 x_2)\ \lor\ x_3(x_4\lor x_5\lor x_6)\ \lor\ x_7(x_8\lor x_9\lor x_{10}),
$$
where juxtaposition denotes AND. The optimal costs are $A=3567/1024$ and $F=5597/1024$. Of $11!$ orders, 3,456 attain the fixed optimum. One is $(3,4,5,7,8,0,9,1,2,6,10)$. The table concerns finite instances and does not estimate the asymptotic leading constant.

For Theorem 3 the code expands nine toy designs into 852 terms altogether, exhausts 19,968 complete inputs and checks 1,228,800 triples of control, data and observed data labels. Another test compares 2,022,144 row masks with inclusion-exclusion counts and verifies 1,917 bounds on coverage. These tests check the logical steps on small instances. The simultaneous property over every prefix follows from the probabilistic proof for sufficiently large sizes. No small design is claimed to have that property.

For Theorem 4 the replay enumerates the 166 nonconstant monotone functions of four bits. It checks 29,802 conditioned query histories, 13,602 likelihood bounds and 51,954 certificate cases. Five small constructions supply another 2,555,904 input and prefix cases. A separate scale test checks the exponent margins in the argument at large symbolic values. The conditional calculations are finite checks, independent of the asymptotic claim.

A second implementation checks the transcript comparison in (A) on 15 decision trees. Its 231 positive-probability conditional events give 69,768 checks of downward bias outside designated coordinates. The two coupled experiments also yield 186 comparisons of transcript laws over 93 continuing prefixes. The transcript sums use integer weights and floating-point logarithms. The script includes a counterexample to dropping the limit on designated coordinates. With $T=6000$ and $L=2T$, take $E_i=B_i$ to be all singleton full transcripts of $T$ fair tests. Each has probability $2^{-L/2}$ and the multiplicity is one. If all coordinates may be designated, the union has probability one while the right side of (A) is below $0.107$.

For Theorem 4a the list and round bounds were checked on the same 166 four-variable functions under 21,248 choices of formula, starting controls and cutoffs. These give 339,968 input cases. Another 48 formulas with seven to eleven variables supply 208,896 input cases with overlapping, long or redundant terms. Separate exact fixed and adaptive recursions verify the padding comparison on 498 formulas obtained by adjoining a conjunction of one to three new labels. All the inputs in these checks are synthetic.

For Theorem 4b the code checks the certificate implication on 215,424 inputs with 548 disjoint families. It also checks 16,640 inequalities across scales and priority indices using integer arithmetic.

## Limitations and review questions

For general read-once formulas, the proposed bound depends on separating the passage costs by the count in the child, the first-entrance arguments in (7)–(10) of the supplement and the contraction in (13). The result gives no practical leading constant. In Theorem 1c the most consequential checks concern the likelihood comparison at stressed pass probabilities and the exponential sum over all successful paths before selecting the adaptive witness. The lower construction also depends critically on the no-skipping rule. A depth-first priority list allowed to skip every subtree already cut off by failures can follow the reachable-branch procedure used in (4). The fixed-prefix lower bound would then lose its justification.

The monotone DNF construction uses a probabilistic existence argument. Theorems 4 and 4a count terms, as in the signed address construction of [1, Theorem 7]. Theorem 4b uses a separate occurrence budget. Its main bound allows up to $n$ variables. At $N=n$, requiring every label to be relevant forces disjoint terms. The proof conditions only on the early path queried by the adaptive strategy, leaving the other bits independent for the comparison of pass probabilities. Check that distinction when reviewing the use of fixed controls and marked terms. No efficient search for the simultaneous property or modest instance size is guaranteed.

The examples use designed probabilities and structures. They quantify a worst case and provide no estimate of the savings in a particular production process.

## References

1. Lisa Hellerstein, Devorah Kletenik, Naifeng Liu and R. Teal Witter (2022). [Adaptivity Gaps for the Stochastic Boolean Function Evaluation Problem](https://arxiv.org/abs/2208.03810). [Workshop version](https://doi.org/10.1007/978-3-031-18367-6_10). See Section 2, Theorems 3–8 and Section 5 of the manuscript.
2. Tonguç Ünlüyurt (2025). [Sequential testing problem: A follow-up review](https://arxiv.org/abs/2511.15742). See the treatment of read-once functions and adaptivity gaps.
3. Russell Lyons (1992). [Random Walks, Capacity and Percolation on Trees](https://rdlyons.pages.iu.edu/pdf/rwcpt-pub.pdf). Annals of Probability 20, 2043–2088. [Author’s corrections](https://rdlyons.pages.iu.edu/errata/errata.rwcpt.pdf).
4. Russell Lyons and Yuval Peres. [Probability on Trees and Networks](https://rdlyons.pages.iu.edu/prbtree/book.pdf), corrected edition dated August 19, 2026. Theorem 5.24 and the finite-tree inequality (5.21).
5. Endre Boros and Tonguc Unluyurt (2000). [Sequential Testing of Series-Parallel Systems of Small Depth](https://doi.org/10.1007/978-1-4615-4567-5_3). In *Computing Tools for Modeling, Optimization and Simulation*, pp. 39–73.
6. Mads Anker Nielsen, Lars Rohwedder and Kevin Schewior (2025). [Non-Adaptive Evaluation of k-of-n Functions. Tight Gap and a Unit-Cost PTAS](https://arxiv.org/abs/2507.05877v2). Theorem 2, Sections 4 and 5.
7. Felix Happach, Lisa Hellerstein and Thomas Lidbetter. [A General Framework for Approximating Min Sum Ordering Problems](https://arxiv.org/abs/2004.05954v4). See Theorem 11 of the preprint and the [journal record](https://doi.org/10.1287/ijoc.2021.1124).
8. René Sitters (2014). [Polynomial time approximation schemes for the traveling repairman and other minimum latency problems](https://arxiv.org/abs/1307.4289v3). Sections 2 and 3.
9. Evan J. R. Brody, Haya Diwan, Lisa Hellerstein and Thomas Lidbetter (2026). [On Extensions of the Unanimous Vote Problem](https://arxiv.org/abs/2609.36508v1). Sections 5 and 6.
