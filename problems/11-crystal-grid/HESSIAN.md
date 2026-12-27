# Local stability of the cubic reference under continuous displacements

[Draft manuscript](MANUSCRIPT.md) · [Interval checker](scripts/hessian.cjs) · [Class counts](results/hessian.csv) · [Directional check](BRIDGE.md)

**Proposition · 27 December 2026.** Keep the cell vectors fixed. For any repeat d = 1,…,24 of the [reference](PROOF.md) in all three directions, the Hessian on the orthogonal complement of translations is strictly greater than 0.01 times the identity in eV/Å². The norm is the sum of squared Cartesian displacements over all ions, without mass factors. The reference is a strict local minimum modulo translation. The same conclusion holds for any intermediate period lattice between daℤ³ and aℤ³, by repeating the displacement and scaling both energy and squared norm by the repeat count.

**Later extension.** The [all-wave argument](ALL_WAVES.md) now treats unbounded commensurate periods with a wave-dependent bound. The results below record the finite check with its own stronger numerical margin.

The largest cell has 69,120 ions. Its discrete global optimum has not been established here. No statement is made for arbitrary continuous competitors, unbounded periods, cell strains or a different force field.

## Differentiability and stationarity

Use a = 3.9 Å, Coulomb constant K = 14.399645351950543 eV Å and neutral conducting Ewald summation, omitting the zero reciprocal mode. In half-cell units take

    b = (011, 101, 110, 000, 111)
    z = (−2, −2, −2, 2, 4).

Ion i in cell t has position a(t+bᵢ/2). Every reference distance has form 1.95√n with positive integral n. None equals the 10 Å cutoff. All required exclusions are strict. For each fixed cell every sufficiently small displacement stays within a smooth branch. Derivatives through second order of the Ewald series converge locally uniformly by Gaussian decay away from coincidences. Inversion about each site preserves every species and fixes that site, forcing its gradient to vanish.

## Fourier blocks

Use unitary Fourier normalization on the primitive-cell translations. For q in (ℤ/dℤ)³ divided by d, use displacements proportional to

    wᵢ exp(2πi q·(t+bᵢ/2)).

Let α = 2/a, Δ = bⱼ−bᵢ and let Dᵢⱼ(v) be the radial Hessian of the screened direct and short-range pair terms at av/2. Define a 3 × 3 matrix Jᵢⱼ(q) by adding

    − ∑ over v ≠ 0, v ≡ Δ mod 2 of Dᵢⱼ(v) cos(π q·v)

and

    (4π K zᵢ zⱼ/a³) ∑ over h ∈ ℤ³, s = h+q ≠ 0
        (−1)^(h·Δ) exp(−π² |s|²/4) ssᵀ/|s|².

The 15 × 15 Hessian block has entries

    Hᵢⱼ(q) = Jᵢⱼ(q) − [i=j] ∑ over ℓ of Jᵢℓ(0).

To derive this, differentiate a pair energy with respect to displacements at both endpoints. The mixed derivative is the negative radial Hessian, and the same-end derivatives give the opposite sign at zero phase. Inversion pairs the direct phases into cosines. For a reciprocal cosine, taking the mixed derivative gives a positive wave-vector outer product. In the supercell the waves have coordinates s in ℤ³/d in primitive reciprocal units. Summation over translated endpoints multiplies by d³ when s−q is integral and vanishes otherwise. This cancels the supercell volume factor, and the basis phases leave only exp(πi h·Δ). The subtraction at zero phase supplies the same-end derivatives for both terms. Coincident reciprocal terms cancel between these expressions. Nonzero images of the same basis ion must be retained. Ewald self corrections are position independent.

For n = |v|², R = a√n/2, x = αR and P = erfc(x)+2x exp(−x²)/√π, write D = T I + U vvᵀ/n. Differentiating the radial functions gives

    T = −K zᵢ zⱼ P/R³
    U = K zᵢ zⱼ [3P/R³ + 4α³ exp(−x²)/√π].

For a Buckingham pair with 1521 n ≤ 40000, add

    T_B = −A exp(−R/ρ)/(ρR) + 6C/R⁸
    U_B = A exp(−R/ρ)(1/ρ+1/R)/ρ − 48C/R⁸.

## Truncation and rounding

The direct calculation includes 0 < |v| < 7, which contains every Buckingham contribution. The reciprocal calculation includes 0 < |h+q| < 4. Each omitted entry of J has total absolute error below 10⁻¹⁰.

- In a shell m ≤ |v| < m+1, m ≥ 7, use at most (2m+3)³ points. From erfc(x) ≤ exp(−x²), K|zᵢzⱼ| < 240, R > 1 and α < 1, each direct matrix entry per point is bounded by 2000(m+2) exp(−m²). The first shell bound is below 5 × 10⁻¹⁴.
- In a shifted shell m ≤ |h+q| < m+1, m ≥ 4, there are at most (2m+4)³ points. Each reciprocal entry per point is bounded by 52 exp(−π²m²/4). The first shell bound is below 7 × 10⁻¹³. Both shell bounds decrease by a ratio below 1/2 at each step.

The checker expands each J entry by the entire error allowance before subtracting diagonal sums. All energy operations use integer endpoints scaled by 10⁶⁰, directed division, and integer square roots. The small integral indices and rational phase reductions are exact in JavaScript. Machin's formula uses 65 terms per arctangent. Negative exponentials use degree 40 after division by 1024, then ten squarings. Cosines use degree 110 after reduction to [0,π]. The first omitted alternating terms before squaring or combining are smaller than 10⁻⁶⁰, using 1/(131·5¹³¹), (1/16)⁴¹/41! and π¹¹²/112! respectively. The erf series for √n uses terms (−n)ʲ/[j!(2j+1)] through j=280 before multiplication by 2√n/√π. The alternating tail decreases there and the program bounds the next numerator divided by 281! by two endpoint units.

## Positivity and enumeration

Integer shifts of q conjugate by basis signs. Signed permutations of the coordinates act by orthogonal changes of axes and permutations of the oxygen sites. It suffices to enumerate 0 ≤ q₁ ≤ q₂ ≤ q₃ ≤ 1/2 with primitive common denominator at most 24. Reducing the gcd removes only repeats. The [table](results/hessian.csv) reports 2,736 representatives across all denominators, including zero.

For each nonzero q subtract 0.01 I. At zero subtract 0.01 times the projector onto mean-zero displacements, whose blocks are ([i=j]−1/5)I. The exact zero block annihilates translations by the row-sum formula. Every vector differs by a translation from one with its Ti displacement pinned to zero. Thus the leading 12 × 12 submatrix suffices there. Symmetric elimination on the upper triangle encloses each Schur complement. A strictly positive lower endpoint for every pivot proves positive definiteness by completing squares. Together with stationarity this proves the proposition.

## Reproduction and cross-check

Run from this directory under Node.js 18 or later. A smaller maximum denominator can be passed as an argument for a short check.

```bash
set -eo pipefail
node scripts/hessian.cjs | diff -u results/hessian.csv -
node scripts/bridge.cjs | diff -u results/bridge.txt -
```

The checker also encloses the curvatures for the three [supercell directions](BRIDGE.md) within 10⁻⁸ of the independently computed rounded values 3.49793534, 3.68714720 and 36.57297063 eV/Å² for 111, 110 and 000 respectively. In each case the two displaced oxygen basis sites have equal phase, so the common phase cancels. This checks signs and normalization in three directions. The complete interval calculation uses a single implementation. External replication is pending.
