# Computing how much of the baseline survives a reversal

Use the [retention problem](COVERAGE.md). A common deterministic rule admits a lower set of resource vectors. We want the largest number of B successes it can retain while A leads by at least $g$ successes. The linked inputs explicitly list each unit observation. Failures can be omitted since they earn zero regardless of the rule. No task-specific exceptions or nonlinear costs of a scoring policy are permitted.

## From all deterministic scores to every mixture

For each attainable B count $b$, let $V(b)$ be the largest possible A count when exactly $b$ B observations earn credit. Then $D=\max\{b:V(b)\ge b+g\}$. The maximum retained count under arbitrary randomization is the rightmost point on the upper concave envelope of $V$ with ordinate at least $b+g$. Indeed replacing a set by the best set at its B count never reduces the lead. The convex hull of the remaining pairs describes the upper boundary. Either one rule suffices or two points on a supporting segment give an optimal lottery. For $L$ equally likely choices use the $L$-fold maximum convolution of $V$ with target total lead $Lg$. The following statements concern explicitly listed observations. A compressed histogram with binary multiplicities has a different input size.

**Proposition R3.** With one resource, sorting and a scan suffice. For two resources an exact deterministic table with witnesses can be computed in $O((n+m)\log(n+m)+XY(m+1))$ time after grouping, where $X,Y$ are the numbers of distinct coordinate levels. Arbitrary randomization is polynomial for any dimension.

**Proof.** For one coordinate the lower sets are exactly complete prefixes of the successive blocks of equal costs. For two coordinates, process first-coordinate levels from largest to smallest. At each level a lower set admits a prefix of the second-coordinate levels. The admitted height cannot decrease as the first cost decreases. Write $a_i(j),b_i(j)$ for the cell counts on level $i$ through height $j$, including height zero.

Let $F_i(j,b)$ be the best A count after $i$ levels with total B count $b$ and final height at most $j$. The empty table has value zero for $b=0$ and is infeasible otherwise. The update is

$$
 F_i(j,b)=\max\{F_i(j-1,b),\ a_i(j)+F_{i-1}(j,b-b_i(j))\}.
$$

An impossible choice has value $-\infty$, including the first term when $j=0$. The two options use a smaller height or exactly $j$. Their maximum proves the recurrence. Two layers of scores suffice. A further bit per state records which predecessor to use. The supplied code uses one byte per choice.

For a fractional rule, keep one variable in $[0,1]$ at every distinct observed vector. Impose $p_i\ge p_j$ whenever $i$ costs weakly less than $j$ in every coordinate. The mean lead and retained credit are linear. The upper-level sets of this solution give an equivalent distribution on deterministic rules. This is a rational linear program of polynomial size. $\square$

**Precedent.** The lower-set formulation overlaps with red-blue partially ordered knapsack. The two-coordinate recurrence is a direct implementation of the ordered-prefix idea. [Kolliopoulos and Steiner](https://cgi.di.uoa.gr/~sgk/papers/pok-web-version.pdf), Sections 2–3, give pseudopolynomial algorithms for dimension two, discuss red-blue instances and record hardness of more general orders. We read those sections. See also the [conference record](https://doi.org/10.1007/3-540-45749-6_54). In our exact-count version an upper budget alone would lose relevant states. Having $b$ as large as possible is part of the objective. The computational distinction of interest is the fixed-coordinate construction below together with the unit lead and fixed retained fraction.

## Four coordinates suffice for hardness

**Proposition R4.** With four integer resources, deciding whether a single common monotone rule can credit at least half of B's successes and put A ahead by at least one success is strongly NP-complete. This holds with no ties in any individual coordinate among successes. A starts with fewer successes than B.

**Proof.** A proposed subset of successful records can be checked for downward closure and the two counts in polynomial time. For hardness start from [CLIQUE](https://doi.org/10.1007/978-1-4684-2001-2_9) on a simple graph and a desired size $k\ge4$. Smaller fixed sizes can be decided directly. We can assume $k$ is at most the number of vertices.

**Step 1. A bipartite graph.** Let $q=\binom{k}{2}$, $K=k+q$ and $Q=2q$. Form the bipartite incidence graph with the original vertices on the left and the original edges on the right. Add $K$ isolated vertices on the left. There is a $K$-vertex set inducing at least $Q$ edges precisely when the original graph contains a $k$-clique.

A clique uses its $k$ vertices and its $q$ edge vertices. Conversely suppose $i$ vertices are on the left. For $i>k$ there are fewer than $q$ right vertices and each has degree two. For $i<k$, at most $\binom{i}{2}$ right vertices have two selected neighbors. Thus the count is at most $K-i+\binom{i}{2}<2q$, where $\binom{k}{2}-\binom{i}{2}>k-i$ for $k\ge4$. For $i=k$ every one of $q$ right vertices needs two selected neighbors. This forces a clique.

**Step 2. A unit-credit comparison.** Let the incidence graph have $N>K$ vertices and $F$ edges. Set $z=F+Q+2$. Every vertex has $z$ B records. Give each edge one A record which requires all $z$ records at each endpoint. Give A another $zK-Q+1$ cheap records. Initially the target B credit is $h=zK$. The total number of successes in A is strictly less than in B since $z(N-K)+Q-1>F$.

Admitting a set meeting the target and the lead requires at least $Q$ edge records, even if every cheap A record is credited. Edges using more than $K$ endpoints force at least $z(K+1)$ B records, more than the total A supply. Thus a feasible rule identifies a solution to Step 1, extending by isolated or unused vertices if necessary. Conversely a solution gives a rule admitting the cheap A block, $zK$ B records and at least $Q$ edge records.

**Step 3. Make the target one half.** Add $T=\max(0,2h-zN)$ very costly B records. They require all original records and can never help a reversal. Place $P=zN+T-2h$ extra A and $P$ extra B records below the whole original instance. B now has $zN+T+P=2(h+P)$ records. Counting only cheap padding cannot reach $h+P$. Every feasible rule therefore includes the balanced padding, leaving the original target $h$ and unit lead unchanged.

**Step 4. Four resources, all ranks distinct.** Denote the two side sizes by $p$ and $s$, and number each side from one. The vertex and edge costs before separating ties are

$$
 \begin{array}{ll}
 \text{left }i &(i,p+1-i,0,0),\\
 \text{right }j &(0,0,j,s+1-j),\\
 \text{edge }ij &(i,p+1-i,j,s+1-j).
 \end{array}
$$

An edge dominates exactly its two endpoints among vertices, and distinct edges are incomparable. Padding has vector $(-1,-1,-1,-1)$, cheap A records have all coordinates zero, and top padding has all coordinates greater than $N$. Sort each coordinate separately, breaking every tie in the same record order, with bottom padding first, then cheap A, vertex blocks, edges and top padding. Use the resulting ranks as integer coordinates. Incomparabilities are preserved by the strictly opposing coordinates. The desired prerequisite pairs retain their order. Each group of copies becomes a chain. Including a partial vertex block without buying a dependent edge cannot circumvent the argument in Step 2. All counts and ranks are polynomial, as required. One can add enough unsuccessful opportunities to equalize the two trial totals. $\square$

The four-resource construction does not decide the case of three coordinates. The [geometric checks](motion/hardness.py) compare the incidence test with direct clique enumeration for all labeled graphs on four or five vertices at the indicated clique sizes. They cover 2,112 graph and size pairs, of which 68 are positive, and check the ordered coordinates in 188 constructions. See the [record](motion/hardness.json). These finite checks accompany a proof. They are insufficient to establish hardness alone.

## Numerical certificates

The [solver](motion/retain.py) calculates scalar, two-coordinate and rectangular scores on the [simulated manipulation panel](MOTION.md). The [second implementation](motion/review.py) sweeps the opposite coordinate and uses a bit vector indexed by $a+(n+1)b$ to track **every** attainable pair. Its output verifies the entire upper table. The [rules](motion/rules.json) supply explicit cutoffs or staircases for each nonempty solution, plus probabilities and endpoints for randomized rules. Each supporting-line inequality is verified against [every retained count](motion/retained.csv). Fixed rectangular gates are a subclass. A lottery of rectangles need not be a rectangle.
