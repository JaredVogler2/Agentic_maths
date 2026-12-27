# Equitable defining characters for binary phylogenetic trees

**Working manuscript · 27 December 2026**  
[Research log](README.md) · [Construction and verification](EQUITABLE_TESTS.md) · [Literature record](SOURCES.md)

## Abstract

For a binary phylogenetic tree on $n$ labelled leaves and each $4 \le m \le n-3$, we give a construction of $m$ defining convex characters whose state counts differ by at most one. The construction separates the internal edges into two families of directed paths. One pair of edges at each branching vertex suffices to start a proof of uniqueness by compatibility of splits. Cycling colors along the paths balances their loads. When an odd number of colors leaves too little capacity in the smaller family, a single reduction at separated cherries gives the same balance. This implies the proposed equality $n_r=3r+1$ for every $r\ge4$ under the convention that an $r$-state character may use fewer than $r$ states. The proof is independent of the computational tests.

## 1. Setting and main result

An unrooted phylogenetic $X$-tree is a finite tree with leaves bijectively labelled by $X$, all other vertices having degree at least three. In a binary tree all internal degrees are three. A **character** is a partition of $X$ into nonempty states. It is **convex** if the minimal subtrees spanning its states are pairwise vertex-disjoint. A collection defines a tree if that tree, up to isomorphism fixing $X$, is the only phylogenetic $X$-tree on which all the characters are convex. Competitors may have vertices of degree greater than three.

Put $n=|X|$ and $W=n-3$, the number of internal edges of a binary $X$-tree. Call the number of states minus one the load of a character.

**Theorem 1 (equitable construction).** For every binary $X$-tree and integer $4\le m\le W$, write $W=mq+s$ with $0\le s<m$. The tree admits a defining collection of $m$ characters, of which $s$ have load $q+1$ and $m-s$ have load $q$.

**Corollary 2 (critical leaf number).** Let $d_r(n)$ be the maximum, over binary trees on $n$ leaves, of the fewest defining characters using at most $r$ states each. Let $n_r$ be the least threshold from which $d_r(n)=\lceil(n-3)/(r-1)\rceil$ for all larger sizes, including the threshold itself. Then

$$
n_r=3r+1\qquad(r\ge4).
$$

The upper bound follows by taking $m=\lceil W/(r-1)\rceil$ when $n\ge3r+1$. Then $m\ge4$ and the maximum load in Theorem 1 is $\lceil W/m\rceil\le r-1$. Section 5 gives both the counting lower bound and the obstruction at $3r$.

### Related work

The counting bound is due to Semple and Steel. [Huber, Moulton and Steel](https://scispace.com/papers/four-characters-suffice-to-convexly-define-a-phylogenetic-2xhs08q6hv?utm_source=chatgpt&utm_medium=tool) proved that four characters suffice without a prescribed state limit. [Bordewich and Semple](https://scispace.com/papers/defining-a-phylogenetic-tree-with-the-minimum-number-of-r-5471z6srii?utm_source=chatgpt&utm_medium=tool) proved eventual attainment at fixed $r$. [Long and Wang](https://scispace.com/papers/defining-a-phylogenetic-tree-with-the-minimum-number-of-xybng0ce5wcg?utm_source=chatgpt&utm_medium=tool) studied small state caps and the separated-cherry method used in Section 4. [Li and Long](https://scispace.com/papers/an-explicit-o-r-log-r-threshold-for-attaining-the-semple-k5i1j6480ft5?utm_source=chatgpt&utm_medium=tool) gave the estimate $3r+1\le n_r\le\lceil64(r-1)\log_2(r+1)\rceil+3$ and posed the exact value as Conjecture 7.1. We use the at-most convention from their version 1 as recorded in the [source audit](../../publication_scout/opportunities/PS-L065_phylo-critical-leaf-number/STATUS.md).

The proposed contribution is simultaneous control of uniqueness and all state counts, including the four-character range. The recovery proof below makes explicit which choices of colors are free during balancing. Priority and the extent of overlap with earlier constructions require further review.

## 2. From an edge coloring to a defining collection

Let $I$ be the tree induced by the internal vertices of the binary source tree $T$. Root $I$ at a leaf of $I$, the parent of a pair of taxa called a **cherry**. Orient its edges away from that root. A fork is a vertex with two outgoing internal edges. Every vertex that is not a fork has a pendant taxon. All references to parent, child and direction in the construction concern $I$.

Partition the colors into two disjoint families. Impose two rules.

1. Incident internal edges have distinct colors.
2. The two outgoing edges at a fork belong to different families.

For each color delete all its edges and take the taxon sets of the resulting components as states. Every component contains a taxon. Indeed each original internal vertex retains at least two incident edges, so every leaf of a component is an original taxon. Each component is consequently the span of its taxa. These characters are convex on $T$, with load exactly the number of edges of that color.

**Lemma 3 (recovery).** Every coloring satisfying the two rules defines $T$.

### 2.1. Witnesses in a competitor

Fix any competitor $T'$ on which all the characters are convex. For each internal edge $e=uv$ of $T$, let $S_e(u)$ and $S_e(v)$ be the states at its ends after cutting the color of $e$. Their spans in $T'$ are disjoint, so some edge separates them. Fix one such witness for each $e$, keeping the choice throughout.

Write $D(u,v)$ for the side of the chosen split containing $S_e(v)$. It excludes $S_e(u)$, and $D(v,u)=X\setminus D(u,v)$. These are full sets of taxa in the competitor. They are not yet known to be the true branch sets. At a common source vertex $v$ the sets $D(v,w)$ for its internal neighbors $w$ will be called its outward sides.

We use the elementary compatibility property of full edge splits. For two oriented sides $P,Q$ in a tree, at least one of
$P\cap Q$, $P\setminus Q$, $Q\setminus P$, $X\setminus(P\cup Q)$
is empty. Indeed, removing one witnessing edge leaves the other in a single component. The claim also holds if the witnesses coincide.

### 2.2. One disjoint pair per fork

At any internal vertex, for either family, there is a path going down to a taxon using only that family on its internal edges. Take a pendant taxon immediately if possible. Otherwise the vertex is a fork with exactly one outgoing edge of that family. Continue until a pendant taxon is reached.

At a fork $v$ let $e=uv$ be the incoming edge and let $f=vw$ be the unique outgoing edge in the same family. Their colors differ by rule 1. From $u,v,w$ take the paths just described using the *other* family. The taxon reached from $u$ lies in both $S_e(u)$ and $S_f(v)$, since crossing $e$ does not cross a cut of the color of $f$. The taxon reached from $v$ lies in $S_e(v)\cap S_f(v)$. The taxon reached from $w$ lies in $S_e(v)\cap S_f(w)$.

For $P=D(v,u)$ and $Q=D(v,w)$ these three taxa belong respectively to $P\setminus Q$, $X\setminus(P\cup Q)$ and $Q\setminus P$. Compatibility forces $P\cap Q=\varnothing$. In particular,

$$
D(v,w)\subseteq D(u,v).
$$

Only this one incident pair at each fork was needed. No claim about an initial three-way test for every pair is being made.

### 2.3. Avoiding one color

For an oriented internal edge from $u$ to $v$, define the assertion $E(u,v)$ as follows. For each color $x$ other than the color of $uv$, some taxon can be reached in **the source tree** by starting at $u$, crossing $uv$ and continuing along a simple path with no edge of color $x$, such that the taxon belongs to **the competitor side** $D(u,v)$. The taxon may depend on $x$.

First prove $E(u,v)$ for every edge directed downwards, by induction from the bottom. If $v$ has a pendant taxon, that taxon suffices for every $x$. Otherwise let $f=vw$ be the same-family continuation from Section 2.2.

- If $x$ is different from the color of $f$, take the path provided by $E(v,w)$ and prepend $uv$. Its taxon belongs to $D(v,w)\subseteq D(u,v)$.
- If $x$ is the color of $f$, follow the other family downwards from $v$. The taxon belongs to $S_e(v)$, hence to $D(u,v)$, and the path from $u$ avoids $x$.

The first step uses the full witness side at $w$. Membership in the original state at $w$ is unnecessary.

### 2.4. Propagating the other direction

Visit vertices from the root down. On reaching $v$, suppose $E(v,w)$ holds for every internal neighbor $w$. The assertion for its children has already been proved. At the root there is no parent.

For any two such neighbors $w,z$, apply $E(v,w)$ with $x$ the color of $vz$. The taxon supplied is in $D(v,w)$ but also in the state at $v$ for the cut of $vz$, so it lies outside $D(v,z)$. Interchanging $w,z$ proves that neither side contains the other.

If $v$ has a pendant taxon, that taxon is outside every outward side. Compatibility and noncontainment then imply pairwise disjointness. At a fork, Section 2.2 gives one disjoint pair $P,Q$. If the third side $R$ met $P$, compatibility and noncontainment would give $R\cup P=X$, implying $Q\subseteq R$, a contradiction. The same holds with $P,Q$ interchanged. Thus all outward sides are disjoint.

For each child $w$ we now prove $E(w,v)$. After crossing from $w$ to $v$, use a pendant taxon at $v$ if there is one. Otherwise there are two other incident edges of different colors. Choose one, $vz$, whose color differs from the forbidden color $x$, and use $E(v,z)$ with that $x$. The taxon obtained belongs to $D(v,z)$, which is disjoint from $D(v,w)$ and hence contained in $D(w,v)$. The path is simple because it goes into a different branch of a tree. This completes the induction.

### 2.5. Recovering every split

At each vertex the outward sides are now disjoint and every pendant taxon lies outside all of them. Along any simple internal path the corresponding forward sides are therefore nested. Following a path from $u$ through $v$ to a taxon, its last pendant incidence puts that taxon in the last forward side and hence in $D(u,v)$. Apply the same argument in reverse to the other side. Every chosen split equals its true split in $T$.

A phylogenetic tree on $n$ taxa has at most $n-3$ internal edges, by the degree sum formula. The competitor contains all $n-3$ distinct internal splits of $T$, so it has the same split set. Fix a taxon $t$ and take the side of each split away from $t$. Adjoin the trivial clusters consisting of each singleton other than $t$ and the full set $X\setminus\{t\}$. The resulting clusters are nested or disjoint. Immediate inclusions give the tree rooted at the neighbor of $t$, to which we reattach $t$. Thus $T'=T$. This proves Lemma 3, including nonbinary competitors. ∎

## 3. Balancing the paths

Let $H$ be the number of forks. A degree-three vertex of $I$ is exactly a fork, since the root has degree one. There are $H+2$ cherry parents by the degree sum formula in $I$. There are $W-2H$ vertices with one outgoing edge, including the root. Set

$$
a=\lfloor m/2\rfloor,\qquad b=m-a,\qquad
L=aq+\lfloor s/2\rfloor,\qquad W-L=bq+\lceil s/2\rceil.
$$

Use disjoint color families of sizes $a,b$, each at least two. The smaller target is $L$.

**Case $H\le L$.** Assign one outgoing edge of each fork to each family. Of the remaining single outgoing edges assign $L-H$ to the first family and $W-L-H$ to the second. Both numbers are nonnegative and their sum is exactly the number of single edges.

In either family each vertex has at most one incoming and one outgoing edge of that family. Its edges therefore decompose into directed paths. List these paths in any order and list each path's edges consecutively in path order. Assign the family colors cyclically to that list, continuing the cycle across path boundaries. Two incident edges within a family are consecutive in one path, so they have different colors. Edges in different families automatically have different colors. The two conditions of Lemma 3 hold.

The first list has $aq+\lfloor s/2\rfloor$ edges and the second $bq+\lceil s/2\rceil$. The remainders are at most $a$ and $b$ respectively. Each color occurs $q$ or $q+1$ times and exactly $s$ occur $q+1$ times. All colors occur because $q\ge1$. Since each cut component is the span of its state, the edges between different state spans are exactly the deleted edges. Distinct nonempty color classes therefore give distinct characters.

This settles **every even $m$**, since then $L=\lfloor W/2\rfloor$ and $2H\le W$. In particular the four-character result never needs a cherry reduction.

### A worked example

In the [18-taxon example](examples/equitable_18_r5.json) there are seven forks and nine cherries. The bipartition of the seven forks has sizes two and five. Requiring both outgoing edges of every fork to take colors from one common pair, with adjacent forks assigned opposite pairs, would put at least ten edges into one pair. Its capacity at $r=5$ is only eight. The new construction assigns one outgoing edge of every fork to **each** pair. The two path lists have lengths seven and eight. The [output](results/equitable_18_r5.json) has loads $4,3,4,4$, giving four characters with state counts $5,4,5,5$.

## 4. When the smaller family is too small

**Case $H>L$.** Here $m$ is odd and at least five. Since $L\ge 2q$, we have more than $2q$ cherry parents. We use a separated-cherry reduction, included for completeness. See the [earlier project note](../../publication_scout/opportunities/PS-L065_phylo-critical-leaf-number/findings/F06_general-cherry-induction-reduction/FINDING.md) for its connection to prior work.

Choose $q$ cherry parents at pairwise distance at least three in $I$. Indeed, for these tree sizes two leaves of $I$ cannot be adjacent, and no vertex is adjacent to three leaves of $I$ as that would give only six taxa in $T$. The pairs of cherry parents at distance two thus form a matching. Taking one representative from each such pair and every other cherry parent gives at least half the cherry parents.

Delete one taxon from each selected cherry and suppress its parent. Call the retained partners marked. Their neighbors in the reduced tree are distinct by the separation condition. The reduced tree has $W-q=(m-1)q+s$ internal edges. Apply the even construction with $m-1$ colors. If $s=m-1$, every load is $q+1$. Otherwise $s$ loads are $q+1$ and the others are $q$.

Lift every reduced character by assigning each deleted taxon its partner's state. Add one character with one state for each restored pair and one state containing all unmarked taxa. The new character has load $q$. Extending a state along the pendant branch to a restored partner preserves disjointness from every other state of that lifted character. For the new character, the paths joining each restored pair are disjoint from one another and from the unmarked span. Equivalently the new color cuts the $q$ selected cherry stems, while all earlier colors cut their corresponding old edges. These cuts are proper and the characters are distinct.

To prove uniqueness, restrict any competitor to the retained taxa by taking their spanning subtree and suppressing degree-two vertices. Disjoint spans for the lifted characters remain disjoint under restriction. Thus the reduced tree is forced. In it the neighbor of each marked leaf belongs to the span of the unmarked leaves. Each of its other two branches contains an unmarked leaf, since a branch containing only marked leaves would either give a marked sibling or contain a cherry of marked leaves.

In the unsuppressed copy of the reduced tree inside the competitor, the path from a marked leaf to its deleted partner must avoid the unmarked span by convexity of the new character. Hence it must attach within the marked leaf's own pendant branch, strictly before the neighbor just described. Each component outside the retained span attaches to it at a single vertex and contains at least one deleted taxon. The $q$ required attachment regions are disjoint and there are only $q$ deleted taxa. Each region therefore gets exactly one attachment, necessarily a single leaf edge. Every subdivision vertex in the retained span needs such an attachment, since the competitor has no degree-two vertices. This forces exactly one subdivision on each marked pendant edge, none elsewhere, and exactly the original cherries and proves Theorem 1. ∎

On the [same 18-taxon tree with $r=4$](examples/equitable_18_r4.json), the requested five characters all have load three. Here $H=7>L=6$, so the [construction](results/equitable_18_r4.json) removes three separated cherry parents before applying the four-character case.

## 5. Sharpness and the critical leaf number

We include the counting and obstruction arguments to specify precisely which lower bounds are being used. These are prior results.

An internal edge is distinguished by a character if its endpoints belong to different state spans. If no character distinguishes an internal edge, contracting it preserves convexity of every character and gives a different phylogenetic tree. Every internal edge must therefore be distinguished. Contracting the disjoint spans of one character to state vertices shows that the edges directly between those vertices form a forest, so at most the load of the character can be distinguished. This gives the counting lower bound $\lceil W/(r-1)\rceil$.

At $n=3r$ this bound is three. Here is the snowflake obstruction used for the lower bound in [Li and Long](https://scispace.com/papers/an-explicit-o-r-log-r-threshold-for-attaining-the-semple-k5i1j6480ft5?utm_source=chatgpt&utm_medium=tool). Join a central vertex to three arm vertices. At each arm attach two rooted binary branches, each containing at least two taxa, for a total of $3r$ taxa. This is possible since $r\ge4$.

Suppose that three characters with at most $r$ states define this tree. Equality in the count forces each to have load $r-1$ and to distinguish exactly that many edges, with no overlap. For each character the forest on its state vertices must be connected. There can be no additional vertices after contracting the state spans, as any remaining branch would end at a leaf outside every span. Thus cutting the distinguished edges gives the character. Incident edges have different distinguishing colors, since an internal vertex in a minimal state span has at least two incident edges within that span.

Name the arms by the colors of the central edges. For distinct colors $i,j$, write $B_{ij}$ for the branch at arm $i$ attached by color $j$. For each unordered pair of colors $\{i,j\}$, move $B_{ij}$ and $B_{ji}$ together to the arm of the third color, retaining each branch's attachment color and all internal colors. The labelled tree changes since the pairing of the six nonempty branches changes.

Fix the cut color $c$ and write $i,j$ for the other colors. In each branch consider the component at its root after cuts inside the branch. Those internal cuts have not changed. In either tree the root pieces of $B_{ic}$ and $B_{jc}$ are isolated from the center by their attachments, those of $B_{ci}$ and $B_{cj}$ are together, and those of $B_{ij}$ and $B_{ji}$ form the other pair. The two pairs exchange locations, leaving the taxon partition unchanged for every cut color. The second tree also realizes all three characters, a contradiction. See the [grouping table and finite check](LOWER.md) for the six-state example.

Consequently $n_r\ge3r+1$. Theorem 1 gives the reverse inequality as explained after Corollary 2. ∎

## 6. Scope and reproducibility

For $r=100$ the proposed threshold is 301 leaves. At 300 leaves the obstruction can require more than three characters. From 301 through 399 leaves every binary tree can be defined by four characters of at most 100 states. At 400 leaves the minimum rises to five.

This result concerns constructing noiseless characters for a **known** tree. It gives no statistical guarantee about reconstructing an unknown biological tree from measured data. The convention is at most $r$ states. The conclusion does not assert that all characters can be required to have exactly $r$ states.

The [constructor and independent split verifier](EQUITABLE_TESTS.md) include reproducible input files, a fixed seed, generated trees and negative controls. A separate [Fitch parsimony check](FOUR_FITCH.md) tests uniqueness against all labelled binary competitors through nine taxa. The proof uses no finite census. The [previous linear-bound draft](LINEAR_BOUND.md) is retained for comparison.

**Status.** This is an AI-assisted proof draft. Internal review focused on the two directions of Lemma 3, the possible loss of information when restricting a competitor, and the odd case at $s=m-1$. Independent external mathematical review, full-text priority checks, authorship and disclosure review are pending. The [sources](SOURCES.md) give coverage and limitations.
