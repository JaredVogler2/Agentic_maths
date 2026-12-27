# Every specified flip count works at every parent order

[Problem](README.md) · [Construction](FLIPS.md) · [Earlier order threshold](FRIES.md) · [General pairing test](PENTAGON_PATHS.md) · [Examples](results/cap_contractions.csv)

**Proof draft · 27 December 2026.** Every fullerene obtained by the [specified flips](FLIPS.md) meets the numerical target C ≥ ⌈(v − 20)/10⌉. This removes the previous sufficient threshold of 90 within that construction. The proof uses the prescribed perfect matching and elementary properties of the parent map. A contraction also gives examples in both even residue classes outside multiples of six. Neither claim addresses all fullerenes, and priority remains unverified.

## All orders

Use the original notation. The parent G has N ≥ 20 vertices and twelve pentagons. Each of k selected edges pairs two distinct pentagons, with no pentagon used twice. In the child of order v = 3N, the matching from [the construction](FLIPS.md) provides an alternating hexagon for each parent vertex outside the 2k selected endpoints. Their conflict graph is the subgraph of G induced by those untouched vertices. Thus each independent set there certifies a Clar cover.

For 1 ≤ k ≤ 4, the elementary three-color proof already gives

    C ≥ ⌈(N − 2k)/3⌉ ≥ ⌈(3N − 20)/10⌉,

since (N − 8)/3 − (3N − 20)/10 = (N − 20)/30. The unmodified case k = 0 also works by deleting one arbitrary vertex before three-coloring, using the same proof.

For k = 6, delete the six selected edges in G. Every surviving simple cycle has an even number of pentagons inside. In fact the two faces of each pair lie on the same side, since the dual arc between their centers crosses only the deleted edge. The sum of the lengths of the enclosed faces has the parity of the cycle length. Hence every cycle is even. The untouched vertices therefore induce a bipartite graph and

    C ≥ (N − 12)/2 ≥ (3N − 20)/10.

Here the left side of the second inequality is integral since N is even. This case can also be seen in the [child triangulation](PENTAGON_PATHS.md). The two new pentagons of each flip are joined through a nonalternating center at zero cost.

For k = 5, join the remaining two pentagons by a shortest path in the **parent dual**, of length d. Delete the five selected parent edges and all edges crossed by the path. The same pairing and parity argument shows that the remaining graph is bipartite. Among the untouched vertices discard at most d more vertices, one endpoint of each crossed edge still present in their induced graph. This leaves an induced bipartite subgraph and gives

    C ≥ ⌈(N − 10 − d)/2⌉.

The parent dual is a simple plane triangulation, hence 3-connected, and has N/2 + 2 vertices. We claim d ≤ (N − 2)/6. This is immediate when d ≤ 2. For d ≥ 3 partition by distance from the first terminal. Layer 1 has at least five vertices. The five neighbors of the last terminal need not all belong to layer d − 1, but they all belong to layers d − 1 and above. They are distinct from the last terminal. Each layer numbered 2 through d − 2 separates the terminals and has at least three vertices. Consequently

    N/2 + 2 ≥ 2 + 5 + 5 + 3(d − 3) = 3d + 3.

For N ≥ 26 this implies d ≤ 2N/5 − 6, sufficient even before rounding. For N = 20, 22, 24 (the middle order is vacuous) the bound gives d ≤ 3, and the respective rounded guarantees 4, 5, 6 meet the targets. This completes the proof.

## A reduction preserving these certificates

Work in the triangulation dual to any fullerene, with marked edges dual to a specified perfect matching. Suppose a marked edge uv joins two degree-five vertices and the opposite vertices x,y of its two incident triangles both have degree six. Contract uv to a vertex w, deleting the two triangles and identifying the resulting two copies each of wx and wy.

There are no further common neighbors of u,v, since every 3-cycle in a fullerene dual bounds a face by the [cyclic edge-connectivity argument](FRIES.md). The contraction therefore gives another simple plane triangulation. The new degree of w is 5 + 5 − 4 = 6. Both x and y drop to degree five. No other degrees change. All four sides identified in pairs were unmarked, so the surviving triangles still contain exactly one marked edge apiece. In the primal this deletes a matched pair of vertices.

Neither x nor y was alternating, since each touched a triangle whose opposite side was marked. The vertices u,v were pentagons. Every former alternating hexagon thus retains its six triangles and their matching, so any disjoint family certified with that matching survives. Each such contraction reduces v by two and cannot raise the target. The result applies repeatedly while the stated local conditions hold.

## Two infinite families of examples

Take r ≥ 1. Make two disjoint caps, each with indices modulo five, pentagon A₀A₁A₂A₃A₄ and five pentagons

    Qᵢ = (Aᵢ₊₁, Aᵢ, Bᵢ, Cᵢ, Bᵢ₊₁).

For r = 1 join corresponding C vertices of the two caps with five edges. For larger r insert r − 1 ten-cycles between the caps. On each cycle attach five alternate vertices to the preceding ring or cap and the other five to the next, preserving cyclic order. This closes the sphere with r layers of five hexagons. The map is cubic with N = 20 + 10r vertices. Each face is simple and any two faces meet in at most one edge, with no additional intersection, giving a simple triangulation as its dual.

On each cap flip A₀A₁, A₂B₂ and A₄B₄. They pair the central pentagon with Q₀, Q₁ with Q₂ and Q₃ with Q₄. The retained marked edge A₁A₂ on each cap has degree-five endpoints after the flips. Its two opposite vertices are the centers of the central pentagon and Q₁, now both of degree six. The two caps give disjoint contraction sites. Contracting on one or both gives orders

    v = 58 + 30r    or    v = 56 + 30r.

Both retain at least (N − 12)/2 = 4 + 5r disjoint alternating hexagons. The [checker](scripts/cap_contractions.cjs) constructs the maps for r from one through ten, checks vertex links, degrees and matched triangles, and follows the same independent set through both contractions. The checker function ran in V8. The Node command below is for replay.

```bash
set -eo pipefail
node scripts/cap_contractions.cjs | diff -u results/cap_contractions.csv -
```
