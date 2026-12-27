# Removing 24–28 leaves from the required census

[Combined draft](ARGUMENT.md) · [Local path conditions](SIX.md) · [Checks](scripts/five.py) · [Output](results/five.txt)

**Supplementary proof draft, 2026-12-27.** This route replaces 11,335,990 individual checks by a short family argument. Only the 206,993 shapes at 19–23 leaves remain as computational bases. The earlier checks at 24–28 serve as corroboration. The reduction needs independent review.

## Reduce by five leaves whenever possible

Fix 24 ≤ n ≤ 28, so five characters suffice if the construction works. A cherry is a pair of leaves with common parent. Two cherry parents sharing a neighbor in the internal tree form a close pair. Such pairs form a matching, since three at a neighbor would exhaust a six-leaf tree. With c cherries and p close pairs we can select c−p mutually separated cherries. If c−p ≥ 5, use [the five-pair lift](ARGUMENT.md#3-nine-or-more-cherries-from-29-leaves-onward) on any five. The proof there only needs separation, a nonempty remainder and a defined tree at n−5. Thus it applies here using 19–23.

Now c ≤ 8 and p ≥ c−4. Delete the taxon leaves and use the terminology of [the six-color lemma](SIX.md). The b = c−2 bare vertices have degree three in the internal tree. There are at least b−2 bare vertices each directly adjacent to two cherry parents. Call these vertices paired. Each has at most one bare neighbor. There are only **two** potentially unpaired bare vertices when b ≥ 2.

Consequently a connected cluster of bare vertices has at most two vertices of degree at least two within that cluster. For order ≥ 3 its shape is a star or two adjacent centers with one or two tips each. Order six would require two centers with four paired tips. Those tips would terminate all branches, giving n = 16. Order five has three paired tips and two centers. The only unused direction is the third edge of its degree-two center. This case is handled separately below. Also an order-four star and an order-two cluster cannot coexist. They need at least three unpaired vertices, the center and the two ends of a connecting path between the clusters.

## Local assignments

Use the path choices and encoding from [SIX.md](SIX.md). Each digit colors an edge, starting with the indicated bare edges and appending the outward edges in vertex order. Use distinct colors on clusters of order one and two, in any order. The following table covers the rest.

| Bare edges | Colors | Forward vertices |
|---|---|---|
| 01 12 | 2034412 | 2 3 6 5 |
| 01 12 23 | 303411242 | 2 4 7 6 8 1 |
| 01 02 03 | 023134342 | 4 2 6 1 8 1 |
| 01 02 03 34 | 01342343120 | 5 2 7 1 4 1 10 9 |

The first three rows satisfy both local conditions. The last satisfies the first everywhere. For the second, only at vertex 3 on entering from the nonbare direction do the two onward paths share a color. Their intersection is {2}. The incoming edge there has color 1. Ensuring the next edge outside the cluster has color 0 therefore suffices for the representative choice. This uses the same quartet reconstruction as in the six-color lemma.

**Order five.** With b = 5 the unused direction leads down a chain to the final cherry. With b = 6 the sixth bare vertex is paired and the chain ends there. All degree-two internal vertices must lie on this chain. In the first case use the first n−14 digits of `03030424214121` on its unmarked edges, starting just after the marked edge at vertex 3. In the second case use the first n−17 digits of `03034214121`, then assign the mark entering the sixth vertex color 0 and its two other edges colors 2 and 4. Indeed there are n−3 internal edges, of which respectively 11 and 14 are marked. These strings give proper colorings at all five sizes with at most five uses per color. This completes the order-five case.

## Completing the other clusters

Write t for the number of marked edges, which equals 3b minus the number of bare-to-bare edges. We use five colors throughout. For t = 18 all bare vertices are isolated. Use the [separated construction](SEPARATED.md). For t = 17 see below.

For t ≤ 16 process the conflict forest of clusters beginning with a largest cluster, as in SIX.md. The first three rows of the table have sorted loads (1,1,1,2,2), (1,2,2,2,2), (1,1,2,2,3). Two order-three clusters can use disjoint pairs of doubled colors, giving (2,3,3,3,3). Within either load group in the second cluster, at least two colors are interchangeable to avoid a parent conflict. All other subsequent clusters have order one or two. Give their 3 or 5 edges distinct colors of lowest current loads, permuted to avoid the single possible clash. This preserves a difference of at most one between loads whenever it holds initially. After a star only order-one clusters can follow. The first brings the star loads to (2,2,2,3,3).

When inserting an unmarked edge E, use any color with spare capacity allowed by adjacency. If none is available, at least three allowed colors are full. Some forbidden color a has spare capacity, since fewer than n−3 ≤ 25 edges have been colored. Let l(i) be the number of marked edges of color i. Each of the at most four a-edges touches at most two unmarked edges, reduced by one for each marked a-edge since one endpoint is bare. One incidence is with E. Thus at most **7−l(a)** already colored unmarked edges touch a color-a edge. Any three full allowed colors supply more candidates than this.

- If t ≤ 10, the three largest marked loads sum to at most seven, including the lone star case. At least 15−7 = 8 candidates are available.
- If 11 ≤ t ≤ 15, all loads are two or three. At least six candidates are available and at most five blocked.
- If t = 16 the loads are (3,3,3,3,4), giving at least five candidates and at most four blocked.

Move an unblocked candidate into color a, then give E the freed allowed color. All marked assignments survive. This finishes the coloring.

**The case t = 17.** There is one cluster of order two and four isolated bare vertices. At least three of the isolated vertices are paired, since at least four bare vertices are paired and both ends of the order-two cluster cannot be paired in a larger tree. Assign the five colors once each on the order-two cluster. Choose three paired isolated vertices to leave until last. Give the remaining isolated vertex colors 0,1,2 avoiding any clash with the order-two cluster. Each of the three reserved vertices is terminal in the reduced tree of bare vertices, so it can have at most one boundary conflict. Assign those three vertices palettes {0,3,4}, {1,3,4}, {2,3,4} respectively, using 3 or 4 toward the rest of the tree to avoid the possible clash.

The loads are (3,3,3,4,4). Every color of load three has at least one marked edge going directly to a cherry parent. That edge touches no unmarked edges. Thus any spare forbidden color a blocks at most three candidates, by subtracting one more for that terminal edge when l(a) = 3. Three full allowed colors supply at least 15−11 = 4 candidates. The same exchange finishes the coloring.

All five-color constructions now give the representatives of [SIX.md](SIX.md) and the [quartet argument](SEPARATED.md#3-reconstruct-by-adjoining-one-vertex-at-a-time) applies unchanged. Run `python3 scripts/five.py` with assertions enabled for the template checks, chain checks, and ordinary load inequalities. The script does not verify the structural case analysis or induction.
