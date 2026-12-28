# Five frequency planes and a bound on the remaining modes

[Research log](README.md) · [Model](MANUSCRIPT.md#2-model) · [Weights](results/slabs.json) · [Five-plane replay](results/slabs.txt) · [Full-cube replay](results/leakage.txt)

**Computational theorem for review · 28 December 2026 UTC.** On every **8 × 4m × 4n grid** with integers m,n ≥ 2, each feasible nontranslate of the reference costs **more than 0.00368 eV per cell**. All three species may change positions simultaneously. Two periods can grow independently and no axis needs a primitive period. The proof covers a larger frequency domain than either the [three-plane](PLANES.md) or [line](TUBES.md) test. Keep the stronger gap estimates of those tests wherever applicable.

## 1. Statement for general periods

Use the exact [rigid-ion model](MANUSCRIPT.md#2-model) including the exclusions, grid spacing, composition, Buckingham cutoff and conducting Ewald convention. For a finite-index period lattice Γ ⊆ 4ℤ³ let b = [4ℤ³ : Γ] and N₀ = 64b. Count D failed same-species shifts by four in the six signed directions over all occupied sites, counting repeated endpoints with multiplicity. Let Tⱼ denote an **eight**-step shift in direction j.

Suppose each species indicator u satisfies

    (T₁ − I)(T₂ − I)(T₃ − I)u = 0.

This always holds if Γ contains any one of 8e₁, 8e₂, 8e₃, also for oblique remaining periods. For D > 0 the cell energy difference satisfies ΔE > (0.00368/12) D eV. For D = 0 every nontranslate costs more than 0.08 b eV.

More generally write U(q) for the vector of unnormalized Fourier amplitudes of O, Sr and Ti. For k = 4,8 define

    Pₖ = (1/N₀) ∑ ‖U(q)‖₂²,

summing over characters with **all three** coordinates outside (2π/k)ℤ. We prove for **arbitrary** Γ and every feasible placement with D > 0, in eV,

    ΔE > max{(0.00368/12) D − P₈/2, (0.173/12) D − 5 P₄}.

Consequently any nontranslate of energy no higher than the reference would have to satisfy both

    P₈ > (0.00368/6) D,       P₄ > (0.173/60) D.

The second condition increases the earlier necessary lower bound on P₄ by a factor of 92.5. These are tests on competitors. Neither condition guarantees a lower-energy placement.

Fourier inversion identifies the mixed difference hypothesis with P₈ = 0. It includes both earlier frequency domains, since a multiple of π/2 is also a multiple of π/4, and each earlier line has two coordinates in (π/4)ℤ. The new test requires only one such coordinate, which can vary between modes. For example, in a cubic array with 2L primitive repeats per axis, L ≥ 2, exchange Sr and Ti within every primitive cell of index p with p₁ even and p₂ = p₃ = 0. The changed indicators are repeated after eight steps along axis one. They have a nonzero third mixed difference for four-step shifts and a nonzero second mixed difference for eight-step shifts in axes two and three. Thus both earlier tests miss this assignment. One may also move the oxygen at 4p + (0,2,2) one step along axis two in each cell with p₁ = 0. This change repeats in the other two directions, so the new hypothesis still holds. The shifted oxygens are at squared distance at least five from cations and from oxygens of the other types, and at least three grid steps from oxygens of their own type.

## 2. A second packing inequality

For sorted d write Xᵢⱼ(d) for the number of ordered pairs in the cell from species i to species j at any signed permutation of d, counting all lifts. Use a string such as 002 for (0,0,2). Unlike pairs below appear in one orientation. We claim

    X_OTi(002) + X_OTi(222)/8
        − X_TiTi(004)/2 − 5 X_TiTi(022)/4 − X_TiTi(224)/8 ≤ 3b.

For each oxygen count t titanium neighbors at axial offsets A of type 002 and c at corner offsets C of type 222. Then

    t + c/8 ≤ 1 + binom(t,2) + tc/8.

For t = 0 use c ≤ 8. For t ≥ 1 use t ≤ 1 + binom(t,2) and c ≤ tc. Sum over oxygens. An unordered pair of Ti has at most the following numbers of common oxygen centers for the two products on the right.

| Ti pair type | Both axial | One axial and one corner |
|---|---:|---:|
| 004 | 1 | 0 |
| 022 | 2 | 4 |
| 224 | 0 | 2 |

To get the first column count representations of a fixed oriented difference as a−a′, a,a′ ∈ A. For the second count a−c and c−a with a ∈ A and c ∈ C. The [integer enumeration](scripts/check_slabs.py) checks every difference. Dividing by two converts the sum over ordered Ti pairs to a sum over unordered pairs. These counts apply on the infinite lift, or by replicating into a rectangular period of sides greater than eight and dividing by the replication index. In the reference each oxygen has t = 2 and c = 0, each axial four-step Ti pair has its oxygen midpoint, and the other two Ti pair classes are absent. This proves equality there.

## 3. Five planes

Use the notation of [the Fourier reduction](TUBES.md#1-from-placements-to-a-matrix-inequality). H is the full Ewald and Buckingham symbol, V is a short-range comparison and M = H − V. For real-space weights the energy is one half of the sum of the entries times X divided by the signed orbit size, summing both species indices. The [checker](scripts/verify_slabs.py) corrects the 33 stored entries by the [primitive kernel and slope equations](TUBES.md#5-enforcing-exact-zeros-and-checking-the-intervals), each by less than 10⁻⁸. The exact equations ensure zero residual energy at the nonzero primitive modes of the reference. The origin cancels by composition.

For the **real-space** sign check add the left side of the new inequality times half the nonnegative stored multiplier `corner` to the comparison energy. This changes its five matrix entries, in displayed order, by the multiplier times 3, 1/2, −3, −15, −3. For instance orbit 022 has size twelve and coefficient −5/4 for a like pair, giving −15. Also use [the Ti-centered packing bound](LOCAL_PACKING.md) with the same normalization as before. Since both added expressions are maximized at the reference, the comparison energy difference dominates the adjusted one.

The [sign and folded-residue tests](PLANES.md#short-range-inequalities) now give the four-step coefficient 0.00368 and the complete-residue coefficient 0.08. In detail, all unfixed terms in the adjusted difference are nonnegative. The three diagonal 004 coefficients are below −0.00368. Their contribution is greater than (0.00368/12) D if D > 0, from six offsets and a factor of one half. For D = 0 each occupied residue modulo four is full. With Sr translated to 000, a Ti residue outside 222 contributes more than 0.08 b through Sr–Ti. Otherwise Ti excludes oxygen type 122, and every remaining allowed off-support oxygen residue contributes more than 0.08 b through Sr–O. Such a four-periodic placement has no modes outside the tested planes.

The **Fourier** check uses V before either packing adjustment. For q ≠ 0 with at least one coordinate in (π/4)ℤ, signed permutations reduce to q = (iπ/4,x,y), i = 0,…,4 and 0 ≤ x ≤ y ≤ π. Repeat [the two-variable interpolation argument](PLANES.md#2-analytic-functions-to-certify) for the three leading minors times qᵀq. Its analytic bounds are uniform in the real fixed angle. Only even i admit a primitive corner. At these corners the exact kernel and slope equations preserve the double zeros. At odd i all three functions must be strictly positive. The checker verifies [105 initial tiles and 777 terminal subtiles](results/slabs.txt) counted across the minors. This proves M positive semidefinite on all five planes away from the origin.

On an 8 × 4m × 4n grid with D > 0 there are at least two partially occupied species-residue classes by divisibility. In each, a mixed axis line contributes at least two failed shifts. If k directions have no mixed lines, the mixed lines in every other direction repeat at least 2ᵏ times. Hence each partial class contributes at least six failures. Thus D ≥ 12 and the rectangular result follows.

## 4. Controlling the remaining frequencies

The [full-cube checker](scripts/verify_leakage.py) proves M ≻ −τI for all real q ≠ 0, with τ = 1 eV for these weights and τ = 10 eV for the [three-plane weights](results/planes.json). Each bound uses its own comparison throughout. Finite Fourier inversion multiplies the sum of residual quadratic forms by 1/(2N₀). Using the sharper zero lower bound on the corresponding tested planes gives the two inequalities of Section 1.

Here are the details of the three-variable check. Restrict to [0,π]³ and write r = qᵀq. Use the dimensionless Ewald splitting parameter 0.55 and set

    E = (4πK/h) exp(−r/1.21),      Z = (−2,2,4).

Drop all noncentral reciprocal terms, which are positive semidefinite. The remaining M + τI equals G + E ZZᵀ/r where G includes the direct electrostatic sum, constant self shift, Buckingham terms, −V and τI. Divide each axis into eight equal intervals. Outside the first cube at the origin prove positivity of

    F = r G + E ZZᵀ.

On that first cube replace the multiplier r of G by R = 3(π/8)². Dividing the resulting positive matrix by R gives a lower bound since 0 < r ≤ R.

Truncate the direct electrostatic sum through maximum index ten. The omitted absolute entry error before multiplying by r or R is below 10⁻⁹. Indeed double the first omitted shell bound at m = 11,

    (24m²+2)·15·16 exp(−0.3025m²)/m,

as subsequent ratios are below 1/2. This cube includes every Buckingham and comparison displacement.

Use tensor interpolation at N = 13 Chebyshev roots per interval. For the error along **one coordinate at a time**, hold the others real and continue that coordinate to the Bernstein ellipse of parameter 10. The complex coordinate differs from its midpoint by at most π(10+1/10)/32 < 1. Thus |r| < 50 and |E| < 1200. For the truncated G each entry's absolute orbit coefficients times exp(max d) sum to less than 7000 by direct interval checking. This bounds the single complex cosine factor. Each truncated F entry is bounded by 400000 on these one-variable ellipses.

The degree-k Chebyshev coefficients along any one axis therefore have magnitude at most 2·400000·10⁻ᵏ. Aliasing the tail to lower modes at the N roots bounds the one-dimensional error by 4·400000·10⁻ᴺ/0.9. The interpolation operator has uniform norm at most 2N, since the discrete cosine formula for each coefficient has absolute weights summing to at most two. Telescoping the three interpolations multiplies the error bound by at most 1+2N+(2N)². Including 50 times the omitted direct bound gives error below 0.001 per entry, hence below 0.003 in spectral norm.

To form the tensor Bernstein coefficients, the code transforms cos(kx), x² cos(kx) and exp(−x²/1.21) separately by nodal evaluation and inversion of the one-dimensional Bernstein collocation matrix. Products of the transforms give exactly the desired tensor interpolant by separability. The three placements of the squared coordinate account for r. On the first cube only the constant R is needed in its place. Each 3 × 3 control matrix after subtracting 0.003 I must have all three leading minors positive. If necessary bisect all coordinates and transform the coefficients to the eight children. This is an exact polynomial subdivision, so the original error allowance suffices throughout. The [replay](results/leakage.txt) covers 120 initial tiles by coordinate permutation, ending at 141 tiles for τ = 1 and 120 for τ = 10.

**Limit.** At q = (2π/5,2π/5,2π/5) the new residual has Rayleigh quotient strictly between −0.92 and −0.90 eV on (−1,2,1). This check restores all reciprocal terms through maximum index two, with the remaining tail bounded as in [the previous proof](PLANES.md#2-analytic-functions-to-certify). The 10⁻⁸ allowance includes the direct tail and reciprocal tail in the quotient. This rules out extending the same positive semidefinite comparison to all frequencies. It gives no placement of lower energy.

## 5. Reproduction

Use Python 3.12 with assertions and python-flint 0.9.0. The two packing counts, five-plane check and full-cube check are the new proof calculations. Recheck the old planes as well for the bound involving P₄. The last command additionally uses NumPy 2.3.5 and the [separate Ewald implementation](scripts/ewald2.py) at splitting parameter 0.73. It checks all [12,478 nonzero frequencies](results/slabs_check.txt) of two cells, including the negative residual outside the planes.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
python3 -B scripts/local_packing.py | diff -u results/local_packing.txt -
python3 -B scripts/check_slabs.py
python3 -B scripts/verify_slabs.py results/slabs.json | diff -u results/slabs.txt -
python3 -B scripts/verify_planes.py results/planes.json | diff -u results/planes.txt -
python3 -B scripts/verify_leakage.py results/slabs.json results/planes.json | diff -u results/leakage.txt -
python3 -B scripts/check_slabs.py results/slabs.json | diff -u results/slabs_check.txt -
```

The optional search uses SciPy 1.17.0 and Clarabel 0.11.1. The [705 sampled frequencies](results/slabs_nodes.txt) are in units π/1536. The sample began with a uniform grid and was refined near low eigenvalues, including axial points. A fresh solve at the archived nodes reproduced the weights locally. Other solver builds can differ. The proof is independent of the fit status.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1
d=$(mktemp -d)
python3 -B scripts/search_slabs.py results/slabs_nodes.txt "$d/weights.json"
python3 -B scripts/verify_slabs.py "$d/weights.json"
```

These internal proof calculations need independent mathematical and physical review. The unrestricted global minimum at arbitrary three-dimensional periods remains open.
