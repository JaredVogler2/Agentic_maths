# An exact midpoint formula and extensions with arbitrary caps

[Problem](README.md) · [Earlier reduction](REFINE_TWO.md) · [Three bounds](RUNS.md) · [Checker](scripts/frequency2.py) · [Results](results/frequency2.txt)

**Proof draft · 28 December 2026 UTC.** Let G be a simple cubic 3-connected plane fullerene on N vertices, with faces of sizes five and six. In a Clar cover, disjoint hexagons and edges partition the vertices. Write G₂ for the (2,0) Goldberg–Coxeter transformation, with 4N vertices. We give an exact formula for the largest number of **midpoint hexagons** in a cover. There can also be old hexagons. A second result exceeds the target ⌈(v−20)/10⌉ by at least two for the children of every sufficiently long tube constructed below, allowing any two caps belonging to a valid seed. Neither statement settles the bound on all G₂.

## 1. A minimization over spanning subgraphs

Consider any spanning subgraph J of G whose components are simple cycles or isolated edges. At each face x, retain all its boundary vertices and only its boundary edges in J. Let qₓ count the connected components of **odd vertex count** on that boundary, including singletons. Put q(J) = ∑ qₓ. Such J exist by taking complements of perfect matchings in the bridgeless cubic graph.

**Theorem.** The largest possible number of midpoint hexagons in one Clar cover is

    B(G) = (N − min_J q(J))/2.

In particular B(G) ≤ N/2−6 since each of the twelve pentagons contributes at least one. The following consequences sharpen the sufficient matching test.

* Equality holds exactly when some J has one odd component on every pentagon and none on any hexagon. Every isolated edge of such a J joins two vertices whose faces opposite the edge are pentagons. No pentagon can occur twice here, so at most six isolated edges are possible.
* **If the twelve pentagons have pairwise dual distances at least three**, equality is equivalent to the existence of a perfect matching of G containing no pair of opposite edges on any hexagon.
* The numerical target for G₂ follows from any q(J) ≤ N/5+4. At order N ≥ 40 this includes the equality case. A failed test need not disprove the target since the formula optimizes just one kind of hexagon.

### Necessity

Over each parent vertex a the child has a center adjacent to three corners (a,x), one per incident face. The corners for x form a cycle in boundary order. This is the subdivision of one dual triangle into four, with the three outer little triangles corresponding to its corners. Each parent edge ab between faces x,y gives a midpoint hexagon consisting of the two centers and their four corners on x,y. The other hexagons are the six-corner cycles of old hexagons.

Given a cover, let R be the matching of parent edges whose midpoint hexagons were chosen. Every other center is paired with a corner, assigning that parent vertex to the indicated face. On each face complete a boundary matching by using its remaining corner pairs, three alternate edges for any selected old hexagon, and all edges of R on its boundary. The only vertices missing from the boundary matching are the assignments to that face.

Let J be the union of these boundary matchings. At a vertex incident to R the R edge is used by two faces, and the third face chooses exactly one of the other two edges. An assigned vertex has just two choosing faces. They may choose distinct edges or both choose their common edge. In the latter case the other endpoint of that shared edge is also assigned, since an edge chosen twice cannot meet a different R edge. Both endpoints then have degree one in J. Thus every component is a cycle or an isolated edge. On each odd component of the restricted boundary there must be at least one assignment to that face. Consequently N−2|R| ≥ q(J).

### Sufficiency

Fix J. At each endpoint of an isolated edge assign the vertex to its face opposite that edge. This accounts for every singleton component of the restricted boundaries. Each isolated edge itself forms a two-vertex boundary path on both incident faces.

Orient each cycle of J. At a cycle vertex the two cycle edges determine one common face, called its free face. Split the oriented cycle into maximal runs with constant free face. For a cycle with a single free face throughout, pair successive vertices for R and assign the leftover vertex, if any, to that face.

Otherwise number the vertices in each run 1 through s, independently of the next run.

* At even positions take the outgoing edge for R, including the edge into the next run when s is even.
* For odd s assign the first vertex of the next run to the free face of the ending run.

An assignment is incident to the stated face since the last outgoing edge lies on it. Each first position is covered by a preceding pair or assignment. Every other position is the start or end of exactly one pair.

On each face, besides singletons, isolated edges and full cycles, the boundary pieces are paths in oriented cycles of J. A path has vertices u, v₁, …, vₛ, w, where the interior vertices form a free run on that face, possibly empty. Pair successive vertices along the path starting at u. These pairs include all R edges on that path since their starts can occur only at u or an even vᵢ. Precisely when s is odd, w remains and is the one vertex assigned to that face in this path. The isolated edges pair their two vertices on each side, and a whole cycle uses the pairs already prescribed. Hence exactly q(J) assignments occur. Selecting the midpoint hexagons, using the assigned center edges and retaining all boundary pairs outside R completes a cover. This proves the formula.

### The role of isolated edges

At an isolated edge both endpoints give singleton boundary components on their respective opposite faces. These faces have a common neighbor, either face along the isolated edge. In the equality case both must be pentagons, necessarily distinct as each receives just one assignment. They are at dual distance at most two. Thus separation by at least three rules out every isolated edge.

With no isolated edges, G−J is a perfect matching M. Deleting the M edges from a pentagon always leaves exactly one odd component since there are at most two deletions and they are nonadjacent. On a hexagon, zero, one or three deletions give only even components. Two deletions give paths of orders two and four unless opposite, in which case both paths have order three. Hence q(J) = 12+2o, where o counts the hexagons having opposite matching edges. This proves the asserted equivalence, including the converse by taking J = G−M. For comparison the [earlier construction](RUNS.md) only needed the direction from a matching to a cover.

## 2. Lengthening a tube without assumptions on the caps

Take any seed fullerene on N₀ vertices having a simple cycle of length 2k, k ≥ 3, whose third edges go strictly to alternate sides of the cycle. We require the two sides to form caps, with every third edge going to a vertex off the cycle. Cut along the cycle. Keep the two caps, using the original labels 0,…,2k−1 on each boundary in a common order. The first cap uses the odd positions and the other uses the even positions. For t ≥ 1 use rings 0,…,2t including both cap boundaries. Connect ring j to j+1 at the k positions of parity j, joining equal labels. Write G(t) for this parent of order N = N₀+4kt. At t = 0 use the seed itself.

The resulting map is cubic on the sphere. All cap faces keep their boundary cycles. Each strip has k hexagons, each made of two consecutive connectors and two edges along each ring. Distinct cap faces on one side share at most an edge. The two ring edges of a strip face meeting a cap lie on distinct cap faces. At the middle vertex of that two-edge arc the third edge goes into the cap. The two cap faces lie on opposite sides of that edge and must be distinct since the edge is not a bridge in the seed. The same shifted-arc description works for consecutive strips. Within a strip, distinct faces share at most one connector since k ≥ 3. These intersections and the simple boundary cycles give a simple dual triangulation. Thus G(t) is again a fullerene.

**Tube theorem.** Fix any perfect matching of the seed with o₀ opposite pairs. Let p be its number of selected third edges at even positions. The number at odd positions is the same since every matched cycle edge covers one of each. When p ≤ k/2 and t ≥ 2p+1 the parent G(t) admits a matching with

    o ≤ o₀ + (4p+3)k.

In particular **every such seed**, regardless of its own Clar number, gives **C ≥ ⌈v/10⌉** on the (2,0), (2,1) and (3,1) children of order v whenever

    t ≥ ⌈N₀/k⌉ + 10⌊k/3⌋ + 8.

This is a conservative sufficient length. By the four-color theorem the seed has a proper three-edge coloring. Indeed label the dual vertices with the four elements of the two-dimensional binary vector space and take endpoint sums on dual edges. The three nonzero sums occur once each on every triangle. One color class therefore has p ≤ ⌊k/3⌋. Also o₀ ≤ N₀/2−10, the number of seed hexagons. At the displayed length,

    N/10 − 6 − o ≥ 2kt/5 − 2N₀/5 + 4 − (4p+3)k ≥ 4+k/5.

Put D = N/2−6−o ≥ 2N/5. Section 1 gives D midpoint hexagons at v = 4N. The [two chiral bounds](RUNS.md#3-the-chiral-children) give N/2+⌈D/2⌉ ≥ 7N/10 at v = 7N and N+D ≥ 14N/10 at v = 13N. The latter actually exceeds v/10 by at least N/10.

For fixed caps and width, the loss from the maximum possible midpoint count is bounded independently of length. Explicitly,

    N/2−6−o₀−(4p+3)k ≤ B(G(t)) ≤ N/2−6.

Consequently B(G(t))/(4N) tends to **1/8** as t grows. This limit counts midpoint hexagons only. Additional old hexagons can contribute to the full Clar number. The same matching gives lower limits at least 3/28 and 3/26 for the respective Clar densities of the (2,1) and (3,1) children.

### Moving the occupied positions

Number even slots by i at position 2i and odd slots by i at 2i+1, modulo k. A ring with selected connectors at even subset X and odd subset Z can be matched internally on the remaining vertices whenever the occupied positions alternate in parity around the ring. Indeed all intervening gaps then have even length. With no occupied position use any alternating matching. In particular, X = Z always works.

Two successive rings with even incoming and even outgoing connectors can change one even slot from i to any unoccupied j without passing an occupied slot in the linear order. Write Y for the resulting subset. Use (X,Z) then (Y,Z), with Z = Y for a move to the right and Z = X for a move to the left. The two rings agree at the intervening odd interface. The only ring requiring a check has its even slot at the smaller index and its odd slot at the larger index. The intervening indices have no occupied positions, so parity alternates as required.

Let I be the occupied even subset of the original cycle. Move its sorted entries to 0,2,…,2p−2 in at most p moves. First process the leftward moves from smallest index upward, then the rightward moves from largest downward. The target indices increase strictly, so no already moved or unmoved entry blocks the required interval. Write U for the final subset. No two members of U are cyclically consecutive since 2p ≤ k.

### Repeating the separated pattern

Keep the original matching outside the cut and duplicate its cycle-edge pattern at rings 0 and 2t. Insert the two-ring moves beginning at ring 1 with even input I. After h ≤ p moves, repeat the identical pattern (U,U) for 2t−2−4h rings. Use the edges joining 2i to 2i+1 at i outside U. Reverse the sequence of transition rings, returning to even subset I. The remaining ring 2t−1 duplicates the original matched cycle so that its even subset I and original odd subset agree with the two neighboring rings. This accounts for all connectors and vertices.

In a strip between identical consecutive repeated rings, the same matched ring edge on both levels occupies nonopposite positions of the hexagon. A matched ring edge opposite a different matched ring edge would require both edges of the two-edge arc in the common pattern, impossible for a matching. The only possible opposite pair consists of the two connectors, excluded by the separation of U. Of the 2t strips, at most 4h+3 are outside these internal repeated strips, even if the repeated block is empty. Each costs at most k opposite pairs, and cap faces have unchanged matching status. This proves the estimate.

A shorter test sometimes applies. If the seed matching uses no three consecutive third edges, simply copy the original cycle pattern on **every** ring. Two selected connectors in a strip hexagon would force the position between them to use a third edge as well, so no new opposite pair occurs. In particular every no-opposite seed with this property preserves the optimal midpoint count N/2−6 for all extensions.

## 3. Independent checks

[The Python checker](scripts/frequency2.py) enumerates all 579 spanning partitions of the dodecahedron into cycles and isolated edges. It counts components on the facial boundaries, constructs the midpoint edges and assignments and checks all 80 child vertices directly. It also reconstructs a valid partition from the completed boundary pairs, which can differ from the starting partition. Exactly 303 partitions attain q = 12. This is consistent with B = 4 and the known exception, which has no old hexagons.

The same script tests all 8,943 incoming subsets for 3 ≤ k ≤ 15 with p ≤ ⌊k/3⌋. It builds the connecting ring matchings and checks 2,146,390 strip hexagons, including zero opposites between the four repeated rings in every test. For a separate test of the whole construction take a cycle of length 2k, with a k-gon on either side. Connect the k-gons to alternate positions in cyclic order, one to even slots and one to odd slots. The seeds at k = 5 and 6 have 20 and 24 vertices. Over all 66 seed matchings with p ≤ k/2 the checker constructs extensions with four repeated rings, checks the resulting perfect matchings and applies the midpoint construction to 36,928 child vertices in total. Tested lengths can be below the threshold. These finite checks do not establish the assertion for arbitrary caps or imply that the sufficient length is sharp.

From this directory, with Python 3.10 or later and assertions enabled, run

```bash
set -eo pipefail
python3 -B scripts/frequency2.py | diff -u results/frequency2.txt -
```

The minimization remains open on arbitrary parents. In particular the theorem does not show that a no-opposite matching always exists when the pentagons are well separated. Full-text comparison with earlier work on cycle covers, Clar numbers and capped tubes is pending.

## 4. A larger finite search for the matching condition

The existing [matching solver](scripts/no_opposites.cpp) found and checked a perfect matching with zero opposite pairs for **5,900,939 parent records through N = 114**, including 4,444,341 new records at orders 102 through 114. The [counts](results/frequency2_parents.txt) agree with the buckygen guide. The solver verifies the partner map by a second traversal with reversed face orientation, checking the odd components via free runs. The computations share a reader and search executable. The seven new rows extend the [earlier check](RUNS.md#6-checks-and-limitations), whose rows through 100 were reproduced exactly.

Thus all these parents admit B(G) = N/2−6. The 5,900,887 records at N ≥ 40 reach the original (2,0) target directly. For smaller parents, [the separate calculation](REFINE_TWO.md#finite-evidence) includes the extra old hexagons and the dodecahedral exception. The same matching condition gives the original (2,1) and (3,1) targets on all 5,900,939 records. At the largest order the children have 456, 798 and 1,482 vertices. This is verification on the generated parents. Distinctness and coverage rest on the generator, and the child orders do not represent a census of all fullerenes of those sizes.

Set BUCKY to the buckygen 1.1 directory with the three hashes in [the verification driver](scripts/verify_census.sh). Use Bash, GCC and G++ with C++17 and assertions enabled. The first run includes all orders through 102. Each later run uses just one order. The log stores the record count, maximum recursive calls for one record and the achieved midpoint count.

```bash
set -euo pipefail
d=$(mktemp -d)
gcc -O3 "$BUCKY/buckygen.c" -o "$d/generate"
g++ -O3 -std=c++17 scripts/no_opposites.cpp -o "$d/check"
"$d/generate" -d -S12 102d | "$d/check" > "$d/parents.txt"
for n in 104 106 108 110 112 114; do
  "$d/generate" -d "${n}d" | "$d/check" | tail -n +2 >> "$d/parents.txt"
done
diff -u results/frequency2_parents.txt "$d/parents.txt"
```
