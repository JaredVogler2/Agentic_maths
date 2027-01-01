# What can equally likely inspection lists guarantee?

A manager can rotate through $n$ equally likely review lists, sampling one privately after outcomes have been fixed. Each list must have exactly $k$ distinct entries. How much is lost by this restriction? The [robot inspection study](ROBOT.md) has a case in which the optimum falls on moving from eleven lists to twelve. Here we derive the entire sequence from the best *single* list at every possible capacity. This is an exploratory result, developed after the planned comparison.

## A finite decision problem

Let $E$ be a finite population. The vector $y\in\{0,1\}^E$ marks failures. Only the nonempty family of possible assignments

$$
 \mathcal Y=\{y\in\{0,1\}^E:Ay=b\}
$$

is known, with $b$ integral. Some $m$ entries, indexed by $P\subseteq E$, are eligible for review. Review is perfect and earns one per failure detected. A list $S$ is a subset of $P$. Write

$$
 D(j)=\max_{|S|=j}\min_{y\in\mathcal Y}\sum_{e\in S} y_e .
$$

Write $R_n(k)$ for the largest worst-case expected catch from $n$ equiprobable lists, repetitions allowed. The adversary sees the menu before fixing one $y$, and never observes the sampled list. Write $R(k)$ for the value with arbitrary probabilities. If the adversary could see the draw, each list could be attacked separately and the best guarantee would be $D(k)$.

In the two-judge problem, one edge per attempt connects a report category of the first judge to one of the second. The observed counts of human failures specify the vertex degrees of the unknown failure edges. Orienting edges from the first judge to the second and signing one side of the degree equations gives an incidence matrix. It is totally unimodular, meaning every square subdeterminant belongs to $\{0,1,-1\}$. Indeed a column with at most one nonzero allows determinant expansion, and otherwise the rows sum to zero. This includes disconnected strata, parallel attempts and unreviewable edges.

## The finite-menu identity

**Theorem 1.** For any totally unimodular $A$, all $0\le k\le m$ and each integer $n\ge1$,

$$
 nR_n(k)=
 \max_{\substack{j_1+\cdots+j_n=nk\\0\le j_i\le m,\ j_i\text{ integral}}}
 \sum_{i=1}^n D(j_i). \tag{1}
$$

Thus hypothetical single lists of different sizes determine the optimum under the *same hard budget on every draw*. The single-list calculation can be hard. Formula (1) transfers its entire table to every finite menu.

**Construction for the lower bound.** Take the optimal single lists at sizes $j_i$. Place all copies of the first eligible entry, then all copies of the second, and so on, cyclically into $n$ new lists. Each entry occurs at most $n$ times, so there is no duplicate inside a list. Each new list has size $k$ because there are $nk$ copies. For every fixed assignment the total catch is unchanged and is at least $\sum_i D(j_i)$. This direction uses no matrix assumption.

**Upper bound.** Fix a menu and write $x_e$ for its counts of each entry. Off $P$ these are zero. On $P$ they are integers in $[0,n]$ with sum $nk$. Total unimodularity gives an integral optimum of the bounded flow relaxation for $y$ and an integral dual optimum for integer cost $x$. With $u=A^\top p$ and $z^+=\max(0,z)$, linear programming duality gives

$$
 \min_{y\in\mathcal Y} x^\top y
 = b^\top p-\sum_e(u_e-x_e)^+ . \tag{2}
$$

To see dual integrality, maximize $b^\top p-{\bf1}^\top s$ subject to $A^\top p-s\le x$ and $s\ge0$. Split $p$ into positive and negative parts. Transposing, duplicating with a sign change and appending unit columns preserve total unimodularity. The nonnegative standard form has an optimal integral basic solution.

We need to split $p=\sum_i p_i$ into integral vectors for which every component of $u_i=A^\top p_i$ rounds $u_e/n$ either up or down. Choose the first $p_i$ in the box between the componentwise floor and ceiling of $p/n$, requiring $A^\top p_i$ to be within the corresponding box for $u/n$. The fractional average is feasible. The box constraints and the transposed matrix preserve total unimodularity, hence there is an integer choice. Subtract and repeat with one fewer part. For any coordinate of either box, a sum $na+r$ with $0\le r<n$ requires $r$ of the higher value and $n-r$ of the lower. Removing an allowed rounding leaves only these same options, possibly just one. This proves the splitting assertion even for signed potentials. For an incidence matrix one may simply take $p_i=\lfloor(p+i{\bf1})/n\rfloor$ for $i=0,\ldots,n-1$.

For a fixed entry the $u_{i,e}$ therefore have a common weak sign. Their positive parts sum to $u_e^+$ and exactly $\min(n,u_e^+)$ are positive. Place its $x_e$ copies in distinct parts, first using those with positive $u_{i,e}$. Denote the resulting indicators by $x_{i,e}$. Then

$$
 \sum_i(u_{i,e}-x_{i,e})^+
 =u_e^+-\min(x_e,u_e^+)=(u_e-x_e)^+ .
$$

Set $j_i=\sum_e x_{i,e}$. The assigned copies need not form lists of the same size in this proof. Applying weak duality to each indicator vector gives

$$
 b^\top p-\sum_e(u_e-x_e)^+
 =\sum_i\left[b^\top p_i-\sum_e(u_{i,e}-x_{i,e})^+\right]
 \le\sum_i\min_{y\in\mathcal Y} x_i^\top y
 \le\sum_i D(j_i).
$$

Their sizes sum to $nk$. Taking the best menu proves the reverse inequality.

### What this proof takes from earlier work

The balanced splitting step uses classical integer decomposition for a totally unimodular system. See [Baum and Trotter (1978)](https://doi.org/10.1007/978-3-642-95322-4_2). There is also a direct route from [Lancini and Pisanu, December 2026 revision, Lemmas 1 and 3](https://arxiv.org/abs/2610.13244v2). For any worst assignment $y^*$ for the menu, the signed cost $-x$ is in the maximizing normal cone at $y^*$. The box and equality system here has a totally unimodular inequality description, hence an equitably subpartitionable description. Their lemmas split the integer vector in that cone into $n$ integer vectors in the same cone, rounding each component of $-x/n$ up or down. After changing signs these are list indicators with a common minimizing assignment. Summing their single-list values proves the upper bound. No full-dimensional assumption about this particular polytope is needed.

Consequently Theorem 1 is an inspection application of a more general decomposition principle. We include the elementary dual proof so the scope, sign convention and equal-list implementation can be checked directly. The sharper questions here concern transient losses, computational difficulty, and the exact size of a possible error outside the two-report setting.

## Value of arbitrary randomization

**Corollary 2.** $R(k)$ is the upper concave envelope of the points $(j,D(j))$, evaluated at $k$. At most $m$ equally likely lists suffice when $m\ge1$.

The game is finite, so a rational optimal distribution exists and can be repeated on a common denominator. Alternatively, approximate the probabilities by rational numbers and use continuity of the finite minimum. Equation (1) gives the concave-envelope upper bound. Between two integer endpoints $a<k<b$ of a supporting segment, the weight on $b$ is $(k-a)/(b-a)$. Its denominator is at most $m$. The construction in Theorem 1 attains the bound. At a vertex a single list suffices.

**A sharp universal loss.** Put $w=b-a$. Use $\lfloor n(k-a)/w\rfloor$ copies of the larger endpoint, and the smaller endpoint elsewhere, raising a single remaining size by $r=n(k-a)\bmod w$ when needed. Thus

$$
 0\le n[R(k)-R_n(k)]\le
 D(a)+\frac r w[D(b)-D(a)]-D(a+r)
 \le \frac{r(w-r)}{w}\le\frac{m}{4}.
$$

The third inequality follows from monotonicity and the unit bound on increments of $D$, by maximizing over $D(b)-D(a)$ between zero and $w$. For a single population of $m$ interchangeable attempts with $m/2$ failures, $m$ even, $D(j)=(j-m/2)^+$. With $k=m/2$ and odd $n$, the loss is $m/4$ in total. Indeed the sum of the convex function $D$ at fixed total size is maximized by moving sizes to 0 and $m$ with at most one intermediate size, which must be $m/2$ here.

**Relation to existing methods.** [Chestnut and Zenklusen, Theorem 13](https://arxiv.org/abs/1511.02484) construct two integral optimizers at a Lagrangian price that straddle an interdiction budget under their structural assumptions. [Bahamondes and Dahan](https://arxiv.org/abs/2301.11541) pass between marginal probabilities and randomized inspection strategies in a capacitated hiding game. Those ideas are close precedents for the arbitrary-probability calculation. The point requiring a separate argument here is the exact upper bound for *each prescribed equal denominator* in (1). The unrestricted envelope on its own would allow fractional weights at every denominator.

## When does the loss repeat?

Fix an integer $k$ strictly between endpoints $a,b$ of a support line $\ell$ for the concave envelope, with $\ell(a)=D(a)$ and $\ell(b)=D(b)$. Write $w=b-a$, $r=k-a$ and $h(j)=\ell(j)-D(j)\ge0$ for $0\le j\le m$. If $D(k)=R(k)$ all denominators work.

On the $w$ residues modulo $w$, from each residue allow a directed step of size $j-a$ and cost $h(j)$ for every $j=0,\ldots,m$. Let $g(s)$ be the shortest path distance from 0 to residue $s$. Every residue is reachable in a single step.

**Theorem 3.** If $nr\ge(w-1)(m-a)$ and $n(w-r)\ge(w-1)b$, then

$$
 n[R(k)-R_n(k)]=g(nr\bmod w). \tag{3}
$$

In particular the total deficit, before dividing by $n$, is eventually periodic with a period dividing $w/\gcd(w,r)$. The conditions hold for $n\ge m(m-1)$.

**Proof.** By (1) the left side minimizes $\sum_i h(j_i)$ subject to the size constraints. Each such vector traces a path to $nr\bmod w$, giving a lower bound by $g$. Conversely take a shortest simple path with $L\le w-1$ steps. Let $s$ be the ordinary integer sum of its displacements before reduction modulo $w$. We have $-La\le s\le L(m-a)$. The hypotheses give

$$
 0\le nr-s\le(n-L)w.
$$

The upper inequality uses $a+w=b$. The difference is a multiple of $w$. Pad with $(nr-s)/w$ steps for size $b$ and fill the rest with steps for size $a$, all at zero cost. This gives exactly $n$ sizes with total $nk$.

### The last possible exception

**Theorem 3a.** The path bound can be made sharp. Put
$$
 B_m=\max\{0,(m-2)(\lfloor m/2\rfloor-1)-m\}.
$$
For every nondecreasing integer table $D(0),\dots,D(m)$ with increments at most one, every integer capacity $k$ strictly between contacts $a,b$ as in Theorem 3, and every $n>B_m$,
$$
 n\Lambda(k)-T_n(k)=g(nr\bmod w).
$$
Here $\Lambda$ is the upper concave envelope of the table and $T_n$ is the right side of (1). Consequently (3) holds for all such denominators in every totally unimodular report system. For each $m\ge6$ some **two-by-two** report system first enters the periodic regime at exactly $B_m+1$. For $m\le5$ there are no exceptions. The optimal universal leading coefficient for the transient is $1/2$.

#### Controlling shortest paths

Use $w=b-a$, $r=k-a$ and the support slope $\lambda$. Only $0<\lambda<1$ and $w\ge2$ need consideration. In the other cases there is no interior capacity or all the intermediate values are on the segment. Select a shortest residue path with the fewest steps. Write its step labels as $j_1,\dots,j_L$ and its ordinary displacement as $s=\sum_i(j_i-a)$. Any reordering has the same cost and endpoint, so any subset can be replaced by a cheaper path or an equally cheap shorter path if available.

Call $+1,-1$ the two neighboring residues. Every path of residue $+1$ has nonnegative cost congruent to $\lambda$ modulo one, because $w\lambda$ is an integer. Direct label $a+1$ costs exactly $\lambda$. For residue $-1$ the corresponding cost is $1-\lambda$ at $b-1$. Thus any neighboring step may be replaced by the corresponding direct label. No subset of two or more steps can have a neighboring residue. No nonempty subset has residue zero. There can be at most one neighboring step. Two opposite ones cancel, while two equal ones are replaced by label $a+2$ or $b-2$, whose cost is at most twice that of the corresponding neighbor by the increment bounds.

Delete the neighboring step if present. The partial sums of the remaining sequence, including zero, are distinct nonadjacent vertices of the cycle of $w$ residues. Thus with $u=\lfloor w/2\rfloor$ the remaining length is at most $u-1$. Moreover, if label $a+1$ is present then **every other label equals $m$**. Otherwise a label $j<m$ and $a+1$ would combine into $j+1$ at no larger cost. Similarly $b-1$ forces all others to equal zero. These arguments hold also at $w=2$ by choosing either direct representative.

#### Fitting the path into the menu

The padding proof of Theorem 3 only requires $nr\ge s$ and $n(w-r)\ge Lw-s$. Failure of the first condition forces $n\le nr\le s-w$ by congruence. The second is the reflected version, with labels $m-j$ and table $D'(i)=i-D(m)+D(m-i)$. Reflection preserves the increment bounds and the costs and sends $s$ to $Lw-s$. We therefore bound $s-w$ whenever it could be positive. Use $t=\lfloor m/2\rfloor$.

**Widths $m$ and $m-1$.** If $w=m$ or $m-1$, all labels outside the segment have neighboring residues and were replaced. An inside label other than a neighbor contributes at most $w-2$. A neighboring label occurs only alone. Thus, apart from a single direct neighbor,
$$
 s-w\le(w-2)(u-1)-w\le B_m .
$$
The final inequality follows by checking the two parities. For $w\le5$ in this case, $s<w$.

**Shorter widths.** Suppose $w\le m-2$. A path containing $b-1$ has $s\le w-1$. In all other cases,
$$
 s\le(u-1)(m-a)+1,
$$
where the extra one is allowed only for label $a+1$. If $u\le t-2$, this gives $s-w\le m(t-3)+1-w\le B_m$.

**Width $m-2$.** For $w=m-2$ we have $u=t-1$. The bound without the extra one is $s-w\le m(t-2)-(m-2)=mt-3m+2$, enough even with the extra one when $m$ is odd. For even $m$, a path needing the extra one must start with $a=0$, include $a+1$, and have exactly $u-1$ further labels $m$. Its residue is $1+2(u-1)=w-1$, impossible for a shortest path of length at least two. A single neighbor always fits.

**One remaining parity.** The only remaining case is odd $m$ with $w=m-3$ even and $u=t-1$. Without the extra one, $s-w\le mt-3m+3=B_m$ when $m\ge7$. With it, a violation requires $a=0$ and $u-1$ further labels $m$. Removing the neighboring step leaves exactly $u$ nonadjacent partial sums in an even cycle of length $2u$. They must alternate around the cycle, so all are even since they include zero. The first displacement $m\equiv3\pmod w$ is odd. Again this is impossible unless there is only the neighbor, which fits.

For $m\le5$ one has either the first case or $w\le3$. At width two or three every nonzero residue is a neighboring one. The two padding inequalities now hold for $n>B_m$.

#### Two report categories per judge attain the bound

Let $m\ge6$, $t=\lfloor m/2\rfloor$, and $k=1$. The first judge has a positive row of $m$ eligible entries and a negative row of two ineligible entries. The second judge has two categories. The cell capacities and marginal failures are
$$
 \begin{array}{c|cc|c}
 &1&2&\text{failed}\\\hline
 +&m-2&2&t\\
 -&1&1&1\\\hline
 \text{failed}&t&1&
 \end{array}
$$
Thus all $t$-subsets of the positive row with at most one member in the second cell are possible. The deterministic table is
$$
 D(j)=\max\{0,\ j-(m-t),\ \min(j,m-2)-(m-t-1)\}.
$$
Indeed a list containing $x$ entries of the first cell and $y$ of the second leaves $m-2-x+\min(1,2-y)$ available for unreviewed failures. Fill these first, then optimize over $x+y=j$.

The line $tj/m$ supports $D$ at $0,m$. If $m=2t$, it also touches at $m-2$ and nowhere else. Equality at denominator $n$ requires a nonnegative integer combination of $m$ and $m-2$ summing to $n$. For $B_m=(t-1)(m-2)-m$, the number of copies of $m-2$ would have to be congruent to $t-1$ modulo $t$, already requiring more than $B_m$ slots. The eventual residue cost is zero, unattainable at $n=B_m$.

If $m=2t+1$, scale the costs by $m$. Label $m-2$ costs one. Every label except $0,m-2,m$ costs at least $t$. This follows from the two linear pieces up to $m-2$ and the separate value at $m-1$. To reach the residue of $B_m$, the shortest cost is $t-1$, using $t-1$ copies of $m-2$ and possibly zero-cost labels. Indeed, fewer copies alone cannot have that residue since $m-2$ is coprime to $m$, and adding a label of cost at least $t$ is too costly. Again their ordinary sum exceeds $B_m$, so (3) fails at that denominator.

In either case the failure of (3) is a discrepancy from an eventually periodic sequence. Periodicity beginning at or before that denominator would repeat the discrepancy after a common multiple of the two periods, contradicting the upper bound.


#### Relation to earlier methods and checks

The residue calculation itself is a classical group relaxation. The two constraint columns for the endpoint counts are $(1,a)$ and $(1,b)$. Dropping nonnegativity of their coefficients leaves one congruence modulo their determinant $w$. See [Gomory (1965)](https://doi.org/10.1073/pnas.53.2.260) and [Hoşten and Thomas, introduction](https://arxiv.org/abs/math/0106031). With $k=1$ and $a=0$, zero-size padding makes the value calculation a one-dimensional unbounded knapsack problem. [Hu, Landa and Shing](https://doi.org/10.1007/978-3-540-76796-1_10) review the onset of periodic optimal solutions in that problem. The result here concerns the exact worst last exception over unit-increment tables and its realization under two-by-two reports.

The [exact checks](robot/transient.py) compare all supporting pairs and integer interior capacities through $m=10$ with direct attainable totals. They test both sharpness constructions through $m=64$. See [saved counts](robot/transient.json).

### The distinction on 389 accepted robot attempts

With $k=39$ and task-by-verdict reports the adjacent supporting points are $(15,11)$ and $(81,42)$. The slope $31/66$ permits no intermediate integer point of contact. There are no further contacts outside this segment, as checked from the full table. Thus $R(39)=245/11$, attained by equal menus exactly at multiples of eleven. The first such construction uses seven lists of size 15 and four of size 81, followed by cyclic redistribution into eleven lists of size 39. **No inspector ever reviews more than 39.** With twelve tickets the optimum is $263/12$. The loss is $47/132$ in expected catches. The denominator eleven comes from the report and capacity.

**A full formula for this batch.** Let $c_i$ be the sequence
$$
 (0,47,28,31,45,26,62,43,13,49,30)
$$
indexed from zero. Then
$$
 11nR_n(39)=245n-c_{n\bmod 11}-11{\bf1}\{n\in\{1,4\}\}.
$$
The shortest-path lower bound on total loss gives $c_{n\bmod11}/11$ for every $n$. The [exact budget calculation and path witnesses](robot/residues.json) verify equality at all eleven sizes from 5 through 15 and give the first four values by direct calculation. Appending an exact eleven-ticket menu gives equality at all larger sizes by induction. Thus the periodic loss regime starts at five for this batch. A multiple of eleven is necessary for zero loss because $245/11$ is in lowest terms.

## Computation and complexity

**Computing the envelope.** On a two-judge graph fix $0\le t\le1$. The quantity $\max_j[D(j)-tj]$ equals

$$
 \min_{0\le y\le1,\ Ay=b}\sum_{e\in P}(y_e-t)^+. \tag{4}
$$

Replace each eligible edge by parallel pieces with capacities $t$ and $1-t$ at costs zero and one. Keep other edges at cost zero with unit capacity. For an edge with potential difference $u_e$, the dual subtracts $t u_e^++(1-t)(u_e-1)^+$ on eligible edges and $u_e^+$ elsewhere. An integral optimum for the potentials exists since the costs are integral and capacities enter only the dual objective. At an integer difference the eligible subtraction is $u_e^+-(1-t){\bf1}\{u_e\ge1\}$. This gives exactly the maximum of (2) less $t|S|$ over lists by choosing every eligible positive difference. A fractional minimizer in (4) gives an upper bound for every $k$ by $kt$ plus (4). It is a mixture of assignments by integrality of the original polytope.

Start with the endpoint values at zero and $m$. If total catch on eligible entries is uncertain, compute $D(m)$ by one minimum-cost flow. At the slope joining two known supporting points, (4) either certifies their segment or inserts a strictly higher point of intermediate size. Recurse on the two subintervals. There are at most $m-1$ insertions. The code uses integer capacities after multiplying by the slope denominator. A residual improvement changes the integral objective by at least one. The scaled total cost per call is at most $m^2$. This is polynomial in the number of individual attempts. It need not be polynomial in a compressed listing of very large multiplicities.

**Theorem 4.** For every *fixed* $n\ge1$, testing $R_n(k)\ge 1/n$ is NP-complete even for two judges, all entries eligible and a feasible assignment supplied. A menu is a certificate, verified by minimum-cost flow.

**Proof.** Reduce [Zenklusen's unit bipartite matching interdiction problem, Theorem 4](https://arxiv.org/abs/0804.3583), also [published in Discrete Applied Mathematics](https://doi.org/10.1016/j.dam.2010.06.006). Given a simple bipartite graph with left and right sizes $l,r$, can deleting at most $k$ edges leave maximum matching size at most $K$? We may assume $k$ is at most its number of edges and the original graph has a matching of size $K+1$. The already-yes cases can be recognized by matching and mapped to a fixed yes instance.

Make $n$ parallel copies of each original edge. Give each original vertex prescribed failure degree one. Add a dummy right vertex of degree $l-K-1$ and a dummy left vertex of degree $r-K-1$. Join each original vertex to the opposite dummy with $nk+1$ parallel edges. The dummies are not joined. Each feasible assignment uses exactly $K+1$ original-edge copies projecting to a matching. Any such matching extends by routing the uncovered vertices to the dummies, providing an explicit initial assignment.

If deletion succeeds, each list reviews a distinct copy of every deleted edge, padding as needed. Every feasible matching meets the deletion set and at least one reviewed copy is a failure across the menu. Conversely at most $k$ original edges can have every copy covered across $nk$ slots. If deleting them leaves a matching of size $K+1$, assign failures to unreviewed copies and unreviewed dummy edges. This avoids the entire menu. The expansion is polynomial for each fixed $n$. The proof explains why the arbitrary-probability calculation need not solve the finite-menu problem.

**Small number of categories.** With only task and verdict counts, each task has a two-by-two table. Once the failure count in the both-positive cell is fixed, the other three failure counts follow from the margins. Enumerate its possible integers and all budget splits between the two A-positive cells. In a cell of size $c$ with $f$ failures, a fixed subset of size $s$ catches at least $(s+f-c)^+$, attained by filling unreviewed slots first. Minimize the sum jointly over the free integer, then maximize over splits. Combining tasks by dynamic programming yields $D(0),\ldots,D(m)$. A second dynamic program applies (1). Only the report constraints factor by task. No probabilistic independence is required.

## What changes with a third report?

An attempt now links one category from each of three judges. Merely preserving exact separate margins allows any nonempty family of hidden failure sets of a fixed size on the eligible entries. This is true even with one positive category for the first judge and all other first-judge categories negative. Unique scores within each judge's positive or negative range can implement any number of categories.

**Proposition 5.** For any nonempty family $\mathcal H$ of $d$-element subsets of $m$ labels, $0<d<m$, a three-report system has precisely $\mathcal H$ as its feasible failure sets on the first judge's positives. It uses $m+3(m-d)|\mathcal H|$ entries.

Use one positive row $A$ of failure degree $d$ and one negative auxiliary row $A'$ of degree $m-d$. Give each eligible entry the form $(A,B_i,C_i)$. Every second- and third-judge vertex has degree one. For each $H\in\mathcal H$ enumerate its complement as $i_1,\ldots,i_{m-d}$. Introduce private negative rows $U_j$ of degree one and private columns $V_j,W_j$ for this $H$. Add, with cyclic indices,

$$
 (U_j,B_{i_j},W_j),\qquad(U_j,V_j,W_{j+1}),\qquad(A',V_j,C_{i_j}).
$$

The row $U_j$ selects its first or second triple to fail. Exactly one use of each $W_j$ forces the same selection around the cycle. If the first triple is chosen throughout, the third is also required throughout since every $V_j$ needs a failure. Otherwise the second triples consume all $V_j$. The degree of $A'$ thus activates exactly one $H$. Its complement uses all corresponding $B_i,C_i$, leaving exactly the entries in $H$ to fill the positive row. Each choice works.

**Counterexample.** Label the six eligible entries 1 through 6. The five hidden pairs are

$$
 \{1,2\},\ \{1,3\},\ \{2,3\},\ \{4,5\},\ \{4,6\}.
$$

Then $D(0),\ldots,D(6)$ are $0,0,0,1,1,1,2$. Three entries are necessary to hit every pair and all six to contain every pair. The concave envelope at budget one gives $1/3$. A five-ticket plan inspecting $1,2,3,4,4$ one at a time guarantees $2/5$. To see optimality give the three triangle edges probability $1/5$ each and the last two pairs probability $1/5$ each. No entry has failure probability above $2/5$. In fact (1) would give only $1/5$ with five tickets. Both the finite formula and its envelope can fail.

### Even a fixed consensus policy can become hard to assess

**Proposition 6.** With three reports and a known feasible assignment, maximizing failures in the all-positive cell is NP-hard. The statement already holds for three-partite systems with one failure per report category. For a nonempty all-positive cell the denominator of the failure share is fixed.

Reduce three-dimensional matching on three parts of equal size, restricting to nonempty triple systems. Use each original triple as an all-positive attempt. Give each original vertex two private negative copies in the other two parts. Add the fallback triple containing that vertex and its two copies. For every original triple add two all-negative triples formed by cyclically permuting its three vertices into the other parts using those copies. Require failure degree one everywhere. Taking all fallback triples as failures gives a feasible assignment. All-positive failures must form a matching. Conversely any matching extends by failing its original triples and their two cyclic companions, then using fallback triples for all uncovered vertices. The maximum number of all-positive failures is exactly the maximum matching size. The decision version belongs to NP by direct verification. For the classical hardness source see [Karp, Reducibility among combinatorial problems](https://doi.org/10.1007/978-1-4684-2001-2_9).

These are worst-case reductions. A third real report can only narrow a fixed identification interval if all earlier constraints are retained and the objective stays fixed. Computational complexity concerns evaluating the narrower interval.

**Earlier three-way results.** [De Loera and Onn](https://arxiv.org/abs/math/0207200), Theorems 1.1, 1.3 and 1.4, study bounded one-marginal tables, their relation to three-dimensional matching and the difficulty of testing entry values under feasible two-marginal data. Their [broader universality theorem](https://doi.org/10.1137/040610623) represents rational polyhedra by three-way transportation programs. The constructions here impose specific eligibility conditions, binary labels, and separate one-judge counts. Proposition 6 also supplies a feasible assignment while restricting the objective to the all-positive block.

## How wrong can the two-report formula be?

**Theorem 7.** Write $T_n(k)$ for the right side of (1), in total catches. With $N=nk$, $n,k,d\ge1$ and at most $d$ eligible failures per assignment, the following is sharp for **every** triple $(n,k,d)$.

$$
 T_n(k)\le nR_n(k)\le
 \min\{d,n,\lceil N/4\rceil\}\,T_n(k).
$$

The upper bound holds for any nonempty family of binary hidden assignments. Equality on the right with positive value is possible using only separate failure counts from three reports, with precisely the first judge's positives eligible. The same construction works if eligibility requires unanimous positive verdicts. When $d\ge n\ge4$, four reviews per draw is the smallest capacity at which the full factor $n$ can occur.

### Upper bound

Cyclic redistribution gives the lower inequality without any matrix assumption. For an optimal menu put $v=nR_n(k)$, $s=T_n(k)$ and let $x_1\ge\cdots\ge x_z>0$ be inclusion counts on the union $U$ of the lists. They sum to $N$ and are at most $n$. As $k\le z\le N$, the size $z$ can be padded with $n-1$ more sizes to sum to $N$, so $D(z)\le s$. Some assignment therefore fails on at most $s$ members of $U$. Thus $v\le ns$, and also
$$
 v\le\sum_{i\le\min(s,z)}x_i.
$$
For a second bound take the $n$ level sets $U_i=\{e:x_e\ge i\}$, whose sizes sum to $N$. Every failure assignment of total catch at least $v$ has an eligible failure of count at least $\lceil v/d\rceil$ when $v>0$. Hence each of the first $\lceil v/d\rceil$ sets guarantees a catch, giving $v\le ds$.

This handles $s=0$ or $n=1$. Write $Q=\lceil N/4\rceil$. The bound $v\le Qs$ follows from $v\le N$ if $s\ge4$.

Suppose $1\le s\le3$ and $n\ge s+1$. Put $t=\lfloor N/(s+1)\rfloor\ge1$. If any set of at most $t$ entries guaranteed one catch, $s+1$ copies of its size, padded to $n$ sizes summing to $N$, would give $T_n(k)>s$. Thus $z>t$, and some assignment avoids failures on the top $t$ entries. Hence
$$
 v\le N-\sum_{i\le t} x_i.
$$
For $s=1$ this gives $2v\le N-t+1=\lceil N/2\rceil+1$, so $v\le Q$. For $s=2$ and $N\ge6$, $t\ge2$ gives $2v\le N$, so $v\le2Q$. When $s=2$ and $3\le N\le5$, use $v\le N-x_1\le N-v/2$, hence $v\le\lfloor 2N/3\rfloor\le2Q$. For $s=3$ the same argument gives $v\le N-v/3$, hence $v\le3Q$.

It remains to check $2\le n\le s\le3$. For $n=3$, either $k\le2$ and $v\le3k\le3Q$, or $Q\ge3$. For $n=2$ capacities at least three have $Q\ge2$ and capacity one has $v\le2\le s$. Only $k=2$ needs discussion. With four slots, $v\le2$ gives $v\le s$ immediately. A value of $v=4$ requires every reviewed entry to fail on every assignment and gives $s=4$. If $v=3$, four distinct entries give $D(4)\ge3$, and two distinct entries give $D(2)\ge2$. With three distinct entries the repeated entry must always fail and at least two of the three must fail, giving $D(1)+D(3)\ge3$. Thus $v\le s$ also here.

### Construction attaining the bound

Write $q=\min(d,n,Q)$. For $q=1$ take one fixed assignment with exactly $d$ failures on $\max(k,d)$ eligible entries. The guarantee is $n\min(k,d)$ in either calculation, and distinct categories can fix each entry. For $q\ge2$, use disjoint sets $A$ of $N-q$ entries, a center $c$ and $h=2q-2$ groups $B_i$ of size $q-1$. The possible eligible failure sets are
$$
 \{H\subseteq A:|H|=q\}
 \qquad\text{and}\qquad
 \{\{c\}\cup B_i:1\le i\le h\}.
$$
Give $c$ inclusion count $q$ and each member of $A$ count one. Cyclic redistribution produces $n$ lists of size $k$ with total catch $q$ on every assignment. In fact $R_n(k)=R(k)=q/n$. If expected reviews in $A$ are at most $(N-q)/n$, averaging over its $q$-subsets gives expected catch at most $q/n$ on some assignment. Otherwise fewer than $q/n$ expected reviews are outside $A$, bounding the catch on each $\{c\}\cup B_i$.

A deterministic list guaranteeing one catch requires at least $N-2q+1$ entries of $A$ and one outside. These $N-2q+2>N/2$ entries suffice by choosing $c$. To guarantee two catches needs $N-2q+2$ entries of $A$ and at least $h+1=2q-1$ outside. Indeed, a list with $c$ needs one entry per group, and a list without it needs two per group. The total exceeds $N$. Two positive lists together also exceed $N$, so $T_n(k)=1$.

#### A polynomial three-report realization

Proposition 5 suffices for existence, but the family itself can be exponentially large. The following report system uses only $2N+8q^2-12q+3$ entries. For each eligible label $i$ include $(P,V_i,W_i)$, with $P$ the only positive first-judge category. The original $V_i,W_i$ may all be marked positive. Include $(P',V_i,W_i)$ for each $i\in A$. For each star set $\{c\}\cup B_j$ use the same private cycle as in Proposition 5 with these $q$ labels in place of a complement, and $P'$ as the auxiliary row. Give $P$ degree $q$, $P'$ degree $N-2q+hq$, and $V_c,W_c$ degree $h$. All other degrees are one.

Let $w_j=1$ if cycle $j$ uses its first and third triples, and zero if it uses only the second ones. Then each eligible indicator on $B_j$ is $1-w_j$, and the indicator at $c$ is $h-\sum_j w_j$. Hence either every cycle is active, permitting precisely any $q$ failures on $A$, or exactly one is inactive, forcing its entire star set and no failures in $A$. The auxiliary row has the prescribed degree in both cases. Each claimed assignment extends by these choices. All added entries are negative on the first report.

The construction already has exactly $q$ eligible failures in every assignment. To enforce exactly $d$ when $d>q$, add $N+d-q$ eligible labels with distinct new pairs of categories $V_i,W_i$. Include both $(P,V_i,W_i)$ and $(P^{\prime\prime},V_i,W_i)$ for each. Give these new second- and third-judge categories degree one and the new negative row $P^{\prime\prime}$ degree $N$. Raise the degree of $P$ to $d$. This permits exactly $d-q$ additional failures, placed arbitrarily and independently of the original assignment. They can avoid the entire union of any $n$ lists, which has size at most $N$. Hence both $T_n$ and $R_n$ remain unchanged. The identity $R=R_n$ above is for the original construction before this optional padding.

### Relation to other cover decompositions

View a hidden failure set as an edge of a hypergraph. Menu counts guaranteeing total catch $v$ form a vertex cover of order $v$. A list is a binary cover at its own guaranteed order. [Bayati and Rahmati, Section 2](https://arxiv.org/abs/1110.6007) compare the algebras generated by general and squarefree covers, including graph obstructions involving odd cycles. Here we optimize the total order over exactly $n$ binary parts with $N$ slots in all, and their aggregate incidence vector need not equal that of any prescribed menu.

The [factor checks](robot/factor.py) enumerate integer inclusion patterns through $N=16$ and test a bounded failure count through $N=10$. To test one pattern $x$ and target $v$, enlarge the hidden family to all assignments meeting $x^\top y\ge v$, imposing the failure cap if applicable. This cannot strengthen the deterministic guarantees. Removing unreviewed entries also cannot increase the best table total, because the original population permits the smaller population's lists. To optimize a deterministic subset for this enlarged family, take the heaviest entries first. If a lighter reviewed entry is exchanged with a heavier unreviewed one, a violating assignment for the new subset either also violates the old one or can be made to do so by moving a failure from the lighter to the heavier entry. At each subset size the minimum guaranteed catch is then the smallest number of hits allowing the weight threshold, computed by taking the highest weights within the two parts. The [record](robot/factor.json) includes direct subset comparisons and sixteen reconstructions of the three-report extremal families.

## Audit trail and scope

The [ticket calculation](robot/tickets.py) includes direct enumeration of short menus. The [three-way construction](robot/third.py) tests all nonempty uniform families on two through four labels and all 256 triple systems with two vertices per part. See the [robot study](ROBOT.md) for independent endpoint checks and exact plans. An additional [enumerator](robot/factor.py) checks the factor on finite inclusion patterns and reconstructs sixteen small three-report instances. The [matrix checks](robot/generic.py) include columns with three nonzeros, beyond the usual vertex-edge incidence form. The [independent period checks](robot/cyclic.py) use bit sets to combine attainable sizes and values. The numerical tests probe the proofs and cannot establish their general validity.

The methods use standard network integrality, duality, and decomposition arguments. The hard fixed-denominator decision is a transfer from matching interdiction. The main candidates for independent review are the sharp factor outside the two-report setting and the exact loss formula with the exact worst last exceptional denominator. The denominator identity applies existing decomposition tools to inspections. A priority claim would require a fuller comparison with integer decomposition, interdiction games and contingency-table theory.
