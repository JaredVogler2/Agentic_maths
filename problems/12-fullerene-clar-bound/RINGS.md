# Frequency two for a family of capped tubes

[Problem](README.md) · [Frequency-two reduction](REFINE_TWO.md) · [Checker](scripts/rings.py) · [Results](results/rings.txt)

**Proof draft · 28 December 2026.** Take a tube of r ten-cycles between two pentagonal ends as defined below. The parent has N = 10r + 10 vertices. In its frequency-two refinement, on v = 4N vertices, we attain the upper bound N/2 − 6 = 5r − 1 on the number of selected midpoint hexagons for every r ≥ 1.

| Rings r | Child order v | Clar number C |
|---|---:|---:|
| 1 | 80 | 4 |
| 2 | 120 | at least 11 |
| ≥ 3 | 40r + 40 | at least 5r − 1 |

For r ≥ 2 these bounds meet the target ⌈(v − 20)/10⌉ = 4r + 2. Only the first row proves an exact Clar number. The construction uses the particular caps and circumference below. Existence of such midpoint selections for arbitrary parents remains open, and priority is unverified.

## The test on the parent

By the [reduction](REFINE_TWO.md), it suffices to assign one distinct vertex to each pentagon and match every other parent vertex by a set R of edges. On a pentagon the edges of R along its boundary must belong to the unique perfect matching after deleting its assigned vertex. On a hexagon they must belong to a single alternating matching. Each edge of R then supplies one midpoint hexagon in the child. Each parent hexagon with no boundary edge in R supplies one more.

## One ring gives the dodecahedron

Use indices modulo ten. The dodecahedron has a ten-cycle on aᵢ and two poles, the pentagons on the even and the odd bᵢ in steps of two. Join aᵢ to bᵢ. The ten other faces are

    Pᵢ = (aᵢ, aᵢ₊₁, aᵢ₊₂, bᵢ₊₂, bᵢ).

Assign one vertex on each pole to that pole and put the two edges matching its remaining path in R. Assign aᵢ to Pᵢ. The matching of Pᵢ after that deletion consists of aᵢ₊₁aᵢ₊₂ and bᵢ₊₂bᵢ, so it contains every edge of R on Pᵢ. This gives four midpoint hexagons. There are no old hexagons, so the upper bound of four on midpoint selections proves C = 4 without a search.

## Two or more rings

Number the rings j = 0,…,r − 1 and their vertices by i modulo ten in the same cyclic order. Between rings j and j + 1 place five connectors at equal indices i ≡ j modulo two. Each strip has five hexagons, one for each pair of consecutive connectors at i and i + 2.

At either end write aᵤ for the vertex on the end ring in local coordinates. Use u = i at ring 0. At ring r − 1 use u = i for even r and u = 9 − i for odd r. Thus connectors meet each end ring at even u. Add a pole of five vertices bᵤ for odd u, in steps of two, and join each to aᵤ. The other faces at that end are Pᵤ as above for odd u. Each pole has its own labels. Drawing the rings in order around a cylinder and closing its ends this way gives a cubic spherical map. The faces are simple cycles and distinct faces meet in at most one edge with no further intersection. Its dual is therefore a simple triangulation, so the parent is a fullerene.

### Choosing R

* Between j and j + 1 take the connector at 0 for even j and at 9 for odd j.
* On each internal ring take the edges from i to i + 1 for i = 1,3,5,7.
* At either end take a₁a₂, a₅a₆, b₁b₃ and b₅b₇. Assign b₉ to the pole and use the following assignments.

| Pentagon | P₁ | P₃ | P₅ | P₇ | P₉ |
|---|---|---|---|---|---|
| Assigned vertex | a₃ | a₄ | a₇ | a₈ | a₉ |

On each internal ring the connectors take vertices 0 and 9. At either end the chosen connector takes a₀. Hence the edges and the twelve assignments partition the vertices, giving |R| = N/2 − 6. The pole passes the test by construction. On P₁ and P₅ the two chosen edges match the four remaining vertices. On P₃, P₇ and P₉ there is no chosen boundary edge.

### Checking the strip hexagons

In global indices every chosen ring edge starts at 1,3,5 or 7 and ends at the next index. Indeed the reversal at the last ring when r is odd sends local starts 1 and 5 to global starts 7 and 3. In particular no ring edge starting at 9 is chosen.

Write a strip hexagon in order as

    (xᵢ, xᵢ₊₁, xᵢ₊₂, yᵢ₊₂, yᵢ₊₁, yᵢ),

where x and y are the two rings. Number its edges 0 through 5 from the first displayed vertex. For even i the only possible chosen ring edges are 1 and 3. For odd i they are 0 and 4. Within either pair the parities agree.

In an even strip j the chosen connector at 0 is edge 5 for i = 0 and edge 2 for i = 8. In the latter hexagon both candidate ring edges start at 9 and are absent. In an odd strip the connector at 9 is edge 2 for i = 7 and edge 5 for i = 9. Again in the latter hexagon both candidate ring edges start at 9. Thus every chosen edge on each hexagon belongs to the same alternating matching.

For r = 2 the hexagons at i = 2 and 6 are untouched, giving 9 + 2 = 11. For r ≥ 3 each strip borders an internal ring, which supplies all four possible starts 1,3,5,7. The remaining hexagon touches the chosen connector. The resulting count 5r − 1 is at least 4r + 2 for r ≥ 3.

## Finite check

The [Python checker](scripts/rings.py) constructs the parent faces, edges of R and assignments for r = 1,…,100. It builds the child edges from center and corner incidences, checks the chosen six-cycles and pairs the remaining corners directly along old face boundaries. It checks every child vertex is used exactly once. This tests the formulas independently of the alternating-edge test, using the same description of the child as the reduction. Run from this problem directory with assertions enabled.

```bash
set -eo pipefail
python3 scripts/rings.py | diff -u results/rings.txt -
```
