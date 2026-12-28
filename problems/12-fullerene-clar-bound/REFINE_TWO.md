# An exact reduction for frequency two

[Problem](README.md) · [Higher frequencies](REFINEMENTS.md) · [Search and verification](scripts/refine_two.cpp) · [Counts](results/refine_two.txt)

**Proof draft and finite check · 28 December 2026.** Let G be any fullerene with N vertices and G₂ its [frequency-two refinement](REFINEMENTS.md), on 4N vertices. The following formula expresses its Clar number entirely on G. It gives a short explanation for the icosahedral C₈₀ exception and a sufficient condition on an arbitrary parent G. It does not yet prove that the condition always holds.

## The formula

Choose a partial matching R of G. Assign every vertex outside R, meaning every vertex not incident to an edge of R, to one of its three incident faces. On each face x of G mark

* the two endpoints of each boundary edge belonging to R,
* every vertex assigned to x.

Call the choice admissible if the unmarked vertices on each face can be matched along that face boundary. Thus an entirely unmarked face must be a hexagon. On a partly marked face every consecutive run of unmarked vertices must have even length. Let b count the entirely unmarked hexagons. Then

    C(G₂) = max (|R| + b)

over all admissible choices. In every such choice

    |R| ≤ N/2 − 6.

To prove this, index the four vertices of G₂ over each parent vertex a as a center and the three corners (a,x) where x runs over the faces at a. This is the subdivision of one dual triangle into four. The center is adjacent to its three corners. For fixed x the corners follow a cycle in the parent face order. This accounts for all edges of G₂.

The hexagons are of two kinds. Each old hexagon x gives the cycle of its six corners. Each parent edge ab with incident faces x,y gives a hexagon consisting of the two centers and the four corners (a,x), (a,y), (b,x), (b,y), around the midpoint of the corresponding dual edge. These are all possibilities since the refined dual vertices are old points and midpoints.

In a Clar cover the selected midpoint hexagons give a matching R since they consume both centers. Every other center must be matched to a corner, which specifies the assignment. Exactly the marked corners are consumed by these operations. Each selected old hexagon is entirely unmarked and could be replaced by three boundary edges, so the unmarked corners are matchable as required. Conversely an admissible choice selects all its midpoint hexagons, matches each remaining center according to its assignment, selects every entirely unmarked hexagon and pairs the remaining corners in their runs. The pieces are disjoint and exhaustive. This proves the equality.

An old pentagon must have an odd number of marked corners. Edges of R mark two apiece, so every pentagon receives at least one assignment. This leaves at most N−12 vertices for R, proving the inequality.

## The exceptional dodecahedral parent

When G is the dodecahedron, N = 20 and b = 0. Thus C(G₂) ≤ 4. The first row of the [check](results/refine_two.txt) realizes four, giving equality versus the required six. The argument gives an upper bound without counting Clar covers. The earlier [polynomial computation](results/clar_polynomial.txt) also gives four for the archived icosahedral example. The present check uses the construction directly, with no isomorphism comparison to the archived labeling.

## A smaller search problem

Equality in the bound on |R| means each pentagon gets one assigned vertex and no hexagon receives any. Choose twelve distinct vertices, one on each pentagon, and match every remaining vertex of G. The local test becomes particularly simple.

* On each pentagon deleting the assigned vertex leaves a four-vertex path with a unique perfect matching. Every edge of R on that pentagon must belong to it.
* On each hexagon all edges of R on its boundary must lie in one of the two alternating matchings of that boundary.

Indeed, matching the unmarked runs and adding the boundary edges of R gives these local perfect matchings, and deleting the edges of R from the local matchings proves the converse. Existence of such a choice implies C(G₂) ≥ N/2−6, enough to meet ⌈(4N−20)/10⌉ whenever N ≥ 40. For smaller parents one can also count b.

The [solver](scripts/refine_two.cpp) covers the N parent vertices and twelve pentagon labels exactly once by parent edges or assignments to the incident pentagon. It keeps the remaining possibilities for each local matching and prunes branches with too few untouched hexagons. A separate verification function ignores those possibilities. It takes the returned pairs and builds the corresponding cover on the 4N vertices using the center and corner description, testing each residual run and full coverage. This is an internal verification in the same executable and shares the face reconstruction with the search. A search budget limits runtime. An unsuccessful search would be inconclusive.

## Finite evidence

The program found and checked choices attaining |R| = N/2−6 on all 131,199 generated parent records through N = 80. The 131,198 records with N ≥ 24 also met the target after counting untouched hexagons. The child orders range from 96 to 320 in that group. The table reports the smallest constructed cover size at each order, not the minimum of the optimal Clar numbers. This tests a family and does not extend the general census to order 320. The counts depend on buckygen and do not imply distinctness of the children. We have no proof of existence of these choices for every larger parent.

To rerun use the buckygen 1.1 source directory pinned by [the earlier driver](scripts/clar_sweep.sh), with the same three source and guide hashes, and C++17 with support for unsigned 128-bit integers. From the problem directory set BUCKY to that source directory and run

```bash
set -eo pipefail
work=$(mktemp -d)
gcc -O3 "$BUCKY/buckygen.c" -o "$work/generate"
g++ -O3 -std=c++17 scripts/refine_two.cpp -o "$work/check"
"$work/generate" -d -S12 80d | "$work/check" | diff -u results/refine_two.txt -
```
