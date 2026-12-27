# A harmonic lower bound at all wave vectors

[Manuscript](MANUSCRIPT.md) · [Fourier derivation](HESSIAN.md) · [Interval checker](scripts/all_waves.cjs) · [Box results](results/all_waves.csv)

**Theorem draft · 27 December 2026.** Use the rigid-ion model and fixed lattice constant of the [manuscript](MANUSCRIPT.md). Take a wave vector q in primitive reciprocal units, represented in [−1/2,1/2]³. Let H(q) be the Cartesian force-constant block in [the earlier derivation](HESSIAN.md), with no mass factors. In eV/Å²,

    H(q) ≻ ‖q‖∞² I     for every nonzero q.

At zero the only null vectors are the three translations. It follows that the ideal reference is a strict local minimum modulo translations **for every fixed finite-index period lattice in the primitive translation lattice**, with all species free to move continuously. This includes oblique period cells. The eigenvalue bound tends to zero with q. We make no claim of a positive size-independent spectral gap, a common displacement radius, stability under cell strain, or global minimality for continuous configurations.

## 1. Removing the nonsmooth term

Keep the real basis gauge, inversion symmetry and α = 2/a convention of [HESSIAN.md](HESSIAN.md). For h an integer triple, put

    z(h)ᵢ = zᵢ (−1)^(h·bᵢ),    s = h+q,    C = 4πK/a³.

The reciprocal contribution to J from this h is the tensor product

    C z(h) z(h)ᵀ ⊗ [ exp(−π² |s|²/4) ssᵀ/|s|² ].

This is positive semidefinite when s ≠ 0. The term h = 0 is already excluded at q = 0. Drop it also for q ≠ 0, leaving the diagonal subtraction at q = 0 unchanged. Call the resulting matrix F(q). Then H(q) ⪰ F(q) and F(0) = H(0). F is even and smooth throughout the cube. Its derivatives used below converge uniformly, as the estimates in Section 2 show. Signed permutations of the axes act by orthogonal conjugation on the block matrices and preserve the deleted term. It suffices to work with 0 ≤ q₁ ≤ q₂ ≤ q₃ ≤ 1/2.

We use operator norms and derivatives in any **real unit direction**. At zero the row-sum identity gives the translation kernel. The program checks the leading 12 × 12 block of F(0) by strictly positive pivots. Pinning Ti gives a complement to translations, so F(0) is positive semidefinite with exactly that kernel.

## 2. Derivative bounds

The following upper bounds are for the norm of the derivative **divided by p!**. The checker derives them before testing any boxes.

| Cube | p | Upper bound |
|---|---:|---:|
| [0,1/8]³ | 4 | 30,000 |
| [0,1/4]³ | 5 | 100,000 |
| [0,1/2]³ | 5 | 660,000 |

### Direct contribution

The direct part is a sum of 3 × 3 radial matrices times cos(π q·v). For each term take the largest absolute row sum of its radial matrix and multiply by (π |v|)ᵖ/p!. Sum over images and partner species for each row species and use the largest such value. Symmetry makes this an operator bound. The checker uses the same interval radial matrices as the finite-period proof.

For the omitted part, the shell m ≤ |v| < m+1 with m ≥ 7 has per-entry bound 2000(m+2) exp(−m²) per point. Multiply by (2m+3)³ points, by 15 for a full row, and by (π(m+1))ᵖ/p!. For p = 4,5 the first shell is below 10⁻⁶ and successive ratios are less than 1/2. The checker adds one full unit of error for this tail.

### Reciprocal contribution

Fix h ≠ 0 and let r = |h+q|. Continue s to h+q+ζu along a real unit direction u, with complex |ζ| ≤ r/2. In the analytic formula for the projector and exponential, the square is the bilinear sᵀs. Write s = X+iY. With t = |Re ζ|/r ≤ 1/2, we have

    |X| ≥ (1−t)r,     |Y|² ≤ (1/4−t²)r².
    Re(sᵀs) ≥ (3/4−2t+2t²)r² ≥ r²/4.

Also 3(1/4−t²) ≤ (1−t)² by completing a square. Thus |Y|² ≤ |X|²/3, and

    ‖ssᵀ/(sᵀs)‖ ≤ (|X|²+|Y|²)/(|X|²−|Y|²) ≤ 2.

Cauchy's estimate on this disk, C‖z(h)‖² = 32C < 98, and π²/16 > 0.61 bound each normalized derivative by

    196 (2/r)ᵖ exp(−0.61 r²).

For a positive cube [0,1/m]³ minimize r coordinate by coordinate, taking hᵢ+1/m if hᵢ < 0 and hᵢ otherwise. The bound decreases with r. The program sums the resulting interval bounds through maximum index four. For maximum index j ≥ 5 use 24j²+2 vectors and r ≥ j−1/2. The first shell bound is below 0.03 for either p, and successive ratios are below 1/2. One unit covers the omitted reciprocal sum.

## 3. Interpolation on a closed box

A row (a,b,c,n) of the [certificate](results/all_waves.csv) specifies the box

    ([a,a+1] × [b,b+1] × [c,c+1])/n.

Use the five equally spaced nodes 0, 1/4, 1/2, 3/4, 1 on each rescaled axis. Let P be the componentwise tensor product interpolant of F of degree at most four in each coordinate. Two elementary bounds on [0,1] are verified by exact integer inequalities on 1,024 subintervals.

1. The absolute product of the five node differences is below 1/250.
2. The sum of absolute values of the five Lagrange functions is below 23/10.

On each subinterval take the farther endpoint distance from each node. Their product bounds the first expression. For each cardinal function omit its own factor and multiply by 4⁴/[i!(4−i)!], indexing from zero. Summing gives the second bound.

Let M be the relevant fifth-derivative bound in Section 2. Apply the one-dimensional interpolation remainder to the quadratic form of F on any unit vector. It gives error at most M/(250 n⁵) in operator norm for interpolation on a single axis. The interpolation operators have norm at most 2.3. Telescoping the three coordinate interpolations therefore gives

    ‖F − P‖ ≤ (1+2.3+2.3²) M/(250 n⁵) < 0.035 M/n⁵ = ε.

This step bounds values **between** sample nodes. No assumption that a minimum occurs at a node or a symmetry point is needed.

### Positive control matrices

The Bernstein basis of degree four consists of binom(4,j) tʲ (1−t)⁴⁻ʲ for 0 ≤ j ≤ 4. Its functions are nonnegative on the unit interval and sum to one. In each coordinate change the nodal values to Bernstein coefficients using the inverse collocation matrix. The checker verifies the inverse by exact multiplication before using it. Its entries are integers divided by 36. Consequently P throughout the box is a convex combination of 125 symmetric control matrices.

Every control matrix is enclosed by interval arithmetic and checked to be strictly greater than (ε + L)I by symmetric elimination. Here

    L = (c+1)²/n²      for n ≠ 256,
    L = 12/256²        for n = 256.

The [sample kernel](scripts/all_waves.cjs) uses the integer endpoints, outward rounding, real and reciprocal truncation bounds of [HESSIAN.md](HESSIAN.md), with only the reciprocal h = 0 term removed. The omitted reciprocal tails shrink or remain the same. Both the Bernstein transformation and diagonal subtraction propagate full intervals, including negative weights. It follows that F ≻ L I everywhere in each closed box.

## 4. Covering the chamber and continuing to zero

For n = 8 take 1 ≤ c ≤ 3 and 0 ≤ a ≤ b ≤ c. This gives 19 boxes. For n = 16, 32, 64, 128, 256 take c = 1 and 0 ≤ a ≤ b ≤ 1, adding 15 boxes. These boxes cover the ordered chamber with q₃ ≥ 1/256 and may extend outside that chamber but stay inside the positive cube. For each, L ≥ ‖q‖∞².

For the remaining rays set s = 1/256 and write q = tu, with 0 < t < s and ‖u‖∞ = 1 in the chamber. Now ‖u‖₂ ≤ √3. Inversion makes the first and third derivatives vanish at zero. Taylor's theorem and the fourth derivative bound give

    F(tu) = F(0) + t² B(u) + R(t),     ‖R(t)‖ ≤ 9 · 30000 t⁴.

Eliminate B(u) using the same formula at s. The coefficient of F(0) is 1−t²/s² ≥ 0. At the endpoint su, Section 3 gives F(su) ≻ 12s² I. Thus

    F(tu) ≻ t² [12 − 18 · 30000 / 256²] I ≻ t² I.

This closes the apparent gap at arbitrarily long wavelengths. Restoring the positive semidefinite reciprocal term proves the claim for H.

## 5. Interpretation and replay

Any finite-index period lattice contains a cubic repeat of sufficiently large integer side. A displacement periodic with the smaller cell can be repeated into that cubic cell. The energy and squared displacement norm both scale by the number of copies. Fourier orthogonality on the cubic cell reduces the second variation to these blocks. The stationary reference and absence of a cutoff crossing near it were established in [HESSIAN.md](HESSIAN.md). Strict positivity on the complement of translations in each finite cell proves the claimed local minimum.

The 34 boxes require 4,250 matrix checks and 3,230 distinct nodal arguments including the separate zero-frequency check. The finite-period test remains useful because it gives a stronger constant for some repeats. This extension shares the physical conventions and interval kernel with that test. The interpolation proof and long-wave limit need independent external review. The separate directional tests in [BRIDGE.md](BRIDGE.md) only check selected physical modes.

Run with Node.js 18 or later from this folder.

```bash
set -eo pipefail
node scripts/all_waves.cjs | diff -u results/all_waves.csv -
```
