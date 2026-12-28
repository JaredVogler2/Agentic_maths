# A transfer bound for the (3,1) fullerene family

[Research log](README.md) · [Local and graph checks](scripts/chiral31.py) · [Recorded output](results/chiral31.txt) · [Earlier matching bound](RUNS.md)

**Proof draft · 28 December 2026 UTC.** Let G be any fullerene on N vertices. Its (3,1) Goldberg–Coxeter transformation H has 13N vertices. Write C for the Clar number, the largest number of vertex-disjoint hexagonal faces whose deletion leaves a perfect matching. Then

    C(H) ≥ N + 7 C(G).

A sharper construction uses the arrangement of the selected hexagons. For **any** Clar cover of G with c hexagons and its residual matching we obtain

    N + 7c + D   hexagons of H,       D = (N−6c)/2 − 6 − o* ≥ 0.

Here o* counts unselected parent hexagons bearing two opposite marks. Mark a boundary edge of such a hexagon if it belongs to the residual matching or if the face across that edge is selected. These marks are defined locally on the unselected face. With c = 0 the formula recovers the (3,1) case of the [run count](RUNS.md). Each selected parent hexagon gives thirteen disjoint child hexagons, including the original site itself. Each remaining parent vertex gives at least one more.

## Consequences and scope

- **Unconditional additive bound.** If N > 20 then C(H) ≥ N + 9. At N = 20 the construction gives 24. Thus all parents through order 36 give the original numerical target, independently of any census.
- **Strong target.** A parent cover of size c ≥ 3N/70 implies C(H) ≥ ⌈13N/10⌉. At N = 80 even a parent with just four selected hexagons gives at least 108 at order 1,040, exceeding the stronger threshold of 104.
- **Original numerical target.** A cover of size c ≥ (3N−20)/70 suffices for C(H) ≥ ⌈(13N−20)/10⌉. In particular a parent meeting its own rounded target ⌈(N−20)/10⌉ suffices whenever N ≥ 30. At N ≥ 36 that parent hypothesis even gives the strong target.
- **Reduction for new counterexamples.** If a (3,1) child misses the original numerical target, *every* parent representation of this type has C(G) < (3N−20)/70. By the additive bound N ≥ 38, so the parent itself violates the original numerical target. Each of the [eight recorded exceptional graphs](results/clar_polynomial.txt) has C(G) ≥ 3N/70, so none can produce such an example. Therefore no (3,1) child can be a least-order counterexample outside the eight listed graphs. This implication requires no assumption about completeness of any graph generator. This is a descent statement. It leaves open the possibility of an unrecorded parent violating the weaker bound.

Thus the earlier [parent witnesses through order 126](COVERS.md) also give a family conclusion through child order 1,638 when combined with the [matching checks through parent order 100](RUNS.md#6-checks-and-limitations). The [128 and 130 records](WIDE.md) would extend this to 1,690, subject to their stated replay caveat. This use of existing finite data does not constitute a new census.

### The additive bound

For completeness we give the short standard resonance argument. A fullerene with N > 20 has a hexagon F. Every such F can serve as a one-face Clar cover. If removing its vertices left no perfect matching, Tutte’s theorem and parity would give a set S in the remainder for which the number of odd components after deleting S is at least |S| + 2. Each sends at least three edges to S or F by 3-edge-connectivity, while at most 3|S| + 6 edges are available. Equality holds throughout. There are no edges inside S and no even components, since any even component would require a boundary edge.

Each odd component has edge boundary three. A nonsingleton such component would contain a cycle by the cubic degree sum, while F supplies one on the other side. This contradicts the [cyclic edge-connectivity theorem used here](FRIES.md#why-the-conflict-graph-is-triangle-free). Thus all odd components are singletons and the remainder is bipartite. At most six of the twelve pentagons touch F, since two faces meeting at a vertex in a cubic polyhedron share an edge. This leaves a pentagon in that bipartite graph, a contradiction.

Take c = 1. Since there are N/2 − 10 hexagons, o* ≤ N/2 − 11 and hence D ≥ 2. For N = 20 take the empty selection with a perfect matching, which exists by Petersen’s theorem, and o* = 0.

## 1. Parent labels

Work in the oriented dual triangulation. Each dual vertex represents a face. We call the triangles corresponding to vertices outside the selected hexagons **residual**. Complete the residual matching with alternating triples on every selected hexagon. Mark the dual edges crossing the completed matching. Give vertices binary labels, changing label across every unmarked edge and keeping it across every marked edge. The prescription is consistent around every triangle, hence around every cycle by adding triangle boundaries on the sphere modulo two.

Erase the label at each selected face, writing a dot. Every triangle contains both colors. Indeed at a selected face the marked and unmarked sides alternate, so its neighbors have alternating colors. Conversely, whenever the dual triangulation of a fullerene is labeled with two colors and dots and every triangle contains both colors, dots give a Clar cover. No two dots are adjacent, their links alternate so each has degree six, and in the remaining triangles the equal-color edges match the triangles in pairs. This is the [two-cover argument](FACE_COVERS.md).

In cyclic order, rotate a residual triangle so the old labels at A,B,C are M,M,L with M ≠ L. In a triangle containing a dot rotate to order ·,M,L. M and L refer to the two colors **within that triangle**. There are N−6c residual triangles and 6c dotted triangles.

## 2. Pairing some residual triangles

In each residual triangle distinguish C, its minority corner. Join two residual triangles across a shared side if their distinguished corners are the same old vertex. The directed edge goes from the triangle using its CA side to the one using its BC side. This is well defined because the cyclic orders reverse along the side. Each triangle has at most one outgoing and one incoming edge.

At an unselected face F, the marks of the statement are pairwise nonconsecutive on its boundary. Indeed, two incident edges cannot belong to the matching, matched endpoints lie outside every selected face, and two selected faces cannot share a vertex. At a boundary vertex of F the corresponding old triangle is residual with C at F exactly when neither incident boundary edge is marked. If the vertex belongs to a selected face, that face shares one of the two boundary edges by cubicity. Otherwise the condition says its matching edge is off F. In the dual the monochromatic side in that triangle is then opposite F.

Thus at F, remove from the boundary the two endpoints of every mark. Consecutive remaining vertices are exactly the adjacent residual triangles distinguished at F. They form runs of paths or a single cycle when there are no marks. Every odd run costs one vertex when we pair consecutively. A pentagon has one odd run, with 5, 3 or 1 vertices. A hexagon with 0, 1, 2 nonopposite or 3 marks leaves respectively 6, 4, 2 or 0 vertices in even runs. Two opposite marks leave two isolated vertices. The twelve pentagons cannot be selected. The total number of odd runs is therefore 12 + 2o*, giving a matching of size D on the N−6c residual triangles. Choose any such maximum matching and flag its CA endpoints.

## 3. Six-point arrays and the seam check

For the (3,1) construction put A = (0,0), B = (3,1), C = (−1,4) in triangular lattice coordinates with unit axes at 60 degrees. Each old triangle contains six interior sites

    a = (0,1), b = (2,1), c' = (0,3),
    d = (1,1), e = (1,2), f = (0,2).

The three directed rows are adb, bec', c'fa. The interior triangles are def, adf, bed, c'fe. Along a directed old side list its initial old endpoint, then interleave its row with the neighboring row in reverse order starting with its own first site, then append the final old endpoint. The six consecutive triples are the strip triangles. Across AB the adjacent row in reverse is (1,0),(2,0),(3,0), as seen by a half-turn about the midpoint of AB. Rotation gives the other two cases. This is the [chiral triangulation](CHIRAL.md#the-triangulation-including-the-seam-convention), with 4N + 6·3N/2 = 13N small triangles. Use the following labels, retaining all old vertices including the dots.

| Old ABC | Flag | a | b | c' | d | e | f |
|---|---|---|---|---|---|---|---|
| · M L | none | M | L | · | · | M | L |
| M M L | no | · | L | M | M | M | L |
| M M L | yes | · | L | · | M | M | L |

The three rows give both colors on each interior triangle. For clarity, here is a finite exhaustive test of the strips. Give the rows both possible color orders and take ordered pairs of the resulting six types. Test each choice of directed side from each end.

1. Require the old endpoint labels to agree in reverse order.
2. If a flagged triangle uses CA, require its neighbor to be an unflagged residual triangle using BC. Impose the same rule in reverse. This holds for the matching because every flag refers to its matched edge, and opposite endpoints of matched edges are unflagged.
3. Interleave the rows as above. Each consecutive triple must include both colors.

There are 48 admissible ordered strips. The [explicit checker](scripts/chiral31.py) tests all 288 strip triples and all 24 interior triples. For every strip incident with a dotted triangle the endpoint pair consists of a dot and a color, or two distinct colors. In the first case both triangles are dotted. In the second case they may have different types, and the flag restriction is essential.

The dots therefore form a Clar cover. Their count is c + 2·6c + (N−6c) + D, as claimed. Reversing the surface orientation gives the mirror result as well.

## 4. Independent checks and limitations

From this directory run with Python 3.10 or later and assertions enabled.

```bash
set -euo pipefail
python3 -B scripts/chiral31.py | diff -u results/chiral31.txt -
```

In addition to the exhaustive substitution the program builds children from three [stored parents](results/flip_inputs.json) of orders 20, 60 and 80. It searches parent labels directly, sampling in three deterministic orders and fixing one old color. It finds D by taking leaf edges and then alternating around residual cycles, comparing the answer to the opposite-mark formula. For each side it reconstructs unit triangles by lattice coordinates on both sides and merges duplicates. This graph test bypasses the interleaved strip rule. It checks that every child vertex occurs exactly once in a selected face or a matching edge. The two tests share the labeling table.

The [648 tests](results/chiral31.txt) include both orientations and cover a total of 542,880 child vertices with multiplicities. Parent covers range from 0 to 8 faces. The checks concern explicit lower bounds. They do not optimize the parent or child Clar numbers, settle the unrestricted (3,1) family, establish novelty, or replace external review.
