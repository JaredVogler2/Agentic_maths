# Where can the next Clar counterexample occur?

[Research log](README.md) · [General transformation theorem](OBLIQUE.md) · [Midpoint formula](FREQUENCY2.md) · [Sevenfold transfer](CHIRAL21.md) · [Thirteenfold transfer](CHIRAL31.md)

**28 December 2026 UTC · Proof draft for review.** A fullerene is a simple cubic 3-connected plane graph with pentagonal and hexagonal faces. Its Clar number C is the maximum number of disjoint facial hexagons whose deletion leaves a perfect matching. Write v for its order. We distinguish the original numerical target **⌈(v−20)/10⌉** from **⌈v/10⌉**, which is two larger. The [eight recorded exceptions](results/clar_polynomial.txt) violate even the first target.

## A reduction for a smallest additional exception

**Proposition.** If a graph outside those eight misses the original target, every such graph of least order is either

1. a graph admitting no nonidentity Goldberg–Coxeter representation, or
2. the (2,0) transformation of a graph admitting no nonidentity Goldberg–Coxeter representation.

Here a representation uses a fullerene parent. We allow reflection. The proposition is conditional on the [general construction](OBLIQUE.md) and the two transfer proofs below. It uses no large-order census.

**Proof.** Take a least additional exception and suppose it has a nonidentity representation on N parent vertices. The general construction gives even the stronger target except at the three pairs below. Let c be the parent Clar number. In the two chiral cases fix a maximum cover and its residual matching. On every unselected face mark residual matching edges and edges bordering selected hexagons. Write o★ for the number of hexagons with two opposite marks and D = (N−6c)/2 − 6 − o★. The run count in both proofs gives D ≥ 0.

| Transformation | Constructed lower bound | Necessary for missing the original target |
|---|---|---|
| [(2,1)](CHIRAL21.md) | N/2 + 4c + ⌈D/2⌉ | c < (N−10)/20 |
| [(3,1)](CHIRAL31.md) | N + 7c + D | c < (3N−20)/70 |
| [(2,0)](FREQUENCY2.md) | (N−min q)/2 midpoint hexagons | min q > N/5 + 4 |

The inequalities in the last column are strict because the constructed counts are integers. Here q sums the numbers of odd components on face boundaries in a spanning collection of cycles and isolated edges.

For N ≥ 30 the first two right-hand thresholds are both at most (N−20)/10. A smaller parent violating its own target would therefore be necessary. None of the eight exceptions can serve, as their recorded Clar numbers pass both transfer thresholds. For 20 < N < 30 use a cover with one hexagon instead. [Single-face resonance](CHIRAL31.md#the-additive-bound) gives D ≥ 2 for this choice and hence at least N/2 + 5 and N + 9 respectively. At N = 20 use the empty selection, giving D = 4 and counts 12 and 24. All meet the original target.

Only (2,0) remains. Suppose its parent itself comes from (a,b) with Q = a² + ab + b² > 1. Subdividing every elementary dual triangle into four halves the lattice spacing. Rescaling to unit spacing doubles the old side vector to (2a,2b). Half-turns across sides and the rotations at old vertices preserve this finer lattice, so the construction agrees across seams, including after reflection. The combined area factor is 4Q. As Q is 3, 4 or at least 7, the combined factor is 12, 16 or at least 28, all covered by the general theorem. This proves the proposition.

## What remains at frequency two

For every perfect matching with o hexagons containing opposite matching edges the complementary cycles give q = 12 + 2o. Thus any parent of a further failing (2,0) child must have **o > N/10 − 4 for every matching**. This is weaker than requiring a matching with no opposites to prove success. Even an obstruction to the midpoint bound can be overcome by old hexagons in the child. For example the midpoint ceiling N/2−6 is itself below the target for N < 40. The dodecahedron has no old hexagons and gives the known order-80 exception with C = 4.

The [arbitrary-cap construction](FREQUENCY2.md#2-lengthening-a-tube-without-assumptions-on-the-caps) removes every sufficiently long tube parent of the specified alternating type for all three pairs. The [5,900,939 generated parents](results/frequency2_parents.txt) through 114 each had a matching with o = 0. These records constrain a search. They do not prove that every fullerene has this property.

## Density after mixed chiral steps

For E = N−6C, subtracting six times the first two bounds from the new orders gives

    E₂₁ ≤ 4E − 6⌈D/2⌉,      E₃₁ ≤ 7E − 6D.

In particular the uncovered fraction after r sevenfold and s thirteenfold steps, in any order, is at most its initial value times (4/7)ʳ(7/13)ˢ. After any two such steps this is at most 16/49 < 2/5. Hence all these descendants meet the stronger target and the Clar density tends to 1/6 as the step count grows. The [area theorem](OBLIQUE.md#6-a-uniform-asymptotic-consequence) also treats growth of general parameters. This calculation gives a stepwise estimate using the cover itself.

## Independent checks and limits

Run from this directory in Bash with Python 3.10 or later and assertions enabled.

```bash
set -eo pipefail
for test in family_audit chiral21_metric chiral21 chiral31 frequency2; do
  python3 -B "scripts/$test.py" | diff -u "results/$test.txt" -
done
```

[family_audit.py](scripts/family_audit.py) imports none of the construction code. It recovers all unit triangles by squared distance in two adjacent (3,1) charts and checks both colors on [672 triangles over 48 pairs](results/family_audit.txt). The separate [(2,1) metric check](results/chiral21_metric.txt) covers 600 triangles over 100 pairs. Both reuse the proposed labeling rules. For the face counts the audit compares connected components with exhaustive matching on all 96 boundary masks, including a second comparison on free vertices for all 29 admissible mark sets. It checks both thresholds on the eight stored rows and adds the parent counts. The [large matching run](FREQUENCY2.md#4-a-larger-finite-search-for-the-matching-condition) needs buckygen and is separate.

These checks do not independently establish the selection rules globally, the older area theorem, generator completeness or novelty. Neither unrestricted chiral family has been settled. A larger counterexample could still descend to a smaller unrecorded one.
