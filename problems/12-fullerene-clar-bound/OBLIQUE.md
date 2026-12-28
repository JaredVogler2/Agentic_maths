# Clar covers for Goldberg–Coxeter transformations

[Research log](README.md) · [Local templates](scripts/oblique.py) · [Independent assembly](scripts/check_oblique.py) · [Sources](SOURCES.md)

**Proof draft · 28 December 2026 UTC.** Let G be any simple cubic 3-connected plane fullerene on N vertices. For integers a ≥ b ≥ 0 write Q = a² + ab + b². Write H for its (a,b) Goldberg–Coxeter transformation, with v = NQ vertices.

**Theorem.** For **Q ≥ 19**, H has Clar number at least ⌈v/10⌉. The same conclusion holds at Q = 3, 9, 12, 16. Equivalently this proves the bound for every nonidentity transformation except the three parameter pairs (2,0), (2,1) and (3,1). We omit the zero pair. Reversing the orientation of the lattice gives the mirror statement.

The number v/10 is two higher than the expression (v−20)/10 in the original question. The result includes every oblique parameter pair with a > b ≥ 2. For example, (3,2) gives at least 2N disjoint resonant hexagons on 19N vertices and (5,3) gives at least 6N on 49N vertices. The parent needs no hypothesis on its own Clar number. This is a construction theorem. It gives no lower bound for fullerenes that have no such description.

**Additional matching result.** For coprime a,b and Q ≥ 13, H admits a perfect matching with no hexagon containing two opposite matching edges. For (2,1), a matching can be chosen to have exactly the same number of such hexagons as any prescribed parent matching. These matchings can differ from those used to realize the Clar bound.

## 1. Geometry and the local coloring

We first take a > b > 0 coprime. Put L = √Q. On the oriented spherical dual of G give each old triangle side length L. In lattice coordinates with unit basis vectors at 60 degrees its positively ordered corners can be placed at

    A = (0,0),     B = (a,b),     C = (−b,a+b).

Unfold adjacent triangles across their common sides. In each chart use the unit triangular lattice, including across the old sides. This is consistent because the next triangle is obtained by a half-turn about the midpoint of the shared side, which preserves the lattice. Cyclically relabeling the corners uses a lattice rotation through 120 degrees and a lattice translation. Around an old vertex the incident sectors have total angle five or six times 60 degrees. Unfolding a full turn changes the chart by a rotation through zero or 60 degrees about a lattice point, so the unit triangles fit there as well. The new triangulation has Q times the old area measured in elementary triangles. Its dual is H.

There are no other lattice sites on old edges, by coprimality. Each old triangle has (Q−1)/2 strictly interior sites by Pick's theorem, since its area in fundamental parallelograms is Q/2 and its boundary has three lattice points. Old vertices retain their degrees and other sites have degree six. Here a **spoke** joins an old vertex to a site at unit distance. There is one such site strictly inside each incident sector. Indeed the old edge direction is strictly between consecutive unit directions and the altitude L√3/2 exceeds two, since Q ≥ 7.

A unit segment cannot cross two distinct old edges in their interiors. In the intervening triangle the two sides meet at a lattice vertex O and make an angle of 60 degrees. Crossing both strictly would require the segment to subtend more than 60 degrees at O. Its endpoints each have distance at least one from O, ruling this out by the cosine rule. An edge at an old vertex stays in its incident sector. Consequently each neighbor of a new site belongs to its own old triangle or one of the three distinct triangles across its sides. The six neighbors are distinct in these charts. Spokes at an old vertex are distinct for the same reason. Thus the triangulation is simple.

A unit triangle without an old corner can likewise cross at most one old side. Otherwise two crossed sides bound an intermediate sector and the angular span of its three vertices about the common old corner would exceed 60 degrees. This span is attained by two vertices, since the old lattice point is outside the elementary triangle. A triangle containing an old corner crosses just one incident side, having one spoke in each of two consecutive sectors. Count such triangles with that side. Thus the triangles that need checking lie in one old triangle or across a single shared side.

### The divisible case

If 3 divides a−b, use X consisting of the sites with x−y ≡ 0 modulo three, including every old corner. This definition agrees in adjacent charts since all old corners have that residue, and each unit triangle meets X once. This also works for (1,1), where the new sites are the old triangle centers and the construction is the usual leapfrog. In that case take X to be the old vertices.

Mark every edge avoiding X. Every elementary triangle then has exactly one marked edge, giving a perfect matching in H. No old corner has a marked edge. Every site outside X has six neighbors, alternately in and out of X, so no pair of marked edges is opposite. The sites outside X give v/3 alternating hexagons by counting incidences. Their conflict graph is connected and cubic, since a walk through a site of X can detour around its neighbors. Remove one vertex, then repeatedly remove a vertex of degree at most two, possible by connectivity of the original cubic graph. Coloring in reverse gives a three-coloring after the first deletion and at least ⌈(v/3−1)/3⌉ ≥ v/10 disjoint alternating hexagons for v ≥ 30. See also [the straight case](REFINEMENTS.md#multiples-of-three).

### The other two residues

Choose any perfect matching of G. Such a matching exists by Petersen's theorem. Use the [two-color correspondence](FACE_COVERS.md) to color its old dual vertices so that each old triangle has both colors and its unique monochromatic edge crosses a matching edge. Choose the cyclic labeling with A and B of the majority color M and C of the minority color D, local to that triangle.

The corners now have three distinct lattice residues x−y modulo three. Give each interior site the old color of the corner with its residue. Equivalently D occurs precisely at

    x−y ≡ −(a−b) mod 3.

Every unit triangle within a single chart has three different residues. In the chart obtained by unfolding a shared side, **the two endpoint residues have fixed colors on both sides**. If these are different, every crossing triangle already receives both. If they are equal, the third residue has the opposite color on both sides. This proves the coloring rule, including at old vertices.

## 2. Erasing a full interior residue

The [two-cover identity](FACE_COVERS.md) permits erasing any sites so long as each elementary triangle retains both colors. All the erased sites are then disjoint hexagons that alternate on one matching. In particular, deciding which colors to erase does not require independently solving a residual matching problem.

For an interior site P write

    u = det(B,P),   w = det(P,C),   z = Q−u−w,

where det is the ordinary integer determinant in lattice coordinates. Call a site deep if min(u,w,z) ≥ a+b. Each unit step changes any of these quantities by at most a+b. Thus its entire unit star lies in the **closed** old triangle. Erase all deep sites having the residue of A. Every incident triangle still has the B and C residues with opposite colors, and other old triangles cannot erase its remaining corners.

At most a+b−1 sites have 0 < u < a+b. Two sites with the same determinant differ by an integer multiple of B by coprimality, and the parallel chord through interior sites is strictly shorter than B. Rotation proves the same count at the other two sides. Cyclic rotation of the old triangle preserves depth and cycles all three residues. Hence the number of dots in each triangle is at least

    ((Q−1)/2 − 3(a+b−1))/3 = (Q+5−6(a+b))/6.

This is at least Q/10 whenever 2Q ≥ 30(a+b)−25. In particular this covers every a ≥ 15, since 2Q−30(a+b) = 2a(a−15) + 2b(a+b−15) ≥ 0.

## 3. The remaining finite templates

Among coprime a > b > 0 with a < 15, 3 not dividing a−b and 2Q < 30(a+b)−25, there are 34 pairs. We use the same set of local sites in every old triangle. The [template checker](scripts/oblique.py) constructs and rechecks one such set in exact integers for each pair. [All 32 pairs other than (2,1) and (3,1)](results/oblique.txt) give at least ⌈Q/10⌉ dots per old triangle. The two smaller cases are controls where this particular method falls short.

Here is the complete finite test. Label directed sides AB, BC, CA as 0, 1, 2. Across a side the old colors must agree at the common endpoints in reverse order. The resulting ordered pairs of side labels are

    (0,0), (1,2), (2,1), (1,1), (2,2).

Only the last two require interchanging M,D in the second triangle. For the pair (i,j), with old corners V₀,V₁,V₂, put a neighbor's site P at

    V_{i+1} − R^(i−j) (P−V_j),    R(x,y) = (−x−y,x),

with corner indices modulo three. Keep its original local site P as its erasure key. Old corners are never erased. Enumerate every elementary triangle within the first array and every elementary triangle across the shared edge. These are exactly the translates of either {(0,0),(1,0),(0,1)} or its negative contained in the chart, retaining only triangles touching the first interior. Both the geometry and the count of triangles per parent are checked.

For each elementary triangle and each of the two colors, collect the set of erasure keys bearing that color. Ignore this constraint if an old corner already supplies the color. If the set is a singleton forbid its key. Otherwise the two keys conflict. A deterministic greedy rule takes the available key with the fewest available conflicts, breaking ties by increasing x then y, and removes the key and its conflicts. Finally substitute the chosen keys back into every triangle and verify both colors survive. This last test is sufficient regardless of how the keys were found.

## 4. Opposite matching edges

We continue with coprime a > b > 0 and 3 not dividing a−b. First use the full coloring of Section 1 without erasures. Two opposite matching edges on a hexagon correspond exactly to a monochromatic straight triple in the triangulation, centered at its degree-six site.

**Away from old vertices.** Consider a straight triple centered at an interior site P that is not a spoke neighbor. It meets at most two adjacent old triangles. Otherwise the length-two segment crosses two sides of some intervening old triangle, meeting at an old vertex O. In the unfolded chart its endpoints at P±e with unit e would subtend more than 60 degrees at O. But s = |P−O|² is at least three. The point P is in the intervening old triangle since each unit half of the segment crosses at most one side, and the only smaller positive squared lattice length is one. The cosine of the angle is

    (s−1) / √((s+1)²−4((P−O)·e)²) ≥ (s−1)/(s+1) ≥ 1/2,

using Euclidean lengths and dot product. This excludes such a crossing. The triple has three different residues, so the same two-endpoint argument as for the triangles gives both colors.

**Near an old vertex O.** In cyclic order write Bᵢ for its coarse neighbors. Let Uᵢ be the unit spoke site in the sector from OBᵢ to OBᵢ₊₁, measuring the coordinates below from O. As the sectors rotate by 60 degrees, both their unit directions and their old sides change the sign of the residue. Consequently the colors at Uᵢ form exactly the cyclic list of colors at Bᵢ, shifted by zero or one. This is true locally even at a degree-five corner because a step to the next sector rotates both directions together.

The six neighbors of Uᵢ are O, Uᵢ₋₁, Uᵢ₊₁, W₋ = Uᵢ+Uᵢ₋₁, W₊ = Uᵢ+Uᵢ₊₁ and 2Uᵢ. The W sites have the residue and color of O in their incident sectors. These coordinates are valid because the old altitude exceeds two. The three opposite pairs at Uᵢ are (O,2Uᵢ), (Uᵢ₋₁,W₊) and (Uᵢ₊₁,W₋). The first triple lies within one sector. For the remaining pairs, a monochromatic triple would force O and two consecutive spoke sites to have the same color, contradicting the elementary triangle rule. Thus the only opposite pairs are centered at old vertices and their number is **exactly the parent count**.

**Removing the inherited pairs.** For Q ≥ 19 set every Uᵢ opposite in color to its O. The modified neighborhoods are disjoint at distance one from the different old corners. The W sites and the 2Uᵢ sites are unchanged. In the cyclic link of Uᵢ the sites O, W₋, W₊ alternate with the other three neighbors, so every incident triangle still has both colors. There are no opposite pairs centered at O or at a spoke neighbor by the same link. At either W site an adjacent changed spoke has opposite color to the center. At 2Uᵢ the only triple involving this changed spoke also contains 3Uᵢ. This point has the color of O, since its residue is zero relative to O. It lies in the sector by the altitude bound and is unchanged, since L > 4. This accounts for every triple affected by the recoloring.

For Q = 13 the only case is (3,1), covered by [the direct six-site check](RUNS.md#a-matching-with-no-opposite-pair-at-k--3-6-9). The altitude argument about 3Uᵢ alone would not justify the last recoloring at this smaller size. This proves the additional matching result.

## 5. Composition and scope of the conclusion

Let g = gcd(a,b) > 1. Take the primitive transformation (a/g,b/g) first and then its straight refinement of frequency g. This is the stated (a,b) grid because the second subdivision divides all unit lattice spacings by g in the same charts. In detail the lattice used for the second stage has basis vectors 1/g times the old unit basis. Its lines agree on adjacent unit triangles of the first stage and are preserved by their charts' translations and sixfold rotations, also at an old degree-five corner. After rescaling back to unit spacing the old side vector is therefore (a,b). This also allows (1,0) as the identity when b = 0.

* For g ≥ 3, [the straight refinement result](REFINEMENTS.md) gives C ≥ v/10.
* For g = 2 and primitive factor Q₀ ≥ 3, put N′ = NQ₀. If Q₀ is divisible by three, the first construction above has no opposite pairs and N′ ≥ 60. Otherwise Q₀ ≥ 7 and the inherited matching has at most N/2−10 opposite pairs, since the parent has that many hexagons. In either case the count o satisfies o ≤ N′/10−6. By [the run proof](RUNS.md#2-straight-frequency-two) the straight child has at least N′/2−6−o ≥ 2N′/5 = v/10 midpoint hexagons.
* For g = 2 with primitive pair (1,0) this is the excluded straight case (2,0).

Thus all the claimed parameter pairs are covered. This does not resolve the excluded three pairs for arbitrary parents, prove existence of a matching avoiding opposites in every fullerene, or settle the general Clar conjecture. In particular the known straight dodecahedral refinement exception lies outside the theorem.

## 6. A uniform asymptotic consequence

**Corollary.** For every positive Q the fraction of selected hexagons in an optimal cover satisfies

    1/6 − √7/(2√Q) ≤ C(H)/v ≤ 1/6.

Thus the ratio approaches 1/6 as Q grows, uniformly in the parent. This statement concerns growing transformation factors. It gives no such limit for arbitrary sequences of fullerenes of increasing order.

The upper bound counts the six vertices consumed per selected face. For Q ≤ 13 the lower bound is nonpositive. For 13 < Q ≤ 144 it follows from C(H)/v ≥ 1/10 proved above. Take Q > 144, write S = a+b, g = gcd(a,b) and L = √Q. On any line parallel to an old side, the lattice sites are spaced L/g apart. Each parallel chord strictly inside has length less than L and contains at most g sites. The determinant levels for the side are multiples of g. Also S ≤ 2L/√3.

### When three divides a−b

Use the matching in Section 1. The eligible sites are the two nonzero residues, giving v/3 alternating hexagons in total. In each old triangle retain only sites with all three determinants at least S. All neighbors of each retained site lie in the closed triangle. Among the two nonzero residues take whichever has more retained sites in this triangle. Its members are pairwise nonadjacent since a unit step changes residue. Choices in different triangles cannot conflict since none is on a shared side. The retained faces alternate on the same matching.

Bound the number of eligible sites lost per old triangle, charging half for each lost site on an open side. Old corners have residue zero. For one side consider determinant levels jg where 1 ≤ j < S/g.

* If 3 divides a/g−b/g, along these parallel lines the residue is constant and vanishes whenever 3 divides j. Indeed a/g and b/g are equal and nonzero modulo three, so the primitive determinant equals a nonzero multiple of the residue modulo three. There are at most 2S/(3g) contributing levels. The side itself has no eligible sites.
* Otherwise 3 divides g. Along each parallel line the residues cycle, so among at most g consecutive sites at most 2g/3 are eligible. The side itself has g−1 interior sites and contributes at most g/3 after halving.

In both cases at most 2S/3 eligible sites are charged to one side. Summing the three sides, then taking at least half the remaining sites, gives C(H) ≥ v/6 − NS. This implies the stated result since 2/√3 < √7/2. The [pentagon pairing argument](PENTAGON_PATHS.md#computation-and-checks) gives a separate bound using earlier work.

### Other residues

For a straight grid (b = 0) the [straight construction](REFINEMENTS.md) gives at least Na(a−5)/6 for a > 12, which suffices.
It remains to handle a > b > 0 with 3 not dividing a−b. Keep the coloring of Section 1, now allowing g > 1. At any interior lattice point of a shared old edge use the color prescribed by either adjacent triangle, chosen once per point. In an unfolded chart the two endpoint residue classes agree across the side. Only the third class can disagree, and only when those endpoint colors are distinct. In that case the other two classes already supply both colors.

For the last case, a unit triangle without an old corner can **meet** at most one old edge, even allowing boundary contacts. The angular argument in Section 1 now needs to exclude equality at 60 degrees. Equality would force two unit triangle vertices at distance one from the common old corner on its two side rays. This is impossible because the step between successive lattice sites on an old side has length L/g ≥ √7. A triangle containing an old corner has the same two spokes as before. Thus the coloring is valid everywhere.

Erase the sites of residue A with all three determinants **strictly greater** than a+b. Every incident elementary triangle stays strictly inside the old triangle, avoiding the edge choices entirely. Pick's theorem gives (Q−3g+2)/2 interior sites. For each side the determinant is a multiple of g, with at most g sites at each positive level since the chord is shorter than L and the sites are spaced L/g apart. Thus at most a+b sites per side are lost to the stricter depth cutoff. By rotation the number erased per old triangle is at least

    (Q−3g+2)/6 − (a+b).

Set t = S/g ≥ 3 and r = (a−b)/g ≥ 1. Since 4Q/g² = 3t² + r²,

    7Q/g² − (2t+1)² = (5t²−16t+7r²−4)/4 ≥ 0.

The last polynomial is increasing in t for t ≥ 3 and vanishes at t = 3, r = 1. Thus S+g/2 ≤ √(7Q)/2. Dividing the count by Q gives the result.

An [independent lattice count](scripts/density.py) checks the losses on 1,006 factors with a ≤ 45 and Q > 144 in the branches using chords, including 405 with g > 1. It counts the actual sites without using the templates. The finite check supplements the argument for arbitrary Q.

## 7. Replay and independent checks

From this directory use Python 3.10 or later with assertions enabled.

```bash
set -euo pipefail
python3 -B scripts/oblique.py | diff -u results/oblique.txt -
python3 -B scripts/density.py | diff -u results/density.txt -
python3 -B scripts/check_oblique.py | diff -u results/check_oblique.txt -
python3 -B scripts/oblique_audit.py | diff -u results/oblique_audit.txt -
```

The [second program](scripts/check_oblique.py) reads three [stored parent maps](results/flip_inputs.json). It uses the chosen erasures from the first program but reconstructs the graph by crossing sides with integer barycentric coordinates. For each negative coordinate it replaces the opposite old corner by the other coarse triangle's corner. It then verifies vertex degrees, edge incidences, selected hexagons and the remaining perfect matching. It also reconstructs cyclic orders and checks the number of opposite pairs before and after the spoke change where applicable.

The [108 cases](results/check_oblique.txt) use all 34 small parameters and two larger pairs on each of the three parents. They contain 849,600 child vertices in total. The parent matchings have 0, 7 and 9 opposite pairs, respectively. The check includes both small control pairs but makes no target assertion on them. The first program also checks 325 cases of the interior bound through a = 39. A [third program](scripts/oblique_audit.py) uses the same candidate erasures but reconstructs adjacent charts with parallelograms and inverse rotations. It checks every incident triangle and opposite direction at [18,468 interior stars across four settings](results/oblique_audit.txt), including the 34 finite parameters and four further coprime examples. These are internal calculations. The geometrical argument, comparison with prior work and full scope of the original question require external review.
