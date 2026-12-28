# A linear bound for quartet closure under a five-taxon rule

**Supplementary proof draft · 28 December 2026**
[Manuscript](phylogenetics.tex) · [Earlier palette construction](LINEAR_BOUND.md) · [Odd palette counts](ODD.md) · [Sources](SOURCES.md)

Li and Long [Problem 7.3, version 1](https://arxiv.org/abs/2606.06905v1) ask whether the internal edges of a binary phylogenetic tree can be partitioned into the minimum number of blocks of bounded size so that the displayed characters give all tree quartets by semidyadic closure. The preprint does not specify the inference rule in the question. We give a result with an explicit rule. Its application to Problem 7.3 is conditional on the intended closure allowing the inferences below.

## Statement and convention

For an unrooted binary phylogenetic tree $T$ with $n$ labelled leaves, let $Q(T)$ consist of all quartets $ab\mid cd$ displayed by $T$. This means that some edge separates the pair $a,b$ from the pair $c,d$. Order within either pair and order of the two pairs are immaterial. Deleting a block of internal edges gives a character whose states are the leaf sets of the resulting components. Take as initial quartets all $ab\mid cd$ for which some character has $a,b$ in one state and $c,d$ in a different state.

Use the following rule on five distinct taxa, with arbitrary relabelling.

$$
 ab\mid cd,\quad ac\mid de
 \quad\Longrightarrow\quad
 ab\mid ce,\quad ab\mid de,\quad bc\mid de. \tag{F}
$$

Indeed the two premises determine the five-leaf tree with cherries $a,b$ and $d,e$ and middle leaf $c$. The three conclusions are its other quartets. One can see this by adding $e$ to the four-leaf tree $ab\mid cd$. The second premise requires attachment on the pendant edge to $d$. Thus taking the smallest superset closed under (F) never produces a quartet outside $Q(T)$. No rule for two premises having a common pair on the same side is assumed.

**Proposition.** Let $k=r-1\ge1$ and $W=n-3$. If $W\ge17k+1$, the internal edges of $T$ can be partitioned into exactly $\lceil W/k\rceil$ nonempty blocks of at most $k$ edges whose initial quartets have closure $Q(T)$ under (F).

We use the sibling coloring from the earlier [linear bound](LINEAR_BOUND.md). Its additional restriction makes the hypotheses of the closure argument easy to verify. The [equitable manuscript](phylogenetics.tex) uses a different coloring. The present proposition does not assert quartet closure for that coloring.

## 1. Adding a sibling

If $Y$ is a set of taxa, write $T|Y$ for their spanning subtree with degree-two vertices suppressed. Its quartets are precisely those of $T$ on $Y$.

**Extension lemma.** Suppose the closure contains $Q(T|Y)$, where $|Y|\ge3$, and $T|(Y\cup\{y\})$ is obtained by adding $y$ as a sibling of $x\in Y$. Let $P,Q$ be the two sets of leaves in the other directions at the neighbor of $x$ in $T|Y$. One quartet $xy\mid pq$, with $p\in P,q\in Q$, suffices to obtain all quartets on $Y\cup\{y\}$.

For $p'\in P\setminus\{p\}$ we have $xq\mid pp'$. Together with $xy\mid qp$, rule (F) gives $xy\mid qp'$ and $xy\mid pp'$. By symmetry we can vary the representative in $Q$ as well, so we have $xy\mid uv$ for every $u\in P,v\in Q$. With these representatives available, the same argument gives the quartets with $u,v$ in either one of $P,Q$. Finally, for a quartet $xu\mid vw$ on $Y$, apply (F) to $xy\mid uv$ and $xu\mid vw$ to obtain $yu\mid vw$. This covers every quartet using $y$.

## 2. The coloring condition

Root the internal tree at a cherry parent and orient its edges away from this root. Partition the colors into palettes and assign a palette to each vertex having outgoing edges. Require adjacent such vertices to have different palettes. Give all edges outgoing from a vertex distinct colors of its own palette. Thus incident edges have different colors and every cut of a color gives components spanned by their taxa.

For a downward edge $e=uv$, let $A_e$ and $D_e$ be the states at $u$ and $v$ after deleting the color of $e$, and let $X_v$ be all descendants of $v$ among the taxa. In particular $D_e\subseteq X_v$. We claim that for every distinct $p,p'\in A_e$ the closure contains

$$
 Q\big(T|(X_v\cup\{p,p'\})\big). \tag{1}
$$

We prove (1) with children before parents. Let $B,C$ be the taxon sets of the two branches below $v$. First show that for some fixed $c_0\in C$ and *every* pair $p,p'\in A_e$ we obtain all quartets on

$$
 B\cup\{c_0,p,p'\}. \tag{2}
$$

If $B=\{b\}$ is a single pendant taxon, choose $c_0\in C\cap D_e$. Then the sole quartet $pp'\mid bc_0$ is initial. Such a representative in $C$ exists because the first edge survives the cut and thereafter at most one outgoing edge is forbidden at a vertex.

Otherwise write $f=vw$ for the edge into $B$. The induction hypothesis applies to $f$. We can choose taxa

$$
 a\in A_e\cap A_f,\qquad c_0\in C\cap D_e\cap A_f,\qquad b\in B\cap D_e.
$$

To find $a$, descend from $u$ through the branch other than $e$, taking a pendant taxon immediately if possible. To find $c_0$, descend from $v$ through the branch other than $f$. The two forbidden colors of $e,f$ are in different palettes. The first edge in each search, if internal, has the palette of its sibling and a different color, so avoids both. Thereafter at most one outgoing edge can have a forbidden color at a fork. The path from $v$ to $a$ can also use $e$ because it avoids the color of $f$. Finally $f$ survives the cut of $e$, giving $b$ by avoiding that one color.

By (1) at $f$, we have every quartet on $B\cup\{a,c_0\}$. For each $p\in A_e\setminus\{a\}$, the initial quartet $ap\mid bc_0$ adds $p$ as a sibling of $a$ by the extension lemma. The other two directions at the old neighbor of $a$ contain $b$ and $c_0$, respectively. We now have every quartet on $B\cup\{p,c_0\}$ for each $p\in A_e$, including $a$. A second application, with the initial quartet $pp'\mid bc_0$, gives (2).

By symmetry, for some fixed $b_0\in B$ we have all quartets on $C\cup\{b_0,p,p'\}$ for every pair in $A_e$. Fix one pair. Prune the rooted branch $C$ to the single taxon $c_0$ by successively removing one member of a cherry, keeping $c_0$ whenever it occurs in the chosen cherry. This is possible since a rooted binary tree with at least two leaves has a cherry. Start with (2) and reverse the pruning, attaching one sibling at a time. At every step the quartet needed by the extension lemma is available on $C\cup\{b_0,p,p'\}$. Indeed, all directions lying inside $C$ have representatives among the retained leaves of $C$. A direction leading outside $C$ contains $p$ or $b_0$. This also covers the first insertion when the two other directions lead separately to $B$ and to $\{p,p'\}$. This proves (1). If both child branches are pendant the same argument starts from the single initial quartet.

For the unique edge leaving the root, $A_e$ consists of the two root taxa. Hence (1) gives $Q(T)$.

## 3. Packing the palettes

Put $m=\lceil W/k\rceil\ge18$. A vertex has weight equal to its number of outgoing internal edges. Keep the induced forest of positive-weight vertices and pad it with $mk-W$ isolated vertices of weight one. If $H,L$ count vertices of weights two and one, respectively, then

$$
 2H+L=mk.
$$

Their degrees in the forest are at most three and two, respectively. We will split the vertices into independent sets, each of weight $jk$ for a palette of size $j\in\{2,3\}$. For each set list the outgoing edges at each vertex consecutively, including one placeholder for each padding vertex. Cycle through the $j$ colors along the list. This gives distinct sibling colors and exactly $k$ occurrences of each color before dropping the padding. Since fewer than $k$ placeholders were used in total, all $m$ colors occur.

If $L=2$, ensure the two vertices of weight one are nonadjacent. This is automatic if either is padding. Otherwise they are the root and the unique degree-two vertex of the unrooted internal tree. Reroot at a cherry parent not adjacent to that degree-two vertex. Such a parent exists since there are $H+2$ cherry parents, $H\ge8$, and at most two are adjacent to the specified vertex.

### 3.1. Even number of colors

For $m=2p$, $p\ge8$, pair the $L$ vertices of weight one into nonadjacent pairs. When $L\ge4$, concatenate the paths of their induced forest in path order and match the first half of the list to the second half in order. Matched positions differ by at least two, whereas adjacent vertices are consecutive. For $L=0,2$ the assertion is immediate.

Identify each pair and discard parallel edges. The resulting graph has $pk$ vertices, all representing weight two, and maximum degree at most four. It admits a proper $p$-coloring with all classes of size $k$. Here is an elementary proof for this range. Start with a proper coloring minimizing the sum of squared class sizes, which exists by greedy coloring. Suppose a smallest class has size $t<k$. Draw an arc $A\to B$ between distinct classes if a vertex of $A$ has no neighbor in $B$. Let $\mathcal R$ consist of all classes from which the smallest class can be reached, including that class itself.

Each class in $\mathcal R$ has size at most $t+1$. Otherwise follow a simple path to the smallest class, moving one witnessing vertex along each arc in reverse order of the arcs. Each target has only lost vertices when the move occurs, so the coloring stays proper. The first class loses one vertex and the last gains one, reducing the sum of squares. Since $t+1\le k$ there must be classes outside $\mathcal R$. Every vertex outside has a neighbor in each class of $\mathcal R$, so $|\mathcal R|\le4$. There are more than $(p-|\mathcal R|)k\ge4k$ outside vertices, all adjacent to the smallest class. Its $t$ vertices have at most $4t$ neighbors, a contradiction.

Expanding the pairs now gives $p$ independent sets of weight $2k$. This argument works for any remaining induced forest with the same degree and pairing conditions.

### 3.2. Odd number of colors

For odd $m\ge19$, select an independent set of weight $3k$ for a palette of size three. We show that the other vertices satisfy the pairing condition for the even case with $m-3\ge16$ colors.

If $H\ge3k$, select one unit of weight one when $k$ is odd and none otherwise. The required vertex exists by parity. If $L=3$ choose it so the other two are nonadjacent, which is possible in a forest. Exclude its neighbors among the vertices of weight two. At least $3k-2$ such vertices remain when $k$ is odd, and at least $3k$ when $k$ is even. The larger side of a bipartition of their induced forest supplies $\lfloor3k/2\rfloor$ independent vertices of weight two. The total selected weight is $3k$, and if exactly two vertices of weight one remain they are nonadjacent.

If $H<3k$, select $t=\lceil H/2\rceil$ independent vertices of weight two by bipartition. At least $L-3t$ vertices of weight one avoid them, and

$$
 L-3t-2(3k-2t)=(m-6)k-2H+t>0.
$$

Bipartition therefore supplies $3k-2t$ independent vertices of weight one avoiding the selection. At least $(m-3)k-2H+2t>10k$ vertices of weight one remain, so the two-vertex exception cannot occur.

In both cases Section 3.1 completes the assignment. Together with Section 2 this proves the proposition.

## Scope of the argument

The constant 17 keeps the packing proof elementary. We make no optimality claim for it. The proof uses (F) only. A direct proof that characters uniquely determine a tree would not by itself imply this closure statement. Check the intended convention and the prior literature on quartet closure before citing an answer to Problem 7.3. This is an AI-assisted internal proof draft pending human review.
