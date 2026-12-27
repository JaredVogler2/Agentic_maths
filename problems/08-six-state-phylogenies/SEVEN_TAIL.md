# Seven states from 34 leaves onward

[Problem](README.md) · [Six-color construction](SIX.md) · [Template verifier](scripts/seven_tail.py) · [Output](results/seven_tail.txt)

**Proof draft · 2026-12-27.** For a binary phylogenetic tree on n labelled leaves, let P(n) mean that every such tree can be defined by m = ⌈(n−3)/6⌉ convex characters with at most seven states each. A character is a partition of the leaves, with vertex-disjoint state spans on the tree. Defining means that no other phylogenetic tree on the labels, even an unresolved one, makes all these characters convex.

**Induction step.** For every n ≥ 34, P(n−6) implies P(n). Thus a proof of P(22) through P(33) suffices for the whole upper bound. The main new difficulty is a seven-vertex cluster where the two forward paths must share a color. Prescribing one additional edge resolves it.

## Reduce by six whenever possible

Delete the taxon leaves temporarily. The internal tree has c degree-one vertices (cherry parents), b = c−2 degree-three vertices (called bare), and the remaining vertices have degree two. Let p count bare vertices having two cherry parents as neighbors. Call these bare vertices paired. A degree-two vertex with two cherry parents would exhaust a four-leaf tree. Three cherry parents at the same vertex would exhaust a six-leaf tree. Thus pairs of parents at distance two are disjoint and there are exactly p such pairs. Select one parent from each pair and all unpaired parents. The c−p selected parents are mutually at distance at least three.

If c−p ≥ 6, apply the [cherry lift](ARGUMENT.md#3-nine-or-more-cherries-from-29-leaves-onward) with six selected cherries. Delete one mate from each and suppress its parent. The retained mates have distinct parents in the smaller tree. By P(n−6), the smaller tree has m−1 defining characters. Duplicate the state of each retained mate on its deleted partner in every character. Add a seven-state partition consisting of the six pairs and all remaining leaves as one state. Each retained mate's parent in the smaller tree lies in the span of that last state, since a branch away from the mate consisting only of retained mates would give two of them the same parent. Hence each restored partner must occupy the pendant branch of its retained mate. This forces the original tree. The lift uses just one extra character, as required.

Otherwise c−p ≤ 5. Since p ≤ c/2, c ≤ 10 and b ≤ 8. Moreover b−p ≤ 3, so at most three bare vertices are unpaired.

## Clusters and the exceptional shape

Mark every internal edge touching a bare vertex. A connected cluster of h bare vertices has 2h+1 marked edges including its h+2 outgoing edges. A paired bare vertex has at most one bare neighbor. Hence at most three vertices have degree at least two within a cluster. There is no order-eight cluster. Such a tree must have three trivalent centers and five tips, by the degree sum. Its centers use all three unpaired vertices, so every tip is paired. All branches would end at cherry parents and n would equal 20.

At order seven the three centers must induce a path. Two have degree three and one has degree two within the cluster. Every tip is paired. Either the middle center has degree two or an end center does. We will handle the former case separately.

Use the path conventions of [the six-color construction](SIX.md). From each bare vertex take one path in each direction to the first nonbare vertex. A directed step from bare to bare is followed by a fixed forward step. At a bare vertex the incident colors must be distinct, and each path must avoid the other two incident colors. Also, for each direction arriving from a nonbare neighbor, require the other two paths to have disjoint color sets, subject to one exception below.

Use distinct colors within clusters of order one and two. For orders four through six use the [existing templates](SIX.md#2-local-certificates). Replace the order-three row and add two new rows as follows.

| h | Bare edges | Colors | Forward vertices |
|---|---|---|---|
| 3 | 01 12 | 0124534 | 2 3 6 0 |
| 7 | 01 12 03 04 15 26 | 401552423031430 | 2 3 6 5 8 4 10 3 12 2 14 7 |
| 7 | 01 12 03 04 25 26 | 340515523132404 | 2 3 5 0 8 4 10 3 12 6 14 5 |

Append the outward edges after the listed bare edges, in increasing bare vertex order, numbering the new endpoints from h. The digits assign colors to the resulting edge list. Each listed bare edge ab uses two forward entries, first the vertex after a → b and then the vertex after b → a. Each template's six color loads differ by at most one.

The final row has one exception to disjointness, at vertex 1 on arrival from vertex 7. The onward paths use color sets {0,2,3} and {1,2,4}. Full disjointness would need seven colors, since each path must use three distinct colors by the incident avoidance rule, and the incoming color 5 is unavailable to both. Here the only shared color is 2. We will make the next edge beyond vertex 7 color 0, so a path avoiding that color is available.

## Balance the six marked colors

Use colors 0–5 for all marked edges, including when m > 6. Ordinary clusters can clash only by meeting at the same nonbare vertex, which then has degree two. Their conflict graph is a forest, by contracting clusters and suppressing intervening degree-two vertices in a tree. Start with a largest cluster. Process each component from a root outwards so each new cluster has at most one earlier boundary to respect.

Permute each template's colors so that its larger loads fall on the least loaded colors so far. Adding a common number to all six loads and one extra to some of the smallest preserves a spread of at most one. All clusters after the first have order at most four since b ≤ 8. A single possible clash can always be avoided within an equal-load group.

- For order one or two, permute the three or five distinct colors on its edges.
- For order three, the new template repeats only color 4, on one outward edge at each tip. At every vertex with outward edges at least one has a singly used color. Put the conflicting boundary in such a slot, interchanging outward neighbors at a tip if needed. The single-use group has five colors.
- For order four, each of the two multiplicity groups has three colors.

There are t ≤ 3b ≤ 24 marked edges. All six marked loads are therefore at most four.

**Exceptional cluster.** In the last row all four tips are paired. The only exit beyond these terminal cherries goes through vertex 7 to a final cherry parent if b = 7 or to the one remaining paired bare vertex if b = 8. All degree-two vertices are on this chain. There are n−2−b−c ≥ 14 of them. Place the last row as shown and, if present, give the remaining isolated bare vertex colors 0, 1 and 2. Thus the six marked loads are (2,2,2,3,3,3) or (3,3,3,3,3,3). Fix the further edge from vertex 7 along the chain to color 0. This edge is unmarked but reserved against later changes. It touches no marked edge except the incident edge of color 5. Including the reservation, no load exceeds four.

## Finish the coloring

For an uncolored edge E, both endpoints are nonbare, so at least m−2 colors are allowed by adjacency. Use an allowed color with fewer than six edges if possible. Otherwise all allowed colors are full. Choose a color a with fewer than six edges, which exists since fewer than n−3 ≤ 6m edges are colored. It is forbidden at E.

Candidates for recoloring are the unmarked, unreserved edges of allowed colors. If ℓ(a) counts marked edges of color a, at most 2·5−ℓ(a)−1 = 9−ℓ(a) candidates can touch an a-edge. Indeed, an a-edge has at most two nonbare endpoints, each supporting at most one other internal edge. Each marked a-edge loses at least one such endpoint and at least one incidence is spent on E. This bound includes the possibility that the reserved edge has color a.

- For m ≥ 7 there are at least 5·(6−4) = 10 candidates, more than nine.
- For m = 6 in the ordinary case with t ≤ 18, every marked load is at most three, so there are at least 4·3 = 12 candidates. With t ≥ 19, every marked load is at least three. There are at least 4·2 = 8 candidates and at most six blocked.
- In the exceptional case with m = 6, every marked load is at least two and the reservation leaves all fixed loads at most four. At least eight candidates exist and at most seven are blocked.

Move an unblocked candidate to color a and use its freed color on E. Repeating gives a proper coloring with at most six edges per color. All marked and reserved assignments survive.

## Recover the tree

Use the [consistent representatives](SIX.md#5-representatives-and-uniqueness) at the end of the coloring. On reaching a nonbare vertex take its fixed pendant taxon. On entering a bare vertex from a nonbare one, choose a forward path avoiding the color of the other internal edge at the nonbare vertex, if present. Disjointness guarantees such a path, and the exceptional entry has the prescribed color 0 to avoid. From bare vertices use the encoded paths.

Cutting one color gives at most seven components. All internal vertices retain degree at least two, so each component contains taxa and the induced character is convex. For each internal edge the representatives reached in the other two directions at either endpoint avoid its color. The cut therefore forces the quartet separating the two endpoint pairs. Consistency of the forward choices then gives [unique reconstruction](SEPARATED.md#3-reconstruct-by-adjoining-one-vertex-at-a-time), including against unresolved competitors. This proves the induction step.

## Verification scope

Run `python3 scripts/seven_tail.py` with Python 3.10 or later and assertions enabled. The checker generates labelled clusters from Prüfer codes, verifies template coverage and all local path conditions, tests the balancing rules over 100 cluster orders, and checks the integer bounds in the exchange step. The [output](results/seven_tail.txt) includes the exceptional cases. Its order-eight check identifies the degree pattern. Excluding that pattern at these leaf counts, the global construction and the induction remain mathematical arguments for external review. The finite bases and the lower bound require separate evidence.
