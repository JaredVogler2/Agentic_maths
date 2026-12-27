# A lower bound for leapfrogs modified by diagonal flips

[Problem](README.md) · [Example checker](scripts/flip.py) · [Inputs](results/flip_inputs.json) · [Results](results/flip.txt)

**Proof draft, 27 December 2026.** We test the numerical target C ≥ ⌈(v−20)/10⌉ for a class of fullerenes described by construction. C is the largest number of pairwise vertex-disjoint facial hexagons whose removal leaves a perfect matching. This result neither assumes the wording of the original conjecture nor asserts priority. The [earlier statement audit](../../publication_scout/opportunities/PS-L077_fullerene-clar-lower-bound/literature/CWY_STATEMENT_RECHECK_2026-10-05.md) already records related leapfrog work by [Carr, Wang and Ye](https://doi.org/10.1016/j.disopt.2014.05.002). The exact overlap, including the literature on Stone–Wales transformations, needs checking.

## Construction and claim

Start with any fullerene G on N vertices, using the convention of a simple cubic 3-connected plane graph with pentagonal and hexagonal faces. Insert a center in each face and join it to that face's vertices, retaining the original edges. This gives a triangulation whose dual is the usual leapfrog of G.

Select k ≥ 1 original edges such that their 2k incident faces are **distinct pentagons**. For each selected edge uv with incident face centers x and y, replace the diagonal uv in triangles uvx and uvy by xy, giving triangles uxy and vxy. Take the dual F of the modified triangulation. Then

    v(F) = 3N
    C(F) ≥ ⌈(N−2k)/3⌉ = ⌈(v(F)−6k)/9⌉.

Consequently this class meets the target whenever v ≥ 60k−180. A fullerene has just 12 pentagons, so k ≤ 6 and **every member at v ≥ 180 meets the target**. This says nothing about unrelated graphs at those orders. For smaller v compare the two rounded bounds directly. Failure of that comparison is inconclusive.

## Proof

At a cubic vertex any two incident edges border a common face. Thus the k selected edges have distinct endpoints. The centers involved are also distinct. Each flip acts on its own two triangles and the new diagonal joins previously nonadjacent vertices. The modified map is a simple plane triangulation. Its dual is therefore simple, cubic and 3-connected. The original vertices started at degree six in the triangulation and the selected endpoints lose one. The chosen centers go from degree five to degree six. All other degrees remain five or six. There are still two triangles per original edge and therefore 3N vertices in the dual.

Mark every unflipped original edge and every replacement diagonal in the triangulation. Each triangle contains exactly one marked edge, both before and after the flips. Their duals form a perfect matching M of F. Every original vertex untouched by the flips has three marked edges alternating with three unmarked ones in cyclic order. Its dual hexagon is M-alternating, meaning its six vertices are paired within the face by M.

Two such hexagons share a vertex precisely when the corresponding original vertices still share an edge, since dual vertices are triangles. Thus their conflict graph is G with the 2k endpoints deleted. Every nonempty induced subgraph of this remainder has some vertex of degree at most two. Indeed its vertex set is a proper nonempty subset of connected cubic G and some edge leaves it. Repeatedly remove a vertex of degree at most two. Color in reverse order with three colors, always avoiding those of the at most two colored neighbors.

The largest color class has at least ⌈(N−2k)/3⌉ members. Their hexagons are disjoint and removing them deletes whole matched pairs, so the rest of M still covers the remainder. This proves the bound constructively. The displayed order condition follows by comparing the unrounded expressions.

## A reusable matching test

The same reasoning yields a sufficient condition outside this construction. In any fullerene on v vertices choose a perfect matching M. Make a graph J on the a M-alternating hexagons by joining those that intersect. Two intersecting faces both contain the unique matched edge at a shared vertex. Each alternating hexagon has three matched edges, each incident to just one other face. Thus J has maximum degree three. Write d = v−3a, the number of incidences of a matched edge with a face that is not an alternating hexagon.

If a two-color assignment on J leaves t monochromatic edges, delete one endpoint of each such edge. The remainder is bipartite, giving a color class of at least ⌈(a−t)/2⌉ disjoint alternating hexagons. It follows that

    C ≥ ⌈(v−d−3t)/6⌉.

In particular 5d+15t ≤ 2v+60 suffices. For this graph the fewest monochromatic edges equals the fewest vertices whose deletion makes it bipartite. One inequality follows from the deletions just described. Conversely color such a bipartite remainder and restore deleted vertices in any order, each time opposing the majority color of the restored vertex's already colored neighbors. Each step creates at most one monochromatic edge because the degree is at most three. A fixed matching can miss a larger Clar cover, so a poor bound cannot certify a counterexample.

## Examples and checks

Run `python3 scripts/flip.py` with Python 3.10 or later and assertions enabled. The [input file](results/flip_inputs.json) holds the oriented face cycles and six selected edges of three parent graphs. Using the same pinned buckygen source as [the census](scripts/clar_sweep.sh), these came from records 1, 65 and 148 (one-based) of `buckygen -d 20d`, `buckygen -d 60d` and `buckygen -d 80d` respectively. They were selected for the existence of six suitable edges. The checker operates directly on the stored maps. It checks face incidence and Euler characteristic, performs the first k flips for each k from one through six, builds the dual, checks the matching and verifies all residual matching edges after deleting the constructed hexagons.

All 18 examples met the numerical target. With all six flips the explicit constructions had 4, 28 and 33 hexagons at v = 60, 180 and 240, respectively. The corresponding numerical targets were 4, 16 and 22. The 60-vertex example illustrates why a guarantee below the target need not indicate failure. These are lower bounds on selected examples. No test of maximality or pairwise nonisomorphism is implied.
