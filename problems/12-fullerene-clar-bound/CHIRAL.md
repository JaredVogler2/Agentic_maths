# Two covers for chiral triangular grids

[Problem](README.md) · [Face covers](FACE_COVERS.md) · [Local checker](scripts/chiral.py) · [Results](results/chiral.txt)

**Proof draft · 28 December 2026.** Take any parent fullerene G on N vertices. For the (k,1) Goldberg–Coxeter construction below with k ≥ 2 the child has v = (k²+k+1)N vertices. **For every k ≥ 4 it satisfies C ≥ v/10.** The two small parameters k = 2,3 meet the rounded target ⌈(v−20)/10⌉ under a common sufficient condition on one parent matching, given below. One generated 28-vertex parent misses the sufficient condition for every matching. Both of its children still meet the target. The bounds and their priority await review.

This differs from the [straight grids](REFINEMENTS.md) with v = k²N. For instance k = 5 gives at least 4N disjoint resonant hexagons at order 31N, and k = 6 gives at least 5N at order 43N. For a dodecahedral parent those orders are 620 and 860, neither a multiple of six nor divisible by a square k² with k ≥ 3.

## The triangulation, including the seam convention

Work on the oriented spherical dual of G. Each old triangle gets its own triangular array of new points

    (x,y,z) ≥ 0 integral,   x+y+z = K = k−1.

Join nearest neighbors by transferring one unit between coordinates. The corners (0,0,K), (K,0,0), (0,K,0) correspond respectively to old vertices A,B,C in positive cyclic order. They are distinct from the old vertices. The side rows in positive order for 0 ≤ i ≤ K are

    AB   (i,0,K−i)       BC   (K−i,i,0)       CA   (0,K−i,i).

For a shared side AB call its row P and the opposite row Q in its own order from B to A. Fill the strip by the following triangles, deleting the old edge AB.

    (A,P₀,Q_K),   (B,P_K,Q₀),
    (Pᵢ,Pᵢ₊₁,Q_{K−i}),   (Qᵢ,Qᵢ₊₁,P_{K−i})   for 0 ≤ i < K.

At each old vertex identify the spoke to the corresponding array corner from the two incident strips in that sector. The arrays with these strips triangulate the sphere. Equivalently, in triangular lattice coordinates with unit axes at 60 degrees put A = (0,0), B = (k,1), C = (−1,k+1). The array points are (x,y+1). Across AB the neighboring row in reverse order is (i+1,0), giving exactly these strip triangles. Rotation by 120 degrees gives the other sides. Reversing the orientation of the whole construction gives the mirror version.

The triangulation is simple since different arrays are disjoint, two old triangles share at most one side and the strips introduce distinct inter-array edges. The old degrees are unchanged. An array corner has two array neighbors, a spoke and three neighbors across the two strips, one on its outgoing side and two on its incoming side. Each other boundary point has four array neighbors and two across a strip. Interior degrees are six. The dual is therefore a fullerene. Each old triangle contributes K² array triangles plus half of each of three strips with 2k triangles, giving the order claimed.

## When k ≡ 1 modulo three

Take X to consist of the old vertices and array points with x−z ≡ −1 modulo three. The latter test is invariant under cyclic shifts of coordinates because 3 divides K. Each array triangle has three consecutive differences x−z. Each strip endpoint triangle meets X just at the old vertex. On the first type of remaining strip triangle the residues are −i, −i−1, i, with exactly one equal to −1 for any i. Swapping the two rows proves the other type.

Thus each triangle meets X exactly once. As in the [multiples-of-three argument](REFINEMENTS.md#multiples-of-three), the edges avoiding X give the matching. The complementary vertices are v/3 alternating hexagons with connected cubic conflict graph. Connectivity follows by detouring around any vertex of X along its neighbors. Deleting one arbitrary vertex makes the graph three-colorable by repeatedly removing a vertex of degree at most two and coloring in reverse order. This gives at least ⌈(v/3−1)/3⌉ ≥ v/10 for v ≥ 30.

## The other two residues

Choose any perfect matching of G. Color the old vertices so each old triangle has both colors and only the edge crossing its matching edge is monochromatic, as in the [two-cover proof](FACE_COVERS.md). In each old triangle start the cyclic labeling so A and B have the majority color M and C the other color D. These names are **local** to a triangle. Use a dot for an uncolored point.

Set t = x−z. At t = 0 always use M. For each sign read the following entries by the residue of |t| modulo three, in order 0,1,2.

| k | t < 0 | t > 0 | Correction |
|---|---|---|---|
| 3m | M D · | · M D | none |
| 3m+2 | · D M | M · D | at y = 0 and t = 1 use M |

Every new triangle contains both colors, as checked below. Thus by the two-cover identity **all dots simultaneously give a Clar cover**. All selected faces correspond to array points.

### Local proof with bounded cases

Within an array the t values of each triangle are consecutive. Each three consecutive labels in the rule contain both M and D, by the two periods and the triples passing through zero. The correction only fills a dot.

For strips the following finite test suffices. For a row S let R(S,i) be the label at its point i, using the rule above. Its t value is 2i−K, K−i or −i for AB, BC or CA respectively. Check the five ordered row pairs below. A bar means interchange M,D in the second row, leaving dots unchanged.

    AB/AB,   BC/CA,   CA/BC,   BC/bar(BC),   CA/bar(CA).

Indeed the two old endpoint labels must be reversed on the opposite row. These are all possibilities up to reversing the names of the two colors globally. For each pair P,Q check the two endpoint triangles and the following triple for each i. Swapping rows and renaming the colors if necessary is already included.

    R(P,i), R(P,i+1), R(Q,K−i)     (0 ≤ i < K).

It suffices to use 2 ≤ k ≤ 19 with k ≢ 1 modulo three. Here is the reduction for k ≥ 20. Reduce k by six. At strip endpoints the t values used are 0 or ±K, so the labels stay the same. For other triples put j = K−i.

* If i ≥ 4 and j ≥ 5, decrease both i and j by three. The AB differences are unchanged. Every nonzero difference on the other rows keeps its sign and residue, since i,i+1,j,j−1 all exceed three.
* If i ≤ 3, keep i and decrease j by six. The AB differences 2i−K, 2i+2−K and K−2i stay away from 0 and 1 and retain their signs and residues. The other differences are unchanged or have magnitude reduced by six without reaching zero.
* If j ≤ 4, keep j and decrease i by six. The same assertions follow from K ≥ 19 and 2i−K = K−2j ≥ 11.

Only AB can use the correction since t = 1 with y = 0 cannot occur at a row endpoint for these large k. Thus the finite check is exhaustive. The [checker](scripts/chiral.py) implements the five pairs using the coordinates, checks **both** orders of strip triangles directly, and reports zero violations through k = 64. Only the indicated base range is needed for this proof.

### Count

For either sign of a nonzero t of magnitude d ≤ K, there are

    W(d) = ⌊(K−d)/2⌋ + 1

points with that difference. Set W(k) = 0, so W(d)+W(d+1) = k−d for 1 ≤ d ≤ K.

* For k = 3m the dots have t = −(3j+2), 3j+3 for j = 0,…,m−1, allowing the empty last line. They contribute m(3m−1)/2 per array.
* For k = 3m+2 take t = −3j, 3j+1 for j = 1,…,m plus t = 1. Their contribution after the correction is m(3m+1)/2 + ⌊k/2⌋ − [k even], at least m(3m+4)/2.

Comparing ten times these counts with k²+k+1 gives the required inequality for m ≥ 2 in the first case and m ≥ 1 in the second. This finishes k ≥ 4.

## A common parent test for k = 2 and 3

In G fix a perfect matching. Let r count unmatched edges whose two adjoining matching edges lie on the **same** incident face. Let u count pentagons with no matching edge on their boundary. Then the constructions give

    k = 2     C ≥ N/2 + ⌈(r−1)/3⌉,
    k = 3     C ≥ N + ⌈(r−u)/2⌉.

Thus **r−u ≥ 3N/5−4** suffices for both rounded targets. For an equivalent test let h count alternating hexagons, b count hexagons with no matching edge, and o count hexagons with two opposite matching edges. Then

    r−u = N/2 − 2 + h + b − o.

Indeed a face with d matching edges contributes d−1 to r with three adjustments. Add one for d = 0 or d = 3, and subtract one for the opposite pair. This counts exactly the single-edge gaps between matching edges. Sum over the N/2+2 faces, using ∑d = N. In particular h+b−o ≥ N/10−2 suffices. A poor choice of perfect matching is inconclusive.

### Local changes

In the old triangulation, a mixed edge joins sides BC and CA when the two triangles have the same majority color. Otherwise it joins two BC sides or two CA sides with opposite majority colors. The first kind counts exactly r. Indeed the two matching edges in the parent both touch the face of the common majority endpoint precisely in that case.

For k = 2 the three array corners at A,B,C initially read D M M. Allow a change of B to a dot, or a change of C to a dot, at most one per triangle. For k = 3 the six entries in row order, starting at AB and reading in increasing x at each y, are

    · M D     D M     M.

Allow the last M (corner C) to become a dot. The following restrictions suffice for both constructions.

| k | Which triangles can change C | Other restrictions |
|---|---|---|
| 2 | BC meets CA | No adjacent C changes. No B changes on both sides of AB. |
| 3 | CA meets BC | No C changes on both sides of a BC/CA strip. |

These local rules follow by substitution in the array and strip triangles above. For reproducibility the [checker](scripts/chiral.py) enumerates the allowed states at each ordered row pair, including the unchanged state. In checking a row other than the one deciding eligibility, it permits a C change regardless of what happens on the deciding row. This only enlarges the set tested.

For k = 2 there are r eligible vertices of G. Choose an independent subset of size at least ⌈(r−1)/3⌉. Indeed delete one arbitrary vertex from connected cubic G and three-color as before, restricting to the remaining eligible vertices. Change C on the chosen subset. For each matching edge choose one of its two endpoints outside this subset and change B there. These N/2 extra changes obey the restrictions.

For k = 3 again there are r eligible vertices. Join eligible vertices only across BC/CA strips. This graph has degree at most two, since these edges avoid the matching. Every cycle follows a whole component of the complementary 2-factor. Around such a cycle the minority old vertex is constant, as both triangles at each step share it. Consequently the cycle goes around that old vertex and is the boundary of a single parent face with no matching edge. Thus there are at most u odd cycles. Remove one vertex from each odd cycle and select a larger bipartition class of the remainder. Changing C there gives the claimed gain on top of one dot per array.

For example, for the parent leapfrog of any fullerene the usual matching gives h = N/3 and o = 0, so the condition holds. The local criterion also applies without a construction hypothesis.

### Keeping the path lengths

The graph on eligible vertices for k = 3 consists of paths and cycles. If p counts paths of odd **order**, including isolated vertices, and c counts odd cycles, its independence number is exactly (r+p−c)/2 by alternating along each component. Thus in the common test one can instead check both

    N/2 + ⌈(r−1)/3⌉ ≥ ⌈(7N−20)/10⌉,
    N + (r+p−c)/2 ≥ ⌈(13N−20)/10⌉.

The actual construction can improve even these counts if it finds a larger independent set for k = 2. It is open here whether the local changes always suffice.

## Checks on full child graphs

A [second program](scripts/chiral_graphs.py) tested 1,829 parent records of orders 20 through 54 generated by buckygen 1.1. It found an explicit cover meeting the rounded target for **each** of the 3,658 children at k = 2,3. This is a family check, with child orders up to 702. It does not extend the general census. For the first parent of each order the program also verified the k = 5,6,8,9 covers.

The search tries perfect matchings of the parent until it finds h+b−o ≥ N/10−2. It branches on an unmatched vertex and tries all currently available partners, so if no witness appears it exhausts the matchings. It then uses a matching with largest h+b−o. In [the results](results/chiral_graphs.txt) exactly one parent misses this test. For one 28-vertex record all 75 perfect matchings gave h+b−o ≤ 0, with 3 at −4, 12 at −2 and 60 at 0. The sufficient threshold there is 0.8. Thus even optimizing this particular aggregate cannot certify every parent. The construction still passes on that map when using the actual independent sets.

The program reads the cyclic lists, walks the faces and builds each strip and array. It uses the local checker's array, row and label routines. A separate verification step recovers the child edges by pairing equal sides of triangles, checks each selected face forms a six-cycle, verifies disjointness, and tests that the equal-color edges pair every other vertex exactly once. The results give the number of parent records, maximum number of matchings tried, smallest constructed cover at each parameter and number meeting the aggregate condition. These do not assert optimality or distinctness of children.

## Replay

From this directory, using Python 3 with assertions enabled, run

```bash
set -eo pipefail
python3 scripts/chiral.py | diff -u results/chiral.txt -
```

A separate internal audit constructed array and seam triangles by pairwise unit distances in the lattice through k = 64. It also enumerated the matchings on each 28-vertex parent from the graph records using six-cycles for hexagons, recovering the histogram above. The finite substitution is part of this proof draft. The tests beyond the base range are regression checks. They do not establish an unrestricted lower bound or verify the identification of these constructions in the literature.

For the graph checks use the same buckygen 1.1 source directory and pinned hashes as [the earlier driver](scripts/clar_sweep.sh). From this folder with BUCKY set to that directory, run

```bash
set -eo pipefail
work=$(mktemp -d)
gcc -O3 "$BUCKY/buckygen.c" -o "$work/generate"
"$work/generate" -d -S12 54d | python3 -B scripts/chiral_graphs.py | diff -u results/chiral_graphs.txt -
```
