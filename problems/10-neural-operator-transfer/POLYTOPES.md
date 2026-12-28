# A second way to check the joint-score theorem

[Manuscript](selection.pdf) · [Program](scripts/polytope_audit.py) · [Results](results/polytope_audit.txt) · [Review guide](REVIEW.md)

**28 December 2026 UTC.** Theorem 4 permits a compact polytope of positive score vectors per system, with independent choices across systems. The five measured systems cannot identify the true error set. This audit uses artificial joint constraints to test the theorem.

The program implements the preliminary linear programs and the single optimization over the policy and dual multipliers in Theorem 4 with SciPy HiGHS. It imports no other project code. The previous numerical check tested the adversary at a given distribution. The new calculation also optimizes the distribution.

As a separate check it solves the game directly on **pairs of complete normalized rows** using exact rational arithmetic, without the dual formulation, minimization of the outside rows or clipping rule.

## Why the exact check works for two systems

1. Split each raw polytope into closed regions according to the index k of a minimum score. Retain ties in every applicable region. Enumerate vertices by intersecting every set of m independent tight inequalities, testing feasibility afterward. At a vertex the active normals span the ambient space, since otherwise a short segment in both directions orthogonal to them would remain feasible. This includes lower-dimensional regions.
2. Divide each vertex x by its kth coordinate. The normalized region equals the convex hull of these images. In a convex combination the new weights are proportional to the original weights times the kth coordinate. Dividing the new weights by those same positive coordinates and renormalizing proves the reverse inclusion.
3. In a product of two normalized regions write the rows as u and v. For each comparator j cut the product by the plane uⱼ = vⱼ. On either side its worst ratio is linear. Subtract the lottery's expected score on either one of the two systems. For fixed j and system the linear minimum occurs at a vertex of the cut product. Minimize over comparator and system choices.
4. Each such vertex is an original vertex or a cut through an edge. An edge of a product fixes one factor at a vertex and follows an edge of the other. The smallest containing face is a product of the two smallest containing faces, with dimensions adding. The code intersects **all** segments joining two vertices of the varying factor. Extra intersections are feasible. Segments contained in the plane need only their endpoints.
5. Evaluate the true best fixed comparator on each resulting table. Its gain is the smaller of two linear payoffs, one per system. The list includes a minimizer from step 3 and every extra table is admissible. Row order is immaterial. Drop componentwise larger payoff rows. Intersect the normalization equation with every independent selection of m active inequalities including nonnegativity and guaranteed-value constraints. The optimal face is nonempty and compact because the value is fixed and the lottery lies in a simplex. A vertex therefore attains the optimum. All these steps use fractions.

## Results and limits

- The common-scale segment gives **7/15**, its coordinate box gives **−5/46**, and both the single-score example and the completely tied table give zero.
- The additional 36 deterministic test pairs have three models each. The script cuts integer boxes by two linear constraints through their centers. Twelve pairs impose two equalities per row. The other 24 pairs use half-spaces. Each center remains feasible. Both the computed optimal value and the worst payoff at the returned distribution agree with the exact solution within 10⁻⁹ in all 40 tests.
- On the five measured systems the joint LP reproduced all 16 full-box values within 10⁻⁹, including the signs of the eight bracket endpoints. The endpoint-only set is discrete and is excluded from this LP. The [rational check](scripts/reduced.py) covers all 17 cases separately.

The tests share the same objective and small polytope descriptions. The numerical program uses a tolerance of 10⁻⁹ to classify feasible minimum indices. Near-degenerate inputs outside these experiments can require exact arithmetic. The numerical results check implementations. The general proof depends on linear programming duality and strict positivity. Constraints across systems remain outside its scope.

## Replay

From the study directory, using Bash with Python 3.12, NumPy 2.3.5, SciPy 1.17.0 and assertions enabled, run

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
python3 -B scripts/polytope_audit.py | diff -u results/polytope_audit.txt -
```

The log prints exact comparison values after the floating-point solve passes. A solver can select a different optimal distribution. Only its value and guarantee are compared.
