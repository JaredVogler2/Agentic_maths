# The exact cost per exchange and a boundary penalty

[Problem](README.md) · [Model and first bounds](ANTISITES.md) · [Independent numerical check](scripts/sharp_exchange.cjs) · [Output](results/sharp_exchange.txt)

**Proposed theorem · 27 December 2026.** Assume precisely the frozen oxygen and fixed cation sites of [the exchange problem](ANTISITES.md). Take any commensurate period of index b, including oblique cells. Exchange k Sr/Ti pairs with no pairing constraint. Label each cation site by whether its species has changed. Write B for the number of unordered nearest cation edges with different labels, counting images separately modulo simultaneous period translations. Then

    E − E_ref ≥ C k + D B,
    35.110124948144 < C < 35.110124948145 eV,
    D > 0.09 eV.

Here C is the exact cost per pair of reversing the whole cation array. For every fixed period, complete reversal attains the minimum cost per pair among nonempty exchanges, and is the unique minimizer of this ratio. The estimate on D is only a lower bound. This settles the coefficient question in [the earlier calculation](ANTISITES.md) under its hypotheses. It does not allow cation interstitials or moving oxygen.

## The field that cancels

Use the primitive side a = 3.9 Å as unit of length in the proof. The cation lattice is

    Λ = ℤ³ ∪ (ℤ³ + (1/2,1/2,1/2)).

Let Γ ⊂ ℤ³ be the period lattice in these units, of index b. On Λ/Γ put χ(x) = exp(2πi x₁), equal to +1 on Sr reference sites and −1 on Ti reference sites. Let f indicate the 2k changed sites. The charge increment δ = 2χf has sum zero and squared norm 8k. Use δ* = 2χ for full reversal.

By polarization in [the original argument](ANTISITES.md), E − E_ref = kL + Q(δ), with L the primitive linear cost and Q the neutral quadratic Ewald energy. Set C = L + Q(δ*)/b. Thus

    E − E_ref − kC = Q(δ) − (k/b) Q(δ*).

In particular the one-site contributions cancel. For full reversal the cation–cation term is invariant under translation through (1/2,1/2,1/2) with the same zero-mean periodic Green function. Equivalently Q(δ*)/b = 4K(g₀ − g₁) cancels the cation part of L in the earlier expansion. The precise value of C is evaluated below.

## A Gaussian inequality on the cation lattice

For t > 0 and real ξ in three dimensions put

    Θ_t(ξ) = ∑_{x ∈ Λ} exp(−t|x|²) cos(2π ξ·x),
    P(ξ) = ∏ᵢ cos(π ξᵢ),     J = (1,0,0).

We show Θ_t(ξ) ≥ Θ_t(J) for every t, with the following extra margin for t ≥ 3.

    Θ_t(ξ) − Θ_t(J) ≥ (8 exp(−3t/4) − 15 exp(−t)) (1 + P(ξ)).

For t ≥ 3 the factor multiplying 1 + P is strictly positive.

### Large t

Set q = exp(−t) ≤ exp(−3) < 1/20. All half-integer sites have cosine −1 at J. Keeping their eight shortest vectors and dropping all other nonnegative differences gives at least 8 q^(3/4) (1 + P). The integer contribution is ∏ᵢ A(ξᵢ) − A(0)³, where

    A(u) = 1 + 2∑_{n ≥ 1} q^(n²) cos(2πnu).

By |sin(nv)| ≤ n|sin v|,

    0 ≤ A(0) − A(u) ≤ 4 sin²(πu) ∑_{n ≥ 1} n² q^(n²).

Telescope the product using |A(u)| ≤ A(0). By the arithmetic–geometric mean inequality on the squared cosines,

    ∑ᵢ sin²(πξᵢ) ≤ 3(1 − |P|^(2/3)) ≤ 3(1 + P).

Since A(0) ≤ 21/19 and n² ≥ 1+3(n−1) for positive integers n, the integer loss is at most

    12 (21/19)² (1+r)/(1−r)³ q (1 + P) < 15 q (1 + P)    if 1 + P > 0,

where r = 1/8000 bounds q³. When 1 + P = 0 the loss is zero. This proves the margin.

### Small t, 0 < t ≤ 3

Write ξ = m + u with m integral and |uᵢ| ≤ 1/2. The integer part of the lattice sum is unchanged when m varies, and its half-integer part is (−1)^(∑mᵢ) times a product of three nonnegative factors. For each coordinate v = uᵢ the factor is

    ∑_{n ∈ ℤ} exp(−t(n+1/2)²) cos(2π(n+1/2)v).

To see the sign, one-dimensional Poisson summation gives, up to a positive multiplier, ∑ₙ (−1)ⁿ exp(−c(n+v)²) with c = π²/t ≥ π²/3 > 3. By symmetry take 0 ≤ v ≤ 1/2. Pair n with −1−n for n ≥ 0 to obtain an alternating sum with magnitudes

    dₙ = exp(−c(n+v)²) [1 − exp(−c(2n+1)(1−2v))].

These vanish at v = 1/2. Otherwise dₙ₊₁/dₙ ≤ 3 exp(−c) < 1 by concavity of 1 − exp(−s) on s ≥ 0. Consequently Θ_t(ξ) ≥ Θ_t(J+u).

The dual lattice of Λ consists of integer triples of even coordinate sum. Poisson summation in three dimensions therefore gives

    Θ_t(J+u) = 2(π/t)^(3/2) ∑_{n of odd coordinate sum} exp(−c|n+u|²).

Group n by signed permutations. In each orbit the ratio of its sum at u to that at zero is exp(−c|u|²) times the permutation average of ∏ᵢ cosh(2c nᵢ uᵢ). At least one |nᵢ| is ≥ 1. Follow one such marked coordinate under uniform permutations and bound all other cosh factors by 1. The average is at least

    (1/3) ∑ᵢ cosh(2c uᵢ) ≥ cosh(2c s),     s = |u|/√3 ≤ 1/2,

by convexity of y ↦ cosh(2c√y) on y ≥ 0, immediate from its power series. For z > 0 the ratio log(cosh z)/z² is decreasing. Indeed 2 log(cosh z) − z tanh z starts at zero and has derivative (sinh z cosh z − z)/cosh² z ≥ 0. Hence

    log cosh(2c s) ≥ 4s² log cosh(c) ≥ 4s²(c − log 2) ≥ 3c s².

The last step uses c > 3 > 4 log 2. Each orbit ratio is at least one, as required.

## From Gaussians to the neutral Ewald convention

On Λ/Γ let T_t be convolution by the periodization of exp(−t|x|²), including its value at zero. For real neutral w the Ewald energy with zero mode omitted is

    Q(w) = K/(2a√π) ∫₀^∞ [⟨w,T_t w⟩ − ‖w‖²] dt/√t.

Indeed the integral above a split t₀ = (aα)² gives the real erfc sum without the coincident self term. Below the split, Poisson summation over Γ gives the reciprocal sum. The zero frequency vanishes by neutrality. For frequency p ∈ Γ* other than zero the Gaussian integral uses ∫₀^t₀ t^(−2) exp(−π²|p|²/t) dt = exp(−π²|p|²/t₀)/(π²|p|²). The subtraction over this interval gives −Kα‖w‖²/√π. Both pieces converge, including the nonzero self images.

The characters indexed by Γ*/Λ* diagonalize T_t with eigenvalues Θ_t(ξ). The full reversal is a pure J mode. Since ‖δ‖² = (k/b)‖δ*‖², the difference of the two quadratics uses exactly T_t − Θ_t(J)I on δ. This is positive semidefinite at every t. Above t = 3 the extra margin gives the operator lower bound

    T_t − Θ_t(J)I ≥ (8 exp(−3t/4) − 15 exp(−t)) (I + M),

where M averages over the eight neighbors at offsets (±1/2,±1/2,±1/2). Its Fourier multiplier is P. Neighbors have opposite χ, so

    ⟨δ,(I+M)δ⟩ = (1/16) ∑_{x,v} (δ(x)+δ(x+v))² = B/2.

Here x runs over Λ/Γ and v runs over the eight offsets. Each crossing edge contributes 4 in each orientation, even when several images share an endpoint residue. The offsets generate Λ because their differences include the coordinate vectors. Thus B > 0 whenever 0 < k < b. Integrating the large-t margin proves the claim with

    D = K/(4a) [(16/√3) erfc(3/2) − 15 erfc(√3)].

## Independent evaluation of the sharp cost

Return to grid steps for arguments of the primitive Coulomb kernel g and Ti–O minus Sr–O Buckingham orbit sum H from [the original calculation](ANTISITES.md). The cation–cation term cancels under full reversal, giving

    C = 12 K [g(200) − g(220)] + 3 [H(220) − H(200)].

To evaluate the Coulomb difference independently, expand the primitive periodic Green function in Fourier modes (m,n) of the last two coordinates. In units a = 1 a nonconstant transverse mode of radius ρ = √(m²+n²) solves the periodic one-dimensional equation

    (−d²/dx² + 4π²ρ²) G = 4π ∑_{j ∈ ℤ} δ_j.

Periodizing exp(−2πρ|x|)/ρ gives G, hence G(1/2) = 1/(ρ sinh(πρ)). The transverse constant mode cancels between the evaluation points. Restoring units yields the absolutely convergent expression

    g(200) − g(220) = (2/a) ∑_{m odd, n integral} 1/(ρ sinh(πρ)).

At maximum norm j ≥ 16 there are 8j possible sites and 1/sinh(πρ) ≤ 3 exp(−πρ) ≤ 3·20^(−j). The omitted sum before the factor 2/a is at most 24·20^(−16)/(1−1/20). All Buckingham offsets have coordinates of magnitude ≤ 10 in grid units. The cutoff is tested by integer comparison.

The [checker](scripts/sharp_exchange.cjs) uses outward rounding with 45 decimal places, the Bailey–Borwein–Plouffe series for π, integer square roots and positive exponential series followed by reciprocation. The alternating erf tail is bounded by the first omitted term or a larger enclosure. It also checks the scalar constants of the Gaussian comparison. The [result](results/sharp_exchange.txt) lies inside the [earlier Ewald interval](results/antisites.txt) for full reversal. Replay with Node.js 18 or later from this folder.

```bash
set -eo pipefail
node scripts/sharp_exchange.cjs | diff -u results/sharp_exchange.txt -
```

## Direct checks in two finite cells

The [cell test](scripts/exchange_cells.cjs) compares cation pair energies directly in two cells of index eight. Their generating vectors in primitive units are (2,0,0), (s,2,0), (0,s,2) for s = 0 and 1. The cation–oxygen contribution is exactly C k because it is linear in the substitutions, with each site in a given orbit equivalent. The remaining difference is therefore E − E_ref − C k. All 12,870 assignments in each cell were checked at two Ewald splittings, including the reference and full reversal. For partial reversals the smallest observed excess per boundary edge was [0.26565215 and 0.48642322 eV](results/exchange_cells.txt) respectively.

A [separate cubic check](scripts/exchange_cube.cjs) constructs the regularized Green matrix using numerical quadrature for erfc. It computes Q(δ) − k Q(δ*)/8 for each of the 12,869 nonempty configurations at two additional splittings. Every Sr site sees all eight Ti sites once in this cell. Hence B = 2k(8−k). The [minimum excess](results/exchange_cube.csv) for partial reversal was 8.500869 eV at k = 4, or about 0.265652 eV per boundary edge. Both finite checks use floating point. Only the analytic argument gives the result for arbitrary cells.

```bash
set -eo pipefail
node scripts/exchange_cells.cjs | diff -u results/exchange_cells.txt -
node scripts/exchange_cube.cjs | diff -u results/exchange_cube.csv -
```

The computations ran in V8 with in-memory bindings. A standalone Node replay and external assessment remain pending.

The Gaussian minimum is a translated face-centered cubic theta problem after Poisson summation. Related charge-ordering results and priority require separate comparison. The analytic argument and the numerical checks remain subject to review.
