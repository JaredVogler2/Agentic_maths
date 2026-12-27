# A second construction for odd numbers of characters

[Main manuscript](LINEAR_BOUND.md) · [Stress tests](PALETTE_TESTS.md)

**27 December 2026.** This proof avoids the cherry extension in Section 4. It works entirely by assigning groups of colors. Use k, H, L and the preliminary choice of root from Section 3 of the manuscript. Thus 2H+L = mk after padding, units have weight one, and forks have weight two. A group of three colors may receive an independent set of weight 3k. Deleting it leaves a forest. No conflict with another palette can arise across the deletion boundary.

## Odd m ≥ 11

If H ≥ 3k, first take k modulo 2 units. When removing one unit from three, take the middle of a concatenation of the paths so the two remaining units are nonadjacent. If k is odd there is a unit because L is odd. Removing the neighbors of the selected unit excludes at most two forks. The larger side of a bipartition of the remaining fork forest contains at least ⌊3k/2⌋ vertices. Choose that many. The selected set has weight 3k. For even k no unit was taken, so the original two-unit convention suffices.

If H < 3k, select t = ⌈H/2⌉ independent forks by bipartition, then 3k−2t independent units avoiding them. This is nonnegative since H ≤ 3k−1. At least L−3t units are available and

    L−3t − 2(3k−2t) = (m−6)k − 2H + t ≥ 5k − 3H/2 > 0.

The available forest is bipartite. At least L−3k+2t ≥ 8k−H > 5k units remain.

In both cases the remaining (m−3)k weight is handled by Lemma 3 of the manuscript with p = (m−3)/2 ≥ 4.

## The case m = 9

Let S be the odd positions on each unit path as in Section 4, s = |S|, b = L−s. If s ≥ k take a singleton palette exactly as in the manuscript, leaving four pairs of colors.

Suppose s < k. We construct a triple palette so that the remaining graph after pairing units has maximum degree at most three. Begin by selecting S. Its complement among the units consists of b pairwise nonadjacent vertices, each with at least one selected neighbor. Each has degree at most one after removing S.

Since L ≡ k modulo two, the number of selected units already has the parity of k when b is even. If b is odd, change the choice as follows.

- If an isolated unit exists, omit one such unit.
- If b ≥ 3 and there is no isolate, omit the first selected endpoint of a path. At most two residual units can then have degree two, namely that endpoint and its previously unselected path neighbor. All other residual units have degree at most one. The only possible edge within the residual units is between the two named vertices.
- If b = 1 with no isolate, the only path has two or three vertices. The two-vertex possibility was excluded by the choice of root. For a three-vertex path select the middle vertex alone. The residual endpoints have degree at most one.

Write u for the resulting number of selected units, either s or s−1. The original S had at most 2s−b fork neighbors. In fact at least b of its available incidences go to unselected units. Deleting a selected vertex cannot increase its neighbor set, and the replacement middle vertex above has no fork neighbors. Hence the number of available forks is at least

    H − (2s−b) = (9k−5s+b)/2 ≥ 3k−s+1 ≥ 3k−u,

using s ≤ k−1. A larger bipartition class supplies (3k−u)/2 independent forks. This completes the triple.

The remaining number of units is even. Pair them without adjacency. In the endpoint case with b ≥ 3, the two named vertices can be paired separately with two of the other b−1 units. Elsewhere arbitrary pairs of the independent residual units work. Each contracted pair has degree at most three, and at most two pairs have degree three. Forks have degree at most three.

No component of this contracted graph is K₄ or K₃,₃. Such a component on q = 4 or 6 vertices would require 3q/2 edges lifting to a forest on at most q+2 vertices, since only two degree-three vertices could represent pairs. But 3q/2 > q+1. The [subcubic equitable coloring theorem of Chen, Lih and Wu, as summarized by Kierstead and Kostochka](https://scispace.com/papers/every-4-colorable-graph-with-maximum-degree-4-has-an-19u21gl54k?utm_source=chatgpt&utm_medium=tool), therefore gives an equitable three-coloring. If applied component by component, permute the color classes so the largest new classes go to the currently smallest totals, preserving discrepancies of at most one. The graph has 3k vertices, hence exactly k per class. Expanding the pairs gives three palettes of size two. Lemma 2 of the manuscript proves uniqueness.

## Scope of the check

The [program](scripts/palette.cjs) verifies actual assignments for its generated cases. It constructs equitable colorings by bounded search, which can fail to find an existing coloring in general. The proof uses existence theorems and is independent of this search. The primary proof in the manuscript also avoids using the subcubic theorem.
