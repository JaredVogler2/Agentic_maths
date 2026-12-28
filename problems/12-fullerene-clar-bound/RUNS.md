# A common matching count for three small triangular grids

[Problem](README.md) · [Straight frequency two](REFINE_TWO.md) · [Chiral grids](CHIRAL.md) · [Parent test](scripts/no_opposites.cpp) · [Child checks](scripts/check_runs.py)

**Proof draft · 28 December 2026 UTC.** Let G be any parent fullerene with N vertices. Fix **any** perfect matching M of G. Let o count the hexagons with two opposite boundary edges in M and set

    D = N/2 − 6 − o.

The following Clar covers can all be constructed from this single matching. The sufficient conditions in the last column give the rounded target ⌈(v−20)/10⌉ on the child of order v.

| Child parameters | v | Guaranteed cover size | Sufficient condition |
|---|---:|---:|---|
| (2,0) | 4N | D midpoint hexagons, plus any untouched old hexagons | o ≤ N/10 − 4 |
| (2,1) | 7N | N/2 + ⌈D/2⌉ | o ≤ N/10 − 2 |
| (3,1) | 13N | N + D | o ≤ N/5 − 4 |

The conditions follow by direct comparison before rounding. In particular, **a matching with no opposite pair suffices for both chiral children at every parent order**, and for the straight child from N = 40 onward. It attains the [upper bound](REFINE_TWO.md) on the number of midpoint hexagons even for smaller parents. The number of additional old hexagons can depend on the choices in the construction.

The proof also evaluates the path count in the [earlier chiral test](CHIRAL.md#keeping-the-path-lengths) exactly in terms of o. This removes the need for a path search at (3,1). One 28-vertex parent where the earlier aggregate condition fails for every matching passes the new test. Existence of a matching with no opposite pair on an arbitrary fullerene remains open here, as does priority.

## 1. Counting pairs of free vertices

At a vertex a call the face between its two nonmatching edges its **free face** F(a). This is the unique incident face whose boundary avoids the matching edge at a. Keep just those edges ab outside M with F(a) = F(b), obtaining a spanning graph J. Equivalently, the matched edges at a and b lie on the same face incident to ab. Thus the earlier parameter r counts the edges of J.

The cycles of G−M visit every vertex. Along each cycle the components of J are the runs of constant free face, including single vertices. If a whole cycle has one free face it is the boundary of that face. A run of length s, counted in vertices, contributes ⌊s/2⌋ to the matching number of J, whether it is a path or a cycle.

To count the odd runs, look at the boundary of a face. If it has no matched edge its entire boundary is a run. Otherwise, between successive matched edges a gap with g nonmatching edges has exactly g−1 free vertices in order, a run if g ≥ 2. This also holds when there is just one matched edge, using the gap back to itself.

* On a pentagon there is one odd run. With zero, one or two matched edges the positive lengths are respectively 5, 3 or 1.
* On a hexagon the positive lengths are 6 with zero matched edges, 4 with one, and none with three. With two nonopposite matched edges there is one run of length 2. With two opposite matched edges there are two runs of length 1.

Thus J has exactly 12+2o odd components. Its matching number is **D**, by summing the rounded halves over all components. Denote a matching of J of this size by L. It can be found by pairing consecutive vertices on each component in linear time. The orientation used to enumerate runs below may vary between constructions.

## 2. Straight frequency two

Use the [parent reduction](REFINE_TWO.md). We need a partial matching R on G and an assignment of every remaining vertex to an incident face. On each face we must exhibit a boundary matching covering every vertex except those assigned to that face, and containing every edge of R on its boundary. Removing the R edges from these boundary matchings then pairs exactly the unmarked corners required in the child.

Orient each cycle of G−M independently. On a cycle consisting of only one run take alternating edges for R, assigning the one leftover vertex on an odd cycle to its free face. Otherwise number each run 1,…,s following the cycle, restarting at each change of free face.

* At each **even** position include the outgoing edge in R, even when it leaves the run.
* At the end of each **odd** run assign the next vertex on the cycle to the free face of the ending run.

This partitions all vertices into the edges and assignments. Indeed the first vertex of each run is either covered by an incoming edge from an even run or receives an assignment from an odd run. Later even positions use their outgoing edges, and later odd positions are reached from the preceding even positions. Each assignment is incident to the named face since the outgoing edge at the last free vertex is on that face. There are exactly D edges in R.

To check the boundary condition, a face with no matched edge was handled as a whole cycle. On every other face, split the vertices into disjoint paths by deleting its M edges. Such a path follows the orientation of its G−M cycle, and is of the form

    u, v₁, …, vₛ, w

where u and w have matching edges on the face and the v's are free there. The value s = 0 is allowed. Along this path take edges starting at positions 0,2,4,… that have a successor, numbering u as 0. This covers the entire path when s is even. When s is odd it omits exactly w, which is the vertex assigned to this face. It includes every possible R edge along the path, since such an edge must start at u or at some even vᵢ. These paths account for every assignment to the face and every R edge there. This proves admissibility and the first row.

The matching R is generally different from L. Pairing consecutive free vertices and taking those pairs directly for midpoint hexagons would require a separate compatibility check.

## 3. The chiral children

Use the [two-color arrays](CHIRAL.md#local-changes) for the same M. Recall that each oriented old dual triangle has old colors M₀,M₀,D₀ at A,B,C respectively, with AB crossing its matching edge. Here M₀ denotes the local majority color, D₀ its opposite. The free face of the corresponding parent vertex is C. Consequently J consists of exactly the edges crossing a BC/CA strip, with one endpoint on the BC side and the other on the CA side. Indeed sharing the minority vertex forces the shared side to contain C in both triangles, and the orientations there are reversed.

For clarity we give the complete small-array rule needed here. A dot indicates an uncolored vertex. Read the rows starting at the AB side, then upward to C, as in the [array definition](CHIRAL.md#the-triangulation-including-the-seam-convention).

| k | Base array | Allowed single changes |
|---|---|---|
| 2 | D₀ M₀ / M₀ | Change B or C to a dot |
| 3 | · M₀ D₀ / D₀ M₀ / M₀ | Change C to a dot |

Here a change means the **array corner** corresponding to that old vertex. Old colors stay fixed. The following strip rules suffice.

1. A C change at k = 2 must be at the BC endpoint of an edge of J. At k = 3 it must be at the CA endpoint.
2. On a BC/CA strip at most one endpoint changes C. At k = 2 on an AB/AB strip at most one endpoint changes B.

In particular two C changes on a CA/CA strip at k = 2 are allowed. This relaxation of the earlier sufficient rules matters for the count.

### Verifying the rules

The interior array triangles have both colors after any allowed single change. For a strip, put the first old endpoint, the two rows interleaved with the second in reverse order, and the last old endpoint into a list. Its consecutive triples are exactly the triangles of the strip. For a short exhaustive check, the numbers of ordered pairs of changes permitted by the two rules, including no change, are as follows. Equal mixed-side names mean the opposite majority color across the strip.

| k | AB/AB | BC/CA | CA/BC | BC/BC | CA/CA |
|---|---:|---:|---:|---:|---:|
| 2 | 8 | 8 | 8 | 4 | 9 |
| 3 | 4 | 3 | 3 | 4 | 1 |

For example on CA/CA at k = 2 the list for old endpoints D₀,M₀ is

    D₀, (M₀ or ·), M₀, D₀, (D₀ or ·), M₀.

Every triple contains both colors. The [local checker](scripts/run_strips.py) performs the substitutions for all 52 cases, independently of the parent search. Thus every triangle has both colors and [the two-cover identity](FACE_COVERS.md) gives a simultaneous Clar cover from all dots.

### Counting the changes

For k = 3 take the CA endpoint of every edge of L. These D vertices can all change C. In fact any edge of J joining two of them would itself belong to L, because its CA endpoint has only one side CA. Its BC endpoint would then have to be incident with a second edge of L, which is impossible. Conversely any set of C changes allowed by the rules gives a matching of J by taking the corresponding edges. A repeated endpoint would have to be a CA endpoint of one edge and a BC endpoint of another, violating rule 2 on the latter edge. This proves that D is the exact gain from these changes and yields N+D dots.

For k = 2 first take the BC endpoints of L. The same argument with the roles reversed proves rule 2 on J. Whenever a matching edge of M joins two chosen vertices discard one of the two choices. At least ⌈D/2⌉ vertices remain for C changes. On every edge of M choose an endpoint still available and change B there. This gives N/2 more dots. Each array changes at most one corner and every strip passes the two rules, proving the second row.

## 4. From a Clar cover of the parent

**For every parent with a Clar cover of size c there is a matching with o ≤ (N−6c)/2.** Consequently one may use D ≥ 3c−6 in all three bounds, without searching for a new parent matching. For example c ≥ 2N/15 + 4/3 suffices for all three targets.

Start with the [two disjoint face covers](FACE_COVERS.md) obtained from the c selected hexagons. Color each of the c uncolored vertices of the dual, called dots here, independently by a fair coin. Both colors were already present in every triangle. The monochromatic edges therefore give a perfect matching as before. A dot has alternating neighbors, so it cannot be the center of an opposite pair.

Consider any other degree-six vertex. Say d of its neighbors are dots. The dots are independent and d ≤ 3. Its six incident triangles include exactly 6−2d without dots. For an opposite pair at this vertex, the neighbors sharing its color must consist of exactly two at opposite positions. For d = 0,1 this is possible for at most one filling of the d dots. For d = 2, any fixed neighbor of its color determines the whole opposite pair, and if there is none the two dots must form that pair. For d = 3 the three dots alternate around the center and all other neighbors have the opposite color. No pair is possible.

The respective probabilities are thus at most 1, 1/2, 1/4, 0, each at most (6−2d)/6. Sum over the candidate centers. Each of the N−6c triangles without a dot contributes at most three incidences. The expectation is at most (N−6c)/2, proving existence. The [local check](scripts/run_expectation.py) enumerates all neighbor labels for one center color. One may also choose each dot in turn to avoid increasing the conditional expectation, since only its neighbors' probabilities can change and their remaining dot choices have bounded size.

### Three more constructions after any large chiral grid

Let the parent G itself be the [(k,1) construction](CHIRAL.md) on **any** fullerene with n vertices, k ≥ 4. Then N = (k²+k+1)n. **All three of the children of G in the table satisfy the target.**

* If k ≡ 1 modulo three, the matching avoiding the set X of the chiral proof has no opposite pairs. A point of X has no marked edge and all other points have alternating marks.
* For k = 3m with m ≥ 4 the chiral cover exceeds 2N/15 by at least n(9m²−27m−4)/30. For k = 3m+2 with m ≥ 2 the corresponding excess is at least n(9m²−28)/30. Both exceed 4/3 since n ≥ 20. These inequalities use the counts in [the array proof](CHIRAL.md#count).
* For k = 5,6,9 use the same random completion of the chiral dots. The expected numbers of opposite pairs centered **within one array** are respectively 1/2, 0, 0. Here is the finite substitution for these three sizes. Label the array by the [stripe rule](CHIRAL.md#the-other-two-residues). Adjoin all triangles of its three incident strips. AB meets AB, while BC and CA each meet either BC or CA. Thus there are four local cases. Swap the majority and minority labels in the neighboring row precisely on BC/BC and CA/CA. For each nondot point in the array take the link edges opposite it in its six triangles. Go around that cycle and count the fraction of fillings of its neighboring dots giving an opposite pair of the center's color. Sum these fractions over the array. The [checker](scripts/run_expectation.py) gives the [same three counts](results/run_expectation.txt) in each of the four cases. No independence between different centers is needed. The n/2−10 old hexagons add at most n/2−10. Hence some matching has o ≤ n−10 ≤ N/10−4, sufficient for all three children.

### A matching with no opposite pair at k = 3, 6, 9

**For every starting fullerene, its (3,1), (6,1) and (9,1) children admit a perfect matching with o = 0.** Use the base array without any optional corner change at k = 3. The [same four strip cases](results/run_expectation.txt) give zero expected opposite pairs at array points for all three parameters. Each global filling has positive probability and the count is nonnegative, so **every** filling is safe there.

At each of these sizes the A,B,C array corners read ·, D₀, M₀, whereas their old vertices have colors M₀,M₀,D₀. Fill each A corner with its local D₀ and complete any remaining dots arbitrarily. All spokes now have opposite colors at their ends. Old vertices have no other incident edges, hence no opposite pairs either. This proves the claim. In particular all three constructions in the table meet the target when applied next, including after a (3,1) step regardless of whether that first step itself meets the target. In the subsequent straight refinement this attains the maximum possible number of midpoint hexagons.

## 5. Modified leapfrogs and contractions

The [modified leapfrog construction](FLIPS.md) supplies a matching with o = 0 on every one of its outputs, including the unmodified leapfrog. In the marked triangulation each untouched original vertex has alternating marks, each affected original vertex has degree five, and each inserted face center has at most one mark. Thus no hexagon has an opposite pair. Taking these graphs as parents, N ≥ 60, proves the three target bounds and the maximum possible midpoint count at frequency two for this family.

Each subsequent [matching-preserving contraction](ALL_FLIPS.md#a-reduction-preserving-these-certificates) can increase o by at most one. Only the merged vertex becomes a new hexagon and the two opposite vertices become pentagons. All surviving hexagons have unchanged incident marks and order. Hence after t such contractions all three targets still hold if t ≤ N/10−4 with N measured **after** contraction. This includes both infinite contracted families in that note, with N = 58+30r or 56+30r and r ≥ 1.

## 6. Checks and limitations

The [C++ search](scripts/no_opposites.cpp) found a perfect matching with o = 0 for every one of [1,456,598 generated parents](results/no_opposites.txt) through N = 100. A selected edge blocks its opposite edge on each incident hexagon. The search branches at a free vertex with few options, and stops at the first witness. The verification routine uses only the original cyclic adjacency lists and returned partners. It checks the matching, walks faces in the reverse direction from the search, and tests the parity of their free runs and the number of consecutive pairs. It shares the input reader with the search.

This establishes the target by the table on these records for both chiral families, reaching orders 700 and 1,300, and on the 1,456,546 records with N ≥ 40 for straight frequency two. The [earlier finite check](REFINE_TWO.md#finite-evidence) handles smaller straight parents from N = 24. The dodecahedral straight child remains exceptional. The larger tests certify parent hypotheses. They do not enumerate general children of these orders or imply that all children are distinct. Parent coverage depends on buckygen.

A [Python test](scripts/check_runs.py) also assembled the children on 1,829 parent records through N = 54. It used a separate first-free-vertex search for a matching with o = 0 and took the first unrestricted matching as a second test. These choices can coincide. The latter matching had o > 0 on 1,756 records, with a maximum of 11. The test checks both orientations obtained by simultaneously reversing every complementary cycle at straight frequency two, and the two small chiral arrays directly. It verifies the selected faces and the residual pairings in child coordinates. It reuses the earlier Python parent reader, face walks and majority colors. [The table](results/check_runs.txt) counts successful straight targets and extra old faces on the no-opposite trials, counting each parent only once if either orientation qualifies. The particular straight construction misses some small targets, as permitted by the first row's hypothesis.

### Replay

From this directory with Python 3.10 or later and the buckygen 1.1 source directory in BUCKY, using the hashes pinned by [the earlier driver](scripts/clar_sweep.sh), run

```bash
set -euo pipefail
work=$(mktemp -d)
gcc -O3 "$BUCKY/buckygen.c" -o "$work/generate"
g++ -O3 -std=c++17 scripts/no_opposites.cpp -o "$work/test"
python3 -B scripts/run_strips.py | diff -u results/run_strips.txt -
python3 -B scripts/run_expectation.py | diff -u results/run_expectation.txt -
"$work/generate" -d -S12 54d | python3 -B scripts/check_runs.py | diff -u results/check_runs.txt -
"$work/generate" -d -S12 100d | "$work/test" | diff -u results/no_opposites.txt -
```
