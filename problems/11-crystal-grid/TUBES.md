# Unrestricted placements with one unbounded period

[Research log](README.md) · [Model](MANUSCRIPT.md#2-model) · [Weights](results/tubes.json) · [Interval checker](scripts/verify_tubes.py) · [Output](results/tubes.txt)

**Computational theorem for review · 28 December 2026.** Use the stated SrTiO₃ energy, composition, grid spacing and exclusions. On **every 8 × 8 × 4r grid, integer r ≥ 2**, all nontranslates of the reference cost **more than 0.043 eV per cell**. The cell has 4r formula units. Sr, Ti and O can all change positions at once. There is no matching assumption, point symmetry, or bound on the number of displaced ions.

In grid units the argument works for any finite-index period lattice Γ in 4ℤ³ containing 8e₁ and 8e₂, up to permutation of axes. Such a lattice can include an oblique third generator. Set b = [4ℤ³ : Γ]. Let D count, over all occupied sites in one cell, the shifts by ±4 along each axis that fail to reach the same species. Count six shifts with multiplicity, even if two endpoints are equal modulo Γ. We prove

- if D > 0, then ΔE > (0.043/12) D eV,
- if D = 0, every nontranslate has ΔE > 0.05 b eV.

The argument also gives a test for individual placements on **any** commensurate period lattice. It does not settle every three-dimensional placement.

## A necessary pattern for a competing placement

Let Tₐ shift an indicator by eight grid steps along axis a. Even without any restriction on the three period lengths, the two bounds above hold whenever, for each species indicator u,

    (T₁ − I)(T₂ − I)u = (T₁ − I)(T₃ − I)u = (T₂ − I)(T₃ − I)u = 0.

Indeed a nonzero Fourier coefficient must have at most one coordinate outside (π/4)ℤ. The matrix tests below apply after permuting axes separately for each frequency. The short-range inequalities use the same cubic weights in every orientation. Thus a nontranslate with energy no higher than the reference would have to violate at least one mixed difference equation. A violation alone says nothing about the sign of the energy change.

For example, let each primitive repeat count be 2m with integer m ≥ 2 and index primitive cells by p modulo 2m in each coordinate. Exchange the Sr and Ti within every cell satisfying either of the following disjoint conditions.

- p has parity (0,0,0) and p₁ = 0.
- p has parity (1,0,0) and p₂ = 0.

In every cell with p₃ = 0 move the oxygen at 4p + (0,2,2) one grid step along the second axis. These changes preserve all exclusions. An unshifted oxygen has squared grid distance at least four from either cation sublattice, a shifted oxygen at least five. The shifted oxygens remain at least four steps apart. An unshifted oxygen of another type is at squared distance at least five from a shifted one, and an unshifted oxygen of the same type is at least three steps away. Each summand of each indicator is eight-periodic along at least two axes, so the test holds. The placement as a whole has no eight-step period along any axis. Its axial periods can grow simultaneously in all three directions.

## 1. From placements to a matrix inequality

Index the species by O, Sr, Ti and put Z = (−2,2,4). For each displacement d with sorted nonnegative components, let S(d) be its orbit under signed coordinate permutations in ℤ³. Let Xᵢⱼ(d) count ordered pairs per cell at those displacements, including **every lift** in S(d). Write Yᵢⱼ(d) = Xᵢⱼ(d)/|S(d)|. Then Y is symmetric, with entries between zero and the smaller of the two populations. Define

    F_d(q) = average of cos(q·x) over x in S(d).

For a collection of real symmetric matrices V(d), put V(q) = ∑ F_d(q) V(d). Its energy is ½ ∑ Vᵢⱼ(d) Yᵢⱼ(d) with both species indices summed. Equivalently it is

    (1 / (2N)) ∑_q U(q)* V(q) U(q),

where N = 64b is the number of grid sites, U is the vector of unnormalized Fourier transforms of the three indicator functions, and q runs over characters of ℤ³/Γ in angular units. This follows by finite Fourier inversion. It requires no symmetry of the indicators or of Γ. The same Fourier expression with the model symbol H below gives the model energy up to a placement-independent constant.

When Γ contains the two transverse periods, every character satisfies q₁, q₂ ∈ (π/4)ℤ. Sign symmetry and interchange of the first two axes reduce the matrix test to

    q = (iπ/4, jπ/4, θ),    0 ≤ i ≤ j ≤ 4,    0 ≤ θ ≤ π.

Only q with each component a multiple of π/2 occur in the reference. Call these the primitive frequencies. At them U_ref = b A where

    s_l = cos(2q_l),    f = s₁s₂s₃,    A = (f(s₁+s₂+s₃), 1, f).

At q = 0 the populations fix U for all placements. Consequently the following two facts suffice to prove ΔE ≥ ΔE_V.

1. H(q) − V(q) is positive semidefinite on all 15 lines except the origin.
2. At each nonzero primitive frequency, (H(q) − V(q)) A = 0.

The origin cancels in the difference. At all other modes the reference has zero residual energy and every placement has nonnegative residual energy.

## 2. What the short-range weights imply

The certificate uses all 84 classes 0 ≤ d₁ ≤ d₂ ≤ d₃ ≤ 6. The six entries of each V(d) follow the order OO, O–Sr, O–Ti, Sr–Sr, Sr–Ti, Ti–Ti. Let P be the left side of the [packing inequality](LOCAL_PACKING.md). It is at most 6b, attained by the reference. Its local counting proof applies to lifted counts. Equivalently repeat the placement in a rectangular sublattice of Γ with every side at least eight, apply the packing lemma and divide by the replication index.

Let B(d) have energy P. Thus for each coefficient of X in P, multiply by |S(d)| and by two for like species, or by |S(d)| alone for unlike species. Writing λ for the nonnegative number stored as `packing`, the checker tests W = V + (λ/2)B. The factor ½ follows the search normalization. Then ΔE_V ≥ ΔE_W.

For allowed nonzero displacements the reference counts Y are determined by d modulo four. Any odd coordinate gives zero. Otherwise let l be the number of coordinates equal to two modulo four.

| l | OO | O–Sr | O–Ti | Sr–Sr | Sr–Ti | Ti–Ti |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 3b | 0 | 0 | b | 0 | b |
| 1 | 0 | 0 | b | 0 | 0 | 0 |
| 2 | 2b | b | 0 | 0 | 0 | 0 |
| 3 | 0 | 0 | 0 | 0 | b | 0 |

The checker proves W positive on zero entries, negative on entries attaining their population cap, and exactly zero on the intermediate 2b entries. Fixed counts at zero displacement or excluded distances have no effect. Every term in ΔE_W is therefore nonnegative. At d = (0,0,4) the three diagonal weights are below −0.043. The factor ½ for like pairs and the six shifts give the bound for D > 0.

If D = 0, each residue modulo four is full or empty for each species. Translate Sr to 000. A nontranslate has either Ti outside 222 or an oxygen outside the three residues of type 022. For these two species pairs with Sr the checker groups all allowed W entries by the signed-permutation orbit of their residue modulo four. The contribution per single residue equals the sum in its group divided by the size of that residue orbit, by symmetry. For every possible off-support residue the result exceeds 0.05. A full misplaced residue contributes b times this amount since unlike pairs have no factor ½. This gives the second bound.

For D > 0, at least two residues of a species are partially filled, by divisibility of its population by b. On a rectangular grid with side lengths 4n₁, 4n₂, 4n₃ and each nᵢ ≥ 2, each partial residue lives on an n₁ × n₂ × n₃ torus. If all three directions have a mixed line, each contributes at least two failed directed shifts. If k directions have no mixed line, invariance repeats the mixed lines in every remaining direction at least 2ᵏ times. Thus each partial residue contributes at least six, and D ≥ 12. In particular the same uniform 0.043 eV gap holds on every such rectangular grid for placements satisfying the three mixed difference equations above. For general Γ a partial residue has at least two failed shifts because the four-step shifts generate 4ℤ³/Γ and a mixed cycle contributes at least two.

## 3. Reducing the Coulomb symbol to one variable

Take h = 0.975 Å, K = 14.399645351950543 and t = cos θ. The matrix H is the sum of a Buckingham part and C(q) ZZᵀ. For each Buckingham pair the first part is the finite sum of |S(d)| F_d(q) times the pair potential at h|d| for 1 ≤ |d|² ≤ 105. This includes all periodic images. For q ≠ 0 the scalar C in units K/h is

    ∑_{n≠0} erfc(β|n|) cos(n·q) / |n|
    + 4π ∑_m exp(−|q+2πm|²/(4β²)) / |q+2πm|²
    + (1.053 − 2β)/√π .

Here n,m range over ℤ³ and β is the dimensionless Ewald parameter. The direct term follows by Fourier inversion of the screened pair sum. For the reciprocal term, group physical wave vectors by h times the wave vector modulo 2π. Every lift has the same grid amplitudes. The volume Nh³ yields the normalization in Section 1. The 1.053 term is a convenient shift of the self energy, constant by injectivity and composition. The conducting zero mode is omitted. The q = 0 charge amplitude vanishes.

Fix the transverse indices and denote C by C(t). For each transverse lift set ρ = |(iπ/4,jπ/4)+2πm| with m ∈ ℤ². Then

    C(t) − C(0) = (2πK/h) ∑_{ρ>0} (tanh ρ / ρ) · xt/(1−xt)
                   + 1_{i=j=0} (2πK/h) · t/(1−t),      x = sech ρ.

Here C(0) means θ = π/2. To derive the identity, subtract the Ewald values at θ and π/2 and send β to infinity. The Ewald expression is independent of β by Gaussian Poisson summation, or by differentiating both absolutely convergent sums and cancelling the self term. The direct difference tends to zero. In the reciprocal difference first pair opposite axial lift indices. Taylor expansion along the axial coordinate cancels the first derivatives. For large |m| in three dimensions the paired difference is O(|m|⁻⁴) uniformly in β, since the second derivatives of exp(−|u|²/(4β²))/|u|² are bounded by a constant times |u|⁻⁴. This follows by bounding (1+s+s²) exp(−s) on s ≥ 0. The zero axial lift has zero first derivative at axial coordinate zero, so the same estimate applies. Dominated convergence permits the limit and grouping by transverse lift. For ρ > 0 use

    ∑_{l∈ℤ} 1/(ρ²+(θ+2πl)²) = sinh ρ / (2ρ(cosh ρ−t)).

Indeed the Fourier coefficients of this periodic sum are exp(−ρ|n|)/(2ρ), whose geometric series gives the right side. Taking the limit for ρ = 0 away from the pole and subtracting the value at t = 0 yields the formula.

## 4. A lower polynomial exact at the reference

Keep the pole term exactly. For 0 < x < 1 write xt/(1−xt) as its powers 1 through 25 plus (xt)²⁶/(1−xt). Replace the final reciprocal by

    p_x(t) = [1−2x² + (x−2x³)t + x²t² + x³t³] / (1−x²)².

The discarded difference of reciprocals is x⁴(1−t²)² / ((1−x²)²(1−xt)), nonnegative throughout [−1,1]. The multiplier (xt)²⁶ is nonnegative. This lower bound agrees at t = −1, 0, 1 and has the exact derivative at zero. Multiplication by ZZᵀ preserves the matrix inequality. All primitive frequencies are therefore exact. Orbit averages for the other terms are polynomials using cos(nθ) = Tₙ(t).

The checker uses 320-bit Arb balls. At t = 0 it sums the displayed Ewald formula with β = 0.55 over cubes of radii 25 and 4. For a direct shell of maximum norm m ≥ 26 use (24m²+2) exp(−0.55²m²)/m. For a reciprocal shell m ≥ 5 put u = 2π(m−½) and use (24m²+2) 4π exp(−u²/1.21)/u². Both sums together after scaling are below 10⁻⁶⁵, by doubling the first terms since successive ratios are below ½. For the polynomial coefficients use transverse lifts up to maximum norm 30. On shell m ≥ 31 there are 8m terms, ρ ≥ 2π(m−½), x ≤ 2 exp(−ρ). Every coefficient of the replacement for xt/(1−xt) has magnitude at most 4x there. Twice the first shell bound 8m · (2πK/h) · 8 exp(−ρ)/ρ is below 10⁻⁶⁵. The checker encloses the **full coefficients** with these errors. This preserves the exact interpolation identities for the underlying functions.

## 5. Enforcing exact zeros and checking the intervals

Write M for the lower matrix from Section 4 minus V. Rounded weights alone would spoil the zeros. The stored decimal data specify starting weights and 33 entries to correct. There are nine nonzero primitive triples up to cubic symmetry, giving 27 linear equations M A = 0. For the six triples containing π/2, put that coordinate last and impose AᵀM′(0)A = 0, with A held constant. At the anchors the exact values and these derivatives agree with the cubic symbol, so all orientations follow. Interval linear solution encloses the exact correction, smaller than 10⁻⁵ per entry. All weight tests use the corrected values.

The first two leading minors must be positive and the determinant nonnegative. On the pole line form (1−t)M. Its second and third leading minors contain factors (1−t) and (1−t)² respectively by the rank-one pole. Divide them out. On every line with i,j both even remove determinant factors t²(1+t) and also (1−t) except on the pole line. The factors at ±1 follow from the primitive kernel equations. The double zero at zero follows since the adjugate of a symmetric 3 × 3 matrix annihilating A is proportional to AAᵀ, possibly zero. Hence the derivative of the determinant vanishes. These algebraic identities justify the divisions independently of the interval remainders.

All remaining polynomials have strictly positive Bernstein coefficients after subdivision into [67 intervals in total](results/tubes.txt), counting each minor separately. On each interval, after rescaling to [0,1], power coefficients aₖ of degree n give Bernstein coefficients ∑_{k≤j} aₖ binom(j,k)/binom(n,k). Positivity proves the minor tests including the endpoints, except for the excluded origin. This establishes both Fourier claims in Section 1.

## Reproduction and checks

Use Python 3.12 with python-flint 0.9.0 and assertions enabled. The packing enumeration and interval replay are the proof calculations. The final comparison uses NumPy 2.3.5 and a separate unfolded Ewald sum at β = 0.71. It tests 494 points including 44 anchors. It shares the model and the polynomial evaluator.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
python3 scripts/local_packing.py | diff -u results/local_packing.txt -
python3 scripts/verify_tubes.py results/tubes.json | diff -u results/tubes.txt -
python3 scripts/check_tubes.py | diff -u results/tubes_check.txt -
```

Optional [multiplier search](scripts/search_tubes.py) uses NumPy 2.3.5, SciPy 1.17.0 and Clarabel 0.11.1. The 653 sampled constraints suggest weights. The proof uses the continuous interval replay regardless of solver status. A fresh fit reproduced the archived weights locally. Other builds can differ.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1
d=$(mktemp -d)
python3 scripts/search_tubes.py "$d/weights.json"
python3 scripts/verify_tubes.py "$d/weights.json"
```

The present weights were chosen for these transverse frequencies. Exploratory sampling found negative residual eigenvalues for additional transverse frequencies. This defeats direct use of the same comparison there and gives no lower-energy placement. Independent review of the Fourier reduction, normalization and interval code remains needed.

## 6. Independent numerical test and a limitation

A [second implementation](scripts/ewald2.py) reconstructs the 33 corrections by direct Ewald summation and differentiation at β = 0.73. It uses the archived weights and NumPy, with no imports from the interval checker. The [test](results/ewald2.txt) covers 17 nonzero primitive samples and 957 other frequencies. It also tests a frequency outside the 15 lines. At (0, π/3, 2π/3) the Ti–Ti diagonal of H−V is approximately −0.217183 eV. This indicates that these weights cannot be applied unchanged to all frequencies. Failure of this sufficient condition supplies no lower-energy placement. The finite floating-point samples are separate from the interval proof.

```bash
OPENBLAS_NUM_THREADS=1 python3 -B scripts/ewald2.py | diff -u results/ewald2.txt -
```
