# Unrestricted grid placements with two unbounded periods

[Research log](README.md) · [Model](MANUSCRIPT.md#2-model) · [Weights](results/planes.json) · [Interval checker](scripts/verify_planes.py) · [Output](results/planes.txt)

**Computational theorem for review · 28 December 2026 UTC.** On every **4 × 4m × 4n** grid with integers m,n ≥ 2, every feasible nontranslate of the reference costs **more than 0.115 eV per cell**. Both dimensions may grow independently. Sr, Ti and O can change positions simultaneously. There is no required symmetry of the placement within the chosen cell.

This complements the [8 × 8 × 4r result](TUBES.md). The new weights control three continuous frequency planes. A separate interval test below shows why the new weights alone cannot cover the older family.

## 1. Statement and reduction

Use the fixed [SrTiO₃ model](MANUSCRIPT.md#2-model), including its neutral conducting Ewald convention, exact decimal parameters, composition, exclusions and Buckingham cutoff. Let Γ ⊆ 4ℤ³ be any finite-index period lattice in grid units, b = [4ℤ³ : Γ]. Let Sⱼ shift an indicator by **four** grid steps in direction j. Count D failed same-species shifts over all occupied sites and all six signed four-step shifts in a cell. Count repeated endpoints with multiplicity.

Suppose each of the three species indicators u satisfies

    (S₁ − I)(S₂ − I)(S₃ − I)u = 0.

This includes unrestricted placements if Γ contains any one of 4e₁, 4e₂, 4e₃, even with oblique remaining periods. The bounds are

- ΔE > (0.173/12) D eV when D > 0,
- ΔE > 0.077 b eV for every nontranslate when D = 0.

To see the generality of the hypothesis, take L ≥ 3 primitive cells along each axis, and index them by p modulo L. Exchange Sr and Ti within cells with p₁ = p₂ = 0. In cells with p₃ = 0 shift the oxygen at 4p + (0,2,2) one grid step along axis two. A shifted oxygen has squared grid distance at least five from the cations and from oxygens of the other two types. Oxygens of its own type are at least three steps away. Each change is invariant along at least one axis, so every indicator satisfies the equation. The placement has axial periods 4L in all directions. The Sr indicator has a nonzero mixed second difference for eight-step shifts along axes one and two, so the earlier line test misses this example.

By finite Fourier inversion the hypothesis is equivalent to every occupied frequency having at least one coordinate in (π/2)ℤ. Reflection and permutation reduce the test to

    q = (lπ/2, x, y),    l = 0,1,2,    0 ≤ x ≤ y ≤ π.

Use the species order O, Sr, Ti, charge vector Z = (−2,2,4), and the symbols H, V, M = H − V from [the line proof](TUBES.md#1-from-placements-to-a-matrix-inequality), taking H here to be the full Ewald symbol. For every nonzero primitive frequency q all three components are multiples of π/2. With sⱼ = cos(2qⱼ), f = s₁s₂s₃, set A = (f∑sⱼ, 1, f). As in that proof the exact kernel equations M(q)A = 0 at the primitive frequencies and M(q) positive semidefinite everywhere else on the three planes away from zero imply ΔE ≥ ΔE_V. Populations cancel the term at zero.

### Short-range inequalities

The [checker](scripts/verify_planes.py) corrects 33 stored entries by the exact linear system from [Section 5 of the line proof](TUBES.md#5-enforcing-exact-zeros-and-checking-the-intervals). The corrections all have absolute value below 10⁻⁸. As of 28 December 2026 the [direct Ewald calculation](scripts/primitive.py) supplies the primitive values and derivatives. An axial calculation [cross-checks the corrections](results/primitive.txt). For positivity we use a separate two-variable computation.

Apply [the packing inequality](LOCAL_PACKING.md) and the sign tests in [Section 2 of the line proof](TUBES.md#2-what-the-short-range-weights-imply) to the new weights. In that notation ΔE_V ≥ ΔE_W, with every contribution to ΔE_W nonnegative. For class (0,0,4) the three diagonal entries of W are below −0.173. The factor 1/12 comes from six signed directions and the half weight of like pairs. If D = 0, every species occupies entire residues modulo four. Translate Sr to 000. For Ti outside 222 the folded off-support Sr–Ti contribution exceeds 0.077 b. Otherwise 222 is occupied by Ti, excluding the oxygen residue type 122 since it would be just one step away. Every other permitted off-support oxygen residue contributes more than 0.077 b through Sr–O alone. This proves the two bounds given the matrix test.

If D > 0 at least two species-residue classes are partially occupied, since the population of each species is divisible by b. On the m × n torus within one partial class, a mixed line contributes at least two failed directed shifts, even for length two. If both directions have mixed lines this gives four. If one direction has none, the mixed line in the other direction repeats at least twice. Thus D ≥ 8, giving the stated 0.115 eV since b ≥ 4. On a rectangular grid with at least two primitive repeats in **all three** directions and the stated mixed difference condition, the [three-dimensional count](TUBES.md#2-what-the-short-range-weights-imply) gives D ≥ 12 when positive, hence a gap above 0.173 eV for each nontranslate.

## 2. Analytic functions to certify

Write r = qᵀq, with the bilinear square also for complex q. For j = 1,2,3 let Mⱼ be the leading j × j block. We certify the real functions

    Fⱼ(q) = r det Mⱼ(q).

Write M = G + E ZZᵀ/r, with E = (4πK/h) exp(−r/1.21), h = 0.975, K = 14.399645351950543. This isolates the central reciprocal term of the [Ewald formula](TUBES.md#3-reducing-the-coulomb-symbol-to-one-variable) at dimensionless splitting parameter 0.55. In a determinant expansion by columns at most one column of the rank-one term survives. Each Fⱼ therefore extends analytically across r = 0 wherever G is analytic.

Divide [0,π] into six equal intervals on each free axis. On a tile, allow each coordinate to range in its complex Bernstein ellipse of parameter 7, obtained by mapping (w+w⁻¹)/2, 1/7 ≤ |w| ≤ 7, from the standard interval to the tile interval. Each coordinate differs from its midpoint by at most 25π/84 < 1. Thus |r| < 50 and |E| < 1200.

We use **|Fⱼ| < 10²⁵** on the product of these ellipses. Here are the bounds behind this estimate.

1. For the truncated real-space cosine sum including −V and the constant self shift, the checker sums absolute orbit coefficients times exp(d₂+d₃) for sorted d₁ ≤ d₂ ≤ d₃. This dominates the two complex cosine factors. Every entry bound is below 10⁷. For the omitted direct shells of maximum norm m ≥ 26, a scalar bound per shell before charge multiplication is

       15 (24m²+2) exp(−0.3025m²+2m)/m.

   The first term doubled, even times 16, is below one. The ratios are below 1/2 by the Gaussian exponent.
2. For a noncentral reciprocal lift of maximum index m ≥ 1, the real part of the squared length is at least ((2m−1)π−1)²−2 > 2. The first shell contributes at most 26·200·16/2 per entry. For m ≥ 2 use that same lower bound in both the exponential and denominator, with 24m²+2 lifts. Twice the m = 2 bound is below one, and successive shell bounds have ratio below 1/2. Thus the sums converge normally, with |Gᵢⱼ| < 1.1·10⁷.
3. With C = 1.1·10⁷ the column expansion gives |Fⱼ| ≤ 6·50 C³ + 18·1200·16 C² < 10²⁵.

For **real nodal evaluations** the direct shell bound omits the factor exp(2m). Retain reciprocal indices through maximum norm two, skipping terms of squared length greater than 210. The skipped in-cube terms cost at most 125·200 exp(−210/1.21)/210. For m ≥ 3 use (24m²+2)·200 exp(−u²/1.21)/u² with u = (2m−1)π. The omitted direct and reciprocal scalar sums combined are below 10⁻⁶⁵ by doubling the first exterior shell bounds in each case. The code attaches this error before multiplying by the charges. Every node is interior, avoiding the pole.

## 3. Tensor interpolation and the kernel corners

Use unit coordinates u,v on each tile. In each coordinate interpolate at the N = 50 roots of T_N(2u−1), with T the Chebyshev polynomial. Write P for the tensor interpolant of any Fⱼ. We need bounds on the value **and second derivatives** of Fⱼ − P.

The shifted tensor Chebyshev coefficient at indices k,l has absolute value at most 4·10²⁵·7⁻⁽ᵏ⁺ˡ⁾. This follows by expanding on the two Laurent circles above and combining opposite powers. At the root nodes any higher mode aliases to zero or a signed mode of degree below N, by the cosine addition formula. Only terms with max(k,l) ≥ N contribute to the error. For m = max(k,l), Markov's polynomial inequality on [0,1] bounds a first derivative by 2m² and a pure or mixed second derivative by 4m⁴ for either the original or aliased basis polynomial. Hence 8m⁴ bounds their difference through derivative order two.

For k = N+i, l ≥ 0, we have m⁴ ≤ N⁴ exp(4(i+l)/N). Summing the geometric series in i,l gives a factor (1−exp(4/N)/7)⁻² < 2. Counting the other tail as well gives a uniform bound

    128·10²⁵ N⁴ / 7ᴺ < ε = 10⁻⁷

for the interpolation error and each indicated derivative in unit coordinates.

The checker converts the tensor nodal values to Bernstein coefficients by inverting the one-dimensional collocation matrix with 320-bit Arb balls. For F₁, F₂ and any F₃ tile without a nonzero primitive corner it proves P − ε positive. At a nonzero primitive corner, det M and its first derivatives vanish. Indeed the adjugate is proportional to AAᵀ by symmetry and the kernel equations. The six slope equations force AᵀM′A = 0 for coordinates equal to π/2. At zero or π the corresponding derivatives vanish by reflection and periodicity. Multiplication by r preserves the zeros.

Orient each such tile so the corner is at (0,0). There is at most one. Taylor's formula applied to F₃ − P and the second derivative error bound give

    F₃(u,v) ≥ P(u,v) − P(0,0) − uPᵤ(0,0) − vPᵥ(0,0) − ε(u²+v²).

Here (u+v)²/2 ≤ u²+v². The checker subtracts these terms in Bernstein coordinates. For degree n = N−1, the coefficients of u and u² in position i are i/n and i(i−1)/(n(n−1)). The resulting exact lower polynomial has zero value and gradient at the corner.

Subdivide by halving both coordinates as needed. Away from the distinguished corner every lower Bernstein coefficient must be positive. On the subtile containing it the checker instead proves a positive definite Hessian throughout. It takes lower bounds for both pure second derivatives from Bernstein second differences and an absolute upper bound for the mixed derivative from mixed differences. A common factor n is removed from the Hessian entries. The two diagonal lower bounds are positive and their product exceeds the squared mixed bound. Integrating along rays from the corner proves strict positivity except at the corner itself.

All [63 tiles pass](results/planes.txt) with 582 terminal subtiles counted over the three minors. The first two leading minors are positive and the third nonnegative for every real q ≠ 0 in the tested domain. The Schur complement of the leading 2 × 2 block proves positive semidefiniteness. The origin cancels by composition, completing the proof.

## 4. An obstruction at arbitrary periods

The same weights give a quantitative test even if the mixed difference does **not** vanish. Write U(q) for the unnormalized three-component Fourier amplitude, N₀ = 64b for the number of grid sites and

    P_out = (1/N₀) ∑ ‖U(q)‖₂²,

where the sum is over characters with **all three** coordinates outside (π/2)ℤ. Parseval identifies this with the sum over the three indicators of their squared Euclidean distances to the space of functions killed by the third mixed difference.

For arbitrary real frequencies drop the entire positive semidefinite reciprocal contribution to M. The checker takes each real-space orbit coefficient after combining the direct electrostatic, Buckingham, self and comparison terms, and bounds the cosine average by one in absolute value. Including 10⁻⁶⁰ per entry for the omitted direct tail, every absolute row sum is below 925 eV. Thus M ⪰ −925 I everywhere away from zero. Use the sharper positive semidefinite comparison on the three planes and the reference kernels at all nonzero primitive modes. For D > 0 the finite Fourier expression now gives

    ΔE > (0.173/12) D − (925/2) P_out    in eV.

In particular, every nontranslate of energy at most the reference would have D > 0 and **P_out > (0.173/5550) D**. The condition D > 0 follows since D = 0 forces all indicators to be four-periodic, already covered by Section 1. The constant in the obstruction comes from absolute sums and is unlikely to be sharp.

## 5. Reproduction and scope

Use Python 3.12 with assertions enabled and python-flint 0.9.0. The first two commands after setup are the proof calculations. The third uses NumPy 2.3.5 and a [separate Ewald implementation](scripts/ewald2.py) at splitting parameter 0.73. It reconstructs the corrections and [checks 1,682 samples](results/planes_check.txt) on the planes. An additional test covers all 2,239 nonzero modes of a 4 × 20 × 28 cell, retaining both signs. At the 63 primitive modes the smallest eigenvalue had magnitude below 10⁻⁹ eV. Elsewhere every eigenvalue exceeded 0.003 eV. These numerical checks share the candidate weights. Interval verification supplies the continuous bound.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
python3 -B scripts/local_packing.py | diff -u results/local_packing.txt -
python3 -B scripts/verify_planes.py results/planes.json | diff -u results/planes.txt -
python3 -B scripts/check_planes.py results/planes.json | diff -u results/planes_check.txt -
```

The [optional search](scripts/search_planes.py) also uses SciPy 1.17.0 and Clarabel 0.11.1. It iteratively adds sampled frequencies with small residual eigenvalues. A fresh fit locally reproduced the archived weights after four fits, ending at 424 sampled cones. Other builds may differ. No solver status enters the proof.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1
d=$(mktemp -d)
python3 -B scripts/search_planes.py "$d/planes.json"
python3 -B scripts/verify_planes.py "$d/planes.json"
```

At (π/4,π/4,3π/4) the interval calculation finds the Ti–Ti diagonal of M strictly between −0.154 and −0.153 eV. The separate Ewald sum gives −0.153306 eV. These weights fail there even though the earlier line certificate covers that frequency. Neither test supplies a lower-energy placement. The two certificates use different short-range weights, so one cannot mix their frequency domains within a placement simply by checking their union. Unrestricted three-dimensional periods and global continuous stability remain open. Independent mathematical and physical review is needed.
