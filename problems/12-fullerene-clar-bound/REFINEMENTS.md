# Clar covers of triangular refinements

[Problem](README.md) · [Local checker](scripts/refinement_tiles.py) · [Frequency two](REFINE_TWO.md)

**Proof draft · 28 December 2026.** Let G be any simple cubic 3-connected plane fullerene with N vertices. Divide each edge of its dual triangulation into k equal segments and each triangle into the usual grid of k² little triangles. Take the plane dual again to obtain Gₖ. This is the (k,0) Goldberg–Coxeter construction. The triangulation is simple, the old vertices keep their degrees, and each new vertex has degree six. Thus Gₖ is a fullerene on v = Nk² vertices.

**For every k ≥ 3, Gₖ satisfies C ≥ v/10.** Here C is the maximum number of disjoint hexagons whose removal leaves a perfect matching. This implies the rounded target ⌈(v−20)/10⌉. The proof uses a matching or a three-edge-coloring of the parent, with no assumption on its Clar number. The result includes orders outside multiples of six. For example, the dodecahedral parent with k = 4 gives v = 320 and at least 40 disjoint hexagons.

| Frequency k | Guaranteed C divided by N |
|---|---:|
| 0 modulo 3 | k²/9 |
| 1 modulo 3, k ≥ 4 | k(k−1)/6 |
| 2 modulo 6, k ≥ 8 | k(k−2)/6 |
| 5 modulo 6, k ≥ 17 | k(k−5)/6 |
| 5 | 5/2 |
| 11 | 16 |

The theorem only applies when the specified subdivision exists. For instance, no order below 180 can arise with k ≥ 3, since N ≥ 20. The general question remains open, and [frequency two](REFINE_TWO.md) includes a counterexample. We have not established priority for these bounds or constructions.

## The local rule

A vertex of Gₖ is a little triangle. A selected hexagon centered at a new grid point consumes the six little triangles incident to that point. An edge of a residual perfect matching consumes two little triangles sharing a side. We give covers inside each old triangle, counting a center on an old edge with weight 1/2 on either side. Centers on an old edge must agree from both sides. Likewise any request to pair a little triangle across an old edge must be reciprocated at the same segment. These two conditions suffice to glue the local covers because we never select centers at old vertices.

Give the grid points in an old triangle nonnegative integer coordinates (i,j,h) with i+j+h = k. Side 0 is i = 0, side 1 is j = 0 and side 2 is h = 0. Write e₀,e₁,e₂ for the unit coordinate vectors. The little triangles are

* U(t), with vertices t+eₛ for s = 0,1,2 and coordinate sum of t equal to k−1,
* D(t), with vertices t+eₛ+eᵣ for s < r and sum of t equal to k−2.

All entries of t are nonnegative. To pair U(t) in direction s use D(t−eₛ) if tₛ > 0. If tₛ = 0, request the pair across side s on the segment of U(t). These rules specify individual edges of Gₖ.

For a distinguished side in each old triangle, take a perfect matching of G and use side 0 for the side crossed by its matching edge. A common side is distinguished on both sides or neither. Such a matching exists by Petersen's theorem for bridgeless cubic graphs. When three side types are needed we use a proper three-edge-coloring of G. For completeness, four-color the dual vertices by the elements of the two-dimensional vector space over the field with two elements. Assign each side the sum of its endpoint colors. The three sums on each triangle are distinct and nonzero, proving the required property by the four-color theorem.

## A common construction when k is not divisible by three

First exclude k = 5,11. Choose a set L of integers in [2,k−2] closed under d ↦ k−d, with successive entries at least three apart. Select exactly the grid points for which |j−h| belongs to L. On side 0 this prescription is unchanged by reversing the side. On the other two sides the selected positions from one endpoint are L itself, so those sides are interchangeable and can each be reversed. The extreme positions 0 and k are excluded, hence no old vertex is selected.

For either U(t) or D(t) the three values j−h at its vertices are y−1, y, y+1 where y = t₁−t₂. At most one of the three lies in L or its negative, by the spacing and the exclusion of 0 and 1 from L. This proves disjointness. If none lies there, pair each such U(t) in direction 0. Every D(t) left uncovered is paired exactly once because U(t+e₀) has the same y. On side 0 the requests are preserved by reversal, which merely negates y. Thus the remaining triangles are perfectly matched.

For each d in L, the line j−h = d starts at (k−d,d,0). It contains one grid point for each h from 0 to ⌊(k−d)/2⌋. The first point has weight 1/2 and the last has weight 1/2 if k−d is even. The total weight is (k−d)/2. Including j−h = −d doubles this. By symmetry the sum of k−d over L is k|L|/2. This is the contribution of each old triangle.

* For k = 3r+1 use 2,5,…,k−2. There are r entries.
* For k = 6p+2 or 6p+5 use 2,5,…,3p−1 and their reflections in k/2. The middle gap is respectively four or seven. There are 2p entries.

These counts give the three quadratic rows for the indicated frequencies. The weakest ratio on each row is at its smallest k and exceeds 1/10 after division by k².

## Two small templates

For **k = 5**, label the sides 0,1,2 by a three-edge-coloring. On side 1 choose either of its two interior grid points nearest the midpoint, once for the shared side. Select the three centers

    (0,1,4)   (0,4,1)   (1,2,2)

and this chosen point of side 1. Pair U(2,1,1) in direction 2 and U(2,2,0), U(4,0,0) in direction 0. The remaining internal pair depends on the choice.

| Chosen center | U(t) | Direction |
|---|---|---:|
| (3,0,2) | U(1,0,3) | 2 |
| (2,0,3) | U(3,0,1) | 0 |

Request pairs for U(1,3,0) and U(3,1,0) across side 2. The two requests are symmetric under reversal, as are the centers of side 0. This covers the 25 triangles with one interior center, three shared centers, four internal pairs and two outward requests. The contribution is 5/2.

For **k = 11**, use the distinguished side 0 as before. Select grid points satisfying any one of

    |j−h| = 2
    |j−h| = 5 and i ≤ 4
    |j−h| = 9 and i ≤ 2.

For the internal pairs use direction 0 for every U(t) in the following list.

    (i,(10−i)/2,(10−i)/2)   for i = 2,4,6,8,10
    (1,1,8)   (1,8,1)   (3,0,7)   (3,7,0)   (6,0,4)   (6,4,0)

Request pairs across the middle segment of each side for U(0,5,5), U(5,0,5), U(5,5,0) respectively. The selected positions on side 0 are 1,3,8,10 and on the other sides are 2,9. They are symmetric under reversal. There are twelve interior centers, eight shared centers, eleven internal pairs and three outward requests. This gives weight 16.

The small templates can be verified by finite substitution. Start each U(t) and D(t) with the number of its listed centers among its three corners. Add one at both endpoints of each internal pair and one at each outward request. All entries are one in each of the three cases. The [checker](scripts/refinement_tiles.py) carries out these integer checks, compares the boundary positions and repeats the tests for the common construction through k = 64. [Local results](results/refinement_tiles.txt) count all outward requests separately.

```bash
python3 scripts/refinement_tiles.py | diff -u results/refinement_tiles.txt -
```

## Multiples of three

In each old triangle take X to consist of the points with i ≡ j ≡ h modulo three. Since k is divisible by three this is equivalent to j−h ≡ 0, so every little triangle has exactly one such vertex. The definition agrees on old edges and includes every old vertex.

The complementary vertices B have degree six. Around each of them the neighbors alternate between X and B. The edges with both ends in B pair all little triangles, because each little triangle has one such side. Thus all the hexagons centered in B alternate on this matching. There are v/3 of them by counting the two B corners in each triangle. Their conflict graph is the cubic graph induced by B. It is connected since a walk through a point of X can detour through its cyclic list of neighbors, all in B.

Delete one vertex of this connected cubic graph. Each remaining nonempty induced subgraph has a vertex of degree at most two, since some edge leaves its vertex set in the connected original graph. Remove these vertices successively and color in reverse order with three colors. A largest class yields at least ⌈(v/3−1)/3⌉ = v/9 disjoint hexagons, where 9 divides v. Their removal preserves a perfect matching on the remainder. This is the familiar leapfrog argument included to make the frequency range explicit.
