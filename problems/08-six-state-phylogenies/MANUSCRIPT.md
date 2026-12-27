# A linear threshold for defining binary phylogenetic trees with state-limited characters

**Working manuscript · 27 December 2026**  
[Research log](README.md) · [Prior work](SOURCES.md) · [Tests](PALETTE_TESTS.md)

## Abstract

A binary phylogenetic tree with n leaves requires at least ⌈(n−3)/(r−1)⌉ convex characters with at most r states to define it. Let nᵣ denote the smallest leaf count from which every such tree attains that bound. We give a construction attaining the bound whenever the required number of characters is at least five. Together with the known obstruction, this yields 3r+1 ≤ nᵣ ≤ 4r for r ≥ 4. The argument groups outgoing edges at each vertex, balances the group loads by equitable vertex coloring, and uses three intersections of state pairs to force the original tree. A separate three-class allocation lemma handles six or seven required characters. For five characters one color is shared between the two sides of a tree, with a controlled exception to alternation across one edge. The proof is independent of the earlier six- and seven-state enumerations.

## 1. Question and previous work

An unrooted phylogenetic X-tree has leaf set X, no degree-two vertices and internal degrees at least three. A binary X-tree has internal degrees exactly three. A character partitions X into nonempty states. It is convex on a tree if the minimal subtrees spanning its states are pairwise vertex-disjoint. A set of characters defines a tree when this is the unique phylogenetic X-tree on which all are convex, up to isomorphism fixing X. We allow at most r states per character.

An internal edge must be distinguished by some character, with its endpoints lying in two different state spans. Otherwise contracting it preserves all the required disjointness. Contracting the spans of one character gives a forest on the state vertices when only edges joining those vertices are retained. Thus an r-state character distinguishes at most r−1 edges. A binary tree has n−3 internal edges, giving the Semple–Steel bound

    m = ⌈(n−3)/k⌉,    k = r−1.

[Bordewich and Semple](https://scispace.com/papers/defining-a-phylogenetic-tree-with-the-minimum-number-of-r-5471z6srii?utm_source=chatgpt&utm_medium=tool) proved equality for all sufficiently large n at fixed r. [Li and Long](https://scispace.com/papers/an-explicit-o-r-log-r-threshold-for-attaining-the-semple-k5i1j6480ft5?utm_source=chatgpt&utm_medium=tool) give 3r+1 ≤ nᵣ ≤ ⌈64(r−1) log₂(r+1)⌉+3 and conjecture nᵣ = 3r+1. [Four characters suffice without a state cap](https://scispace.com/papers/four-characters-suffice-to-convexly-define-a-phylogenetic-2xhs08q6hv?utm_source=chatgpt&utm_medium=tool). Here we have to balance the number of state changes while retaining uniqueness.

Li and Long use equitable coloring on a conflict graph built from a linked quartet certificate. Their degree bound grows logarithmically with the number of edges. We instead group siblings before assigning individual edge colors. In the paired construction, identifying two nonadjacent unit vertices produces a graph of maximum degree at most four, independently of the tree size. We prove uniqueness directly from the partial splits induced by the cuts.

**Theorem 1.** For k ≥ 3 and m ≥ 5 every binary X-tree admits m defining characters with at most k+1 states each. Consequently nᵣ ≤ 4r. The lower bound 3r+1 is prior work, also recovered in the [obstruction note](LOWER.md). The two estimates imply nᵣ = Θ(r).

## 2. Grouping colors and recovering the tree

Choose a cherry, meaning two taxa adjacent to the same vertex, and root the internal-vertex tree at their common neighbor. An internal vertex v has weight w(v) equal to its number of internal children. The root has weight one. Other vertices have weight zero, one or two. The sum of the weights is n−3.

Partition the m colors into disjoint groups, called palettes. Give each positive-weight vertex one palette, requiring adjacent positive vertices to have different palettes. The outgoing internal edges at a vertex receive distinct colors from its palette. Suppose the total weight assigned to a palette of size j is at most jk and every weight there is at most j. List the outgoing sets consecutively, cycling through the j colors. Edges in each set have distinct colors and no color occurs more than k times. Cutting all edges of a color partitions the taxa into at most k+1 states. Each cut component contains a taxon since no internal vertex loses more than one incident edge and a finite tree must have a leaf. The component states are convex by construction.

**Lemma 2.** The resulting characters define the original tree T.

**Proof.** For an internal edge e let Aₑ and Bₑ be the taxon sets of the two incident components after cutting its color, oriented from the root side to the child side. In any competitor T′ where these characters are convex, the two spans are disjoint. Choose once and for all an edge separating them. Write Dₑ for the full side of this witness containing Bₑ. It excludes Aₑ. Other states need not initially be assigned to a particular side.

Take consecutive edges e = g→v and f = v→w of colors c and d. They come from distinct palettes. In a downward search one can always reach a taxon avoiding both colors. At a vertex with two internal children their colors are distinct and belong to one palette, so at most one of c and d can intervene. Otherwise one may take a pendant taxon. We obtain

- a taxon in Aₑ ∩ A_f from the other child direction at g, taking a root taxon if g is the root,
- a taxon in Bₑ ∩ A_f from the other child direction at v,
- a taxon in Bₑ ∩ B_f from below w.

In the first two cases any internal sibling edge differs from the edge it accompanies and its palette excludes the other forbidden color. Thus the searches avoid both cuts even in their first step.

Two full edge splits of a tree are compatible, so at least one of their four intersections is empty. The three exhibited intersections force D_f to be a strict subset of Dₑ. The uppermost side excludes both root taxa. By nesting all these chosen sides avoid a fixed root taxon and form a laminar family.

Every Dₑ contains the full original descendant set by induction from below. It contains the pendant taxa at its child endpoint and the chosen sides of every internal child edge. For two internal siblings, each upper state contains a taxon in the other sibling's branch by descending while avoiding the cut color. Consequently neither chosen side contains the other and laminarity makes them disjoint. For a pendant sibling the same exclusion holds for its single taxon. Starting at the top, no chosen side can now contain a taxon outside its original descendants. This proves equality for every Dₑ. A phylogenetic tree has at most n−3 internal splits, and the full split set determines a binary tree. Hence T′ equals T, including when nonbinary competitors are admitted. ∎

## 3. Paired palettes

Write H for the number of weight-two vertices and L for the number of weight-one vertices after adding mk−(n−3) isolated dummy vertices of weight one. Work with the induced forest of positive vertices and the dummies. We have 2H+L = mk. Weight-two vertices have degree at most three, and weight-one vertices, called units, have degree at most two. They induce disjoint paths, including isolates. Dummy vertices will be discarded before coloring edges.

If L = 2 and the units are adjacent, neither is a dummy. There is exactly one degree-two vertex of the unrooted internal tree. Choose a different root cherry whose parent is not adjacent to that vertex. Such a choice exists since a subcubic tree with H degree-three vertices has H+2 leaves, and at this size more than two are available. The weight counts are unchanged and the two units are now nonadjacent.

**Lemma 3.** Suppose a remaining forest of this kind has weight 2pk with p ≥ 4. If it has exactly two units, assume they are nonadjacent. It can be assigned p palettes of size two, with total weight exactly 2k per palette.

**Proof.** For at least four units concatenate their paths in path order and match the first half to the second in order. Matched vertices have distance at least two in the list, so are nonadjacent. With two units use the assumed pair. With zero units no pairing is needed.

Identify each pair into a single vertex, suppressing parallel edges. There is no loop. Each vertex of the resulting simple graph represents weight two, and its degree is at most four. The graph has pk vertices. Any nonempty induced subgraph on t vertices lifts to at most 2t vertices in the forest and therefore has at most 2t−1 edges. Its minimum degree is at most three. This proves four-colorability by successive deletion and reverse greedy coloring.

For p = 4 use the [Kierstead–Kostochka equitable four-color theorem](https://scispace.com/papers/every-4-colorable-graph-with-maximum-degree-4-has-an-19u21gl54k?utm_source=chatgpt&utm_medium=tool). For p ≥ 5 use [Hajnal–Szemerédi](https://scispace.com/papers/a-short-proof-of-the-hajnal-szemeredi-theorem-on-equitable-5fmhbo33gw?utm_source=chatgpt&utm_medium=tool) with maximum degree at most p−1. An equitable coloring is a proper coloring whose class sizes differ by at most one. Divisibility forces each class to have size k. Expand the pairs to obtain the required assignment. ∎

**Lemma 4 (three pairs).** In a forest of total weight 6k under the degree and two-unit conditions of Lemma 3, three palettes of size two suffice, each of weight 2k.

**Proof outline.** The [complete case analysis](THREE_PAIRS.md) is part of this manuscript. Join the forest components at their leaves to form a tree, preserving the hypotheses. Let A and B be the bipartition classes with weights 4k−b and 2k+b, respectively, where 0 ≤ b ≤ k. The degree bound implies |A| ≤ w(B)+1, forcing w(B) ≥ 2k. Choose a subset S of B of weight b whose neighbors have total weight at most 2k and, when b is odd, miss at least one unit of A. This allows one to put B excluding S in one class, S plus 2k−b nonadjacent weight from A in the second, and the rest of A in the third.

For the selection, join vertices of B that have a common neighbor. A connected prefix P in this auxiliary graph satisfies

    |N(P)| − w(P) = 1 − ∑ over v in P of (w(v)+1−deg(v)).

The identity follows by counting edges in the tree induced by P and its neighbors. It bounds the cost of taking a prefix up to weight b and filling a deficit of one with a unit. The [appendix](THREE_PAIRS.md) handles the parity restriction by protecting one unit of A, and treats equal bipartition weights separately. In particular, merely knowing the neighbor weight bound is insufficient for an odd target if the available side contains only weight-two vertices.

For even m ≥ 6 take p = m/2. Use Lemma 4 when p = 3 and Lemma 3 otherwise, followed by Lemma 2. Without the three-pair lemma the same proof still yields the independent upper bound 7(r−1)+4.

## 4. Odd numbers of characters

Let m ≥ 7 be odd. Take the odd positions of each unit path, numbering from one separately on each path. They form an independent set S of size s ≥ L/2. The complementary units are also independent.

**Case 1, s ≥ k.** Use k members of S for a palette of size one. The residual weight is (m−1)k, so Lemma 3 or 4 applies unless two adjacent units are left. If L = k+2 there are at most two units outside S. If exactly two, they are nonadjacent. If one, there is a single nontrivial path of two or three vertices. Since L ≥ 5, an isolated unit can be left with the unselected one. If none, all units are isolated. Choose the k members accordingly. The singleton palette contains only units and therefore satisfies Lemma 2.

**Case 2, s < k.** We give a reduction to the already proved even case. Here L ≤ 2k−2 and H ≥ (5k+2)/2. There are H+2 cherries. Two cherry parents are too close for simultaneous deletion if their distance in the internal tree is at most two. For trees this large they cannot be adjacent, and a common neighbor can meet at most two cherry parents. Thus the forbidden pairs form a matching. Select k cherries at pairwise distance at least three.

Delete one leaf of each selected cherry, suppressing the degree-two vertices, and call the remaining partners marked leaves. The reduced binary tree has n−k leaves and requires m−1 characters. No two marked leaves share a parent, by the distance condition. Apply the even case and give every deleted taxon the same state as its partner in every lifted character. Add one character with the k restored pairs as separate states and all unmarked leaves as a final state. These characters are convex on T.

Any competitor restricts on the retained leaves to the reduced tree, since restricting disjoint spans and suppressing degree-two vertices preserves convexity. In that reduced tree the neighbor of each marked leaf lies in the span of the unmarked leaves. Indeed each of the two other branches contains an unmarked leaf. A branch containing only marked leaves would either give a marked sibling or contain a cherry of marked leaves. In the competitor the path joining each marked leaf to its restored partner must avoid this unmarked span. Its partner must therefore attach on the corresponding pendant branch. The k pendant branches are distinct, and no other deleted leaf can attach there by the same reasoning. With degree-two vertices suppressed, this forces precisely the original cherries. The competitor equals T. This completes the argument for m ≥ 6. ∎

The cherry reduction is included to make the proof self-contained. It follows a [known approach](../../publication_scout/opportunities/PS-L065_phylo-critical-leaf-number/findings/F06_general-cherry-induction-reduction/FINDING.md). The [second construction](ODD.md) handles odd m ≥ 9 without deleting leaves.

## 5. Five characters with a shared color

**Lemma 5.** If 4k < n−3 ≤ 5k and k ≥ 3, the lower bound is attained by five characters.

**Argument.** The [complete construction and selection inequalities](FIVE_SHARED.md) form part of this proof. Pad the tree to 5k internal edges by extending a nonroot cherry. Assign one side two ordinary colors and the other side two different ordinary colors. The fifth color can be used on either side. At each vertex in an independent set S, assign it to exactly one outgoing edge. Write w(A), w(B) for the weight totals on the two sides. To have exactly 2k ordinary edges on each side we require

    |S ∩ A| = w(A)−2k,       |S ∩ B| = w(B)−2k.

These numbers sum to k. For a balanced enough bipartition the sides can be left unchanged. If w(A) = 3k+Δ exceeds 3k, choose a minimal descendant subtree of signed weight at least Δ+1 and exchange its sides. Only the edge entering that subtree joins equal sides. Prescribe the shared color on this edge, requiring its source to belong to S. Sections 3 and 4 of the [construction](FIVE_SHARED.md) show how to select enough independent vertices on the two sides while meeting this prescription. Assign the remaining ordinary colors in equal numbers. Where two supported heavy vertices are siblings, use opposite ordinary colors.

For reconstruction the issue is a search avoiding color five and an ordinary color x. A heavy vertex with exactly those outgoing colors blocks a downward search. Independence and the sibling rule allow every other search to avoid blocked vertices. When the source of the upper cut itself is blocked, step up one additional edge and descend through the unblocked sibling or take a pendant taxon. The [three starting positions](FIVE_SHARED.md#2-recovery-despite-the-shared-color) therefore still give the three intersections in Lemma 2. Removing the padding retains the required properties. This proves Lemma 5 and completes Theorem 1. ∎

### Which parts are independent?

The five-character construction does not use the weighted three-class argument. Removing Lemma 5 from this manuscript still gives nᵣ ≤ 5r−1. Removing both Lemmas 4 and 5 leaves nᵣ ≤ 7r−3. Thus the linear order under discussion is independent of the two most involved boundary arguments.

## 6. Consequences and limitations

The bound applies when n−3 > 4(r−1). For example, at r = 100 the general guarantee starts at 400 leaves, while the conjecture predicts 301. In this approach only the four-character range 3r+1 ≤ n ≤ 4r−1 remains unresolved. The earlier candidate equalities [n₆ = 19](ARGUMENT.md) and [n₇ = 22](SEVEN.md) use separate computations and recover sharper conclusions for those r. No finite census is needed for Theorem 1.

The new part to compare most closely against earlier work is the simultaneous use of outgoing color groups, equitable coloring after pairing units, and the state-cap bound. The targeted [literature screen](SOURCES.md) does not certify priority. The proof concerns existence of carefully chosen characters on a known tree. It gives no accuracy guarantee for noisy biological data.

### Why simply using two pairs of colors stops short

When m = 4, Lemma 2 already suffices for any rooting at a cherry in which the two classes of the positive-vertex tree each have weight at most 2k. Some trees fail this condition for **every** cherry root. To see this, let k = 2ʰ with h ≥ 2. Begin with a perfect binary tree of height h, with 2k−1 vertices. For each missing incidence needed to bring every vertex to degree three, attach a cherry parent with two taxa. There are 2k+1 cherry parents. Now n = 4k+2 and n−3 = 4k−1. Choose any of these cherry parents as the root. The original 2k−1 vertices all have weight two, and all their edges are still present. In their bipartition the k vertices from the bottom level and at least one from two levels above belong to the same side, giving weight at least 2k+2. This obstructs the particular two-pair rule. It does not exclude another defining four-character coloring.

## 7. Verification and disclosures

The [five-character tests](FIVE_SHARED.md#reproduction-check) include 3,458 generated cases and generated colorings on all rooted shapes with a designated cherry at 18 and 23 leaves. The two exhaustive rooted counts are [10,905](results/five_rooted_3.json) and [676,157](results/five_rooted_4.json). The mixed sample tests the side change on both sides. These are tests of the state intersections and capacity constraints. Exhaustive searches of competing labelled trees were limited to the separate small examples.

The [test record](PALETTE_TESTS.md) gives generated instances, exhaustive small-tree comparisons against labelled competitors and failing controls. The tests challenge different implications of the proof. They do not certify unbounded quantifiers. This draft is AI-assisted. Human authorship, full-text priority checks and external mathematical review are pending.
