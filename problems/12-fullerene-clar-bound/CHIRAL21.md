# Preserving parent Clar hexagons in the (2,1) transformation

[Problem](README.md) · [Earlier matching argument](RUNS.md) · [Strip and graph checks](scripts/chiral21.py) · [Source comparisons](SOURCES.md)

**Proof draft · 28 December 2026 UTC.** Let G be a simple cubic 3-connected plane fullerene on N vertices. Its (2,1) Goldberg–Coxeter transformation H has v = 7N vertices. A Clar cover of size c consists of c vertex-disjoint hexagonal faces and a perfect matching of the vertices left over. Write C for the largest size.

**Claim.** Every Clar cover of G of size c gives a cover of H of size at least

    N/2 + 4c.

In particular C(H) ≥ N/2 + 4C(G). This transforms even a relatively small parent cover into a substantial child cover. It gives **C(H) ≥ ⌈v/10⌉ whenever C(G) ≥ N/20**. The weaker target ⌈(v−20)/10⌉ only requires C(G) ≥ N/20 − 1/2. A second term below improves the bound using the residual matching.

## 1. A coloring and the sevenfold construction

Color the vertices of the spherical dual of G with 0, 1 or a dot, requiring both 0 and 1 on each facial triangle. Dots correspond precisely to a choice of simultaneously resonant hexagons. To see this, each dot has alternating neighbors and hence degree six. Dots are independent and their hexagons are disjoint. In triangles without dots mark the unique edge with equal endpoint colors. Its other incident triangle cannot have a dot, so the marked edges pair the remaining primal vertices.

Conversely complete a Clar cover to a perfect matching by taking alternate edges on each selected hexagon. Give the dual edges crossing the matching equal endpoint colors and all other edges different endpoint colors. These constraints are consistent since there are exactly two changes around each triangle, and every cycle is a sum of facial boundaries modulo two. The neighbors of each selected face alternate, so replacing its color by a dot leaves both colors on every triangle. This is the [two-cover argument](FACE_COVERS.md).

Orient the old dual triangles consistently. For each triangle ABC add an internal triangle with array corners a,b,c corresponding to A,B,C. Replace every side AB by a strip. If the opposite triangle has corresponding array corners a′,b′ at A,B, the four triangles of the strip are the consecutive triples of

    A, a, a′, b, b′, B.

This construction is independent of which of the two sides is read first, since switching reverses the list. For the [lattice convention](CHIRAL.md#the-triangulation-including-the-seam-convention), use unit axes at 60 degrees. Set A=(0,0), B=(2,1), C=(−1,3), a=(0,1), b=(1,1), c=(0,2), a′=(1,0), b′=(2,0). The four strip triangles have unit sides. Rotation gives the other two sides. Each array is disjoint from the others. An old vertex retains its degree, and each array corner has two neighbors in the array, one old neighbor and three neighbors across strips. The construction is simple because two old triangles share at most one side. There are N internal triangles and four for each of the 3N/2 old sides. The dual is H. Reflecting the entire construction gives the mirror statement.

## 2. Lifting the dots

Keep all old colors and dots. Call a triangle incident to an old dot an H triangle. All other triangles are residual. At a residual triangle put the two equal old colors at A,B, in the prescribed cyclic order. Its AB side crosses the corresponding residual matching edge. At an H triangle begin at the dot. Read this table up to simultaneous interchange of 0 and 1, always keeping the cyclic order.

| State | Old ABC | New abc | Use |
|---|---|---|---|
| H | ·01 | 1·0 | Every triangle at a parent dot |
| R | 001 | 100 | Default residual triangle |
| B | 001 | 1·0 | One endpoint per residual matching edge |
| C | 001 | 10· | Optional gain below |

For the first bound use only H, R and B. At each residual matching edge choose either endpoint for B and use R at the other. For the stronger version allow a C state if its BC side meets the CA side of a residual triangle in state R or B. Never apply B at both ends of a residual matching edge.

**Strip verification.** Internal triangles contain both colors in every row. Here is an exhaustive finite proof for strips, including the optional state. Give the two copies of a row, original and color-reversed, all three cyclic starting positions. This gives 24 side records. Each retains its state, its side AB, BC or CA, its ordered pair of old labels and the corresponding ordered pair of new labels. Apply the following tests to all 24² ordered pairs of records.

1. Keep only reversed old label pairs.
2. Exclude pairs with two B states both on side AB.
3. If either record has state C and side BC, require the other record to have side CA and state R or B.
4. For old labels x,y on the first record and array pairs p,q and r,s in their respective orders, check every consecutive triple in x,p,s,q,r,y for both colors.

| H records in the pair | Ordered pairs remaining | Triples missing a color |
|---:|---:|---:|
| 0 | 74 | 0 |
| 1 | 20 | 0 |
| 2 | 6 | 0 |

The [standalone enumeration](scripts/chiral21.py) implements these four steps. For example, across a side from the dot to 0 the two H rows produce ·,1,0,·,1,0. Across a side from 0 to 1 with H rows on both sides they give 0,·,1,0,·,1. Every strip used by the construction passes these tests. A [separate metric check](scripts/chiral21_metric.py) reconstructs all unit triangles by squared distance in the two adjacent charts. Counting the two internal triangles as well as the four strip triangles, it [verified 600 triangles](results/chiral21_metric.txt) on the same 100 pairs. It shares the state restrictions.

Each of the c parent dots stays in place and produces six new dots, one in each incident array. The N−6c residual triangles give (N−6c)/2 B states. This proves the first claim by adding 7c and (N−6c)/2.

## 3. Gain from the residual matching

On each unselected parent face mark every boundary edge in the residual matching and every boundary edge shared with a selected hexagon. These marks form a boundary matching. Indeed a vertex on a selected hexagon shares exactly one incident edge of this face with that hexagon, by cubicity. A residual vertex can have only one matched edge. Let o★ count the unselected hexagons with two opposite marks. Then

    D = (N−6c)/2 − 6 − o★,
    C(H) ≥ N/2 + 4c + ⌈D/2⌉.

Call an unmarked boundary vertex free on this face when neither incident boundary edge has a mark. Each residual vertex is free on exactly one face, its minority corner C. No vertex of a selected hexagon is free. Pair consecutive free vertices within each run, leaving one unpaired in each odd run. Count an entire free ring as one run.

A pentagon contributes exactly one odd run, of length five, three or one. On a hexagon the positive free lengths are six with no marks, four with one, two with two nonopposite marks, and one plus one with two opposite marks. Three marks leave nothing. Hence precisely 12+2o★ vertices stay unpaired and the pairs form a matching L of size D in G. Each pair corresponds to adjacent residual triangles with the same minority corner, one on side BC and the other on side CA.

Propose state C at the BC endpoint of every pair in L. Its required CA neighbor is outside the proposed set because L is a matching. If both endpoints of a residual matching edge are proposed, discard one. This leaves at least ⌈D/2⌉ proposals. Retain these as C states. Every residual matching edge still has an available endpoint for B. Give the remaining residual triangles state R. All the strip requirements hold, proving the stronger claim. The actual gain equals the number of distinct residual matching edges hit by the proposals, which can exceed the rounded half. At c = 0 this recovers the [earlier run bound](RUNS.md).

For a quick sufficient test drop the ceiling on D/2. The resulting lower bound is 3N/4 + 5c/2 − 3 − o★/2. Thus an input cover with o★ ≤ N/10 + 5c − 6 gives the stronger target. The weaker target follows for o★ ≤ N/10 + 5c − 2. A prospective failure must evade these tests as well as the direct parent-size condition.

## 4. Consequences and scope

* Any parent with a matching having at least 2N/15 alternating hexagons meets the N/20 condition by the [independent-set bound](FRIES.md). So does any parent of order ≥ 40 that meets the original (N−20)/10 target.
* If G is itself a [refinement covered by the general theorem](OBLIQUE.md), it has C(G) ≥ N/10. A final (2,1) step gives **C(H)/v ≥ 9/70**. Also, a parent created by an earlier (3,1) step has C(G) ≥ N/13 by [the base arrays](RUNS.md). A parent created by an earlier (2,1) step has C(G) ≥ N/14 by the present claim with c = 0, using Petersen's perfect matching theorem. Both fractions exceed 1/20. The statements work with either orientation at each step.
* More generally, put E(G) = N−6C(G), the smallest number of residual vertices. The first claim gives E(H) ≤ 4E(G). After t successive (2,1) steps the uncovered fraction is at most (4/7)ᵗ times its initial value. Thus the Clar density tends to 1/6. The [general area estimate](OBLIQUE.md#6-a-uniform-asymptotic-consequence) supplies a different rate for large composite areas.
* The [residual count for (3,1)](CHIRAL31.md) is the same D. If G has N > 20, any single hexagon can be used as a parent Clar cover by the [Tutte argument](CHIRAL31.md#the-additive-bound). At c = 1 the number of unselected hexagons is N/2−11, so D ≥ 2 and the present construction gives **C(H) ≥ N/2+5** without any additional hypothesis.

**Descent for the original question.** A least-order *additional* counterexample to the weaker target, outside the [eight recorded exceptions](results/clar_polynomial.txt), cannot be a (2,1) child. At N = 20 take c = 0 and o★ = 0, giving D = 4 and hence at least 12 child hexagons, exactly the target. For 20 < N ≤ 30 use c = 1. For N ≥ 30, failure would force

    C(G) < (N−10)/20 ≤ (N−20)/10.

Each of the eight recorded exceptions has C(G) ≥ (N−10)/20. Therefore G would be a smaller additional counterexample. This descent does not depend on completeness of the large-order census.

These implications leave the general (2,1) problem open. An unresolved counterexample to the stronger child inequality would need a parent with C(G) < N/20 and insufficient gain for every parent cover and residual matching. A weak construction on one input matching gives no upper bound. The unrestricted parent inequality C(G) ≥ N/20 is itself false, for example on the dodecahedron.

## 5. Verification and finite range

For the generated parent records of orders 20 through 130 the strong target **C(H) ≥ ⌈7N/10⌉** follows by combining three checks.

| Parent orders | Records | Evidence |
|---|---:|---|
| 20–44 | 226 | [Direct assembly](results/chiral21_small.txt) of child covers. In 28 cases the first trial missed the target. A second trial using a parent perfect matching, c = 0, succeeded in all 28. |
| 46–80 | 130,973 | [Parent search](results/chiral21_sweep.txt) found and checked a cover with ⌈N/20⌉ parent hexagons for every record, using the earlier exact-cover search with a different target. |
| 82–130 | 23,643,972 | [Earlier parent certificates](WIDE.md) have ≥ ⌈(N−20)/10⌉ ≥ ⌈N/20⌉ hexagons. This row reuses those archived results. |

The total is 23,775,171 parent records, with child orders up to 910. This is an implication for a special family. It does not constitute a census of all children of that order. Coverage depends on the parent generators and the earlier logs, especially the replay caveat for 128 and 130 in the [research log](README.md). The first two rows were run for this proof.

As a separate construction test, the script tries a first Clar cover, then also uses its prefix of half the chosen faces and the empty set, removing duplicate sizes. It restores alternate boundary edges on discarded faces. It constructs the child dual triangles explicitly and pairs equal sides to recover primal adjacency. It checks every chosen six-cycle, disjointness, the residual perfect matching, the number of free pairs and the predicted gain. The [stored maps](results/chiral21.txt) give seven tests. On [1,829 generated maps through order 54](results/chiral21_stream.txt) there were 4,851 trials covering 1,715,154 child vertices with repetitions. All passed the predicted bound, including 3,022 trials combining old dots and a positive residual gain. Only 4,684 trials reached the strong target with those particular inputs. The stream tests share the earlier map reader and face walk. They supplement the local proof and do not settle priority.

### Reproduction

Use Python 3.10 or later with assertions enabled. The first two checks are offline. For the other tests point BUCKY at the buckygen 1.1 sources with the hashes pinned by [the original driver](scripts/clar_sweep.sh). The [parent search driver](scripts/chiral21_sweep.sh) compiles a temporary variant of [the original C++ solver](scripts/clar_sweep.cpp). Use Bash, GCC, G++ with C++17 and unsigned 128-bit integers, GNU coreutils and diff.

```bash
set -euo pipefail
python3 -B scripts/chiral21.py | diff -u results/chiral21.txt -
python3 -B scripts/chiral21_metric.py | diff -u results/chiral21_metric.txt -
d=$(mktemp -d)
gcc -O3 "$BUCKY/buckygen.c" -o "$d/gen"
"$d/gen" -d -S12 44d | python3 -B scripts/chiral21.py --small | diff -u results/chiral21_small.txt -
"$d/gen" -d -S12 54d | python3 -B scripts/chiral21.py --stream | diff -u results/chiral21_stream.txt -
bash scripts/chiral21_sweep.sh "$BUCKY" | diff -u results/chiral21_sweep.txt -
```
