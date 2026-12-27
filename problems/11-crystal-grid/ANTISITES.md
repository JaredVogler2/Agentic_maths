# Cation exchange costs for arbitrary commensurate periods

[Problem](README.md) · [Interaction model](PROOF.md) · [Five unrestricted finite instances](GRID_SERIES.md) · [Interval code](scripts/antisites.cjs) · [Output](results/antisites.txt)

**Proof draft · 27 December 2026.** Fix the reference oxygen array and all cation positions. Permit every stoichiometric rearrangement of Sr and Ti over those positions, without any point symmetry. For any full-rank period lattice contained in aℤ³, a = 3.9 Å, each configuration with k > 0 Sr/Ti antisite pairs satisfies

    E − E_ref > 31.7499 k eV per period cell.

An antisite pair means one Ti on the Sr sublattice and one Sr on the Ti sublattice. No spatial pairing assumption enters. The theorem covers periods of arbitrary size, including oblique supercells, and arbitrary concentrations of these exchanges. It does not apply to vacancies, moving oxygen, off-site displacement, a different lattice constant or an experimentally relaxed defect energy. It leaves the unrestricted arbitrary-period problem open.

## Setup and energy expansion

Use grid unit h = 39/40 Å, so a = 4h. In these grid units, Sr initially fills X = 000 modulo four, Ti fills Y = 222 and O fills 022, 202, 220. The cation site set X ∪ Y has minimum separation d = h√12. Every exchange respects the [hard exclusions](PROOF.md). In particular the shortest possible Sr–O distance 1.95 Å exceeds 1.8975 Å. Atom positions and the O–O term are unchanged.

Use the stated neutral periodic Ewald convention without a surface term, Coulomb factor K = 14.399645351950543 and charges +2, +4, −2 for Sr, Ti and O. The charge increment δ is +2 at k sites of X and −2 at k sites of Y. By polarization the change in Coulomb energy consists of the electrostatic cross term against the reference plus the Ewald energy Q of the neutral increment alone. At a coincident site the potential uses the regular part, with the singular zero-distance interaction removed. This convention retains periodic images and the Ewald self correction.

The reference field is primitive-periodic. This follows either from uniqueness up to a constant of the periodic Poisson solution, or by summing each reference orbit over the cosets of the chosen supercell. Only primitive reciprocal modes survive and the multiplicity cancels the volume ratio. The potential difference is therefore computable in the primitive cell even when δ has a much longer period.

Write g₀, g₁, g₂, g₃ for the primitive periodic Coulomb kernels at 000, 222, 022 and 002, respectively, excluding K. The first is regularized at the origin. An additive constant cancels. Let B(x) be the full Ti–O minus Sr–O Buckingham sum over translations by aℤ³ at displacement h x, with the 10 Å cutoff and decimal parameters of the model. Then

    L = 2K [2(g₁−g₀) + 6(g₃−g₂)] + 3 [B(022) − B(002)]
    E − E_ref = k L + Q.

Indeed the Sr and Ti charges give the first difference with coefficient 2 in the reference potential at X minus that at Y. The three O orbits give the second with coefficient 6. Each substituted cation changes its interaction with all three oxygen orbits. There is no cation–cation Buckingham potential. The [calculation](results/antisites.txt) encloses L between 65.170099 and 65.170118 eV.

## First bound by disjoint charge shells

Replace each defect charge by a uniform spherical shell of radius R < d/2. The energy of the neutral smeared distribution is nonnegative by the periodic electric field integral. Let G be the periodic Green function normalized to solve −ΔG = 4π(δ₀−1/V) in volume V. Away from the lattice poles, a spherical average of G at radius R adds 4πR²/(6V), by subtracting the quadratic with the same Laplacian and using the harmonic mean-value property. Averaging over both shells adds twice this constant to each off-diagonal interaction. Their joint displacement balls avoid every pole by separation.

For a diagonal interaction the regular part G(x)−1/|x| has the same Laplacian in the required ball. Its average gives the same constant shift. The average of the remaining Coulomb singularity between points on a single shell is 1/R by the shell theorem. The common constant cancels by neutrality after summing all ordered pairs, including the diagonal. Consequently

    0 ≤ Q + K ∑ δᵢ²/(2R) = Q + 4Kk/R.

Taking R up to d/2 gives Q ≥ −8Kk/d. This proves an independent geometric lower bound above 31.0628 eV per exchange under the same reference-field calculation.

## Stronger bound by a real-space attraction sum

Take α = 0.43 Å⁻¹ and let

    D = ∑ over z in ℤ³ of erfc(α |hY + a z|) / |hY + a z|.

In the Ewald decomposition of Q the reciprocal terms are nonnegative weighted squared moduli. The omitted zero mode gives no charge correction since ∑δᵢ = 0. Drop these nonnegative terms and all like-sign real-space interactions, including nonzero self images. Only the self correction and unlike attractions remain. The self correction is −8Kkα/√π. For the unlike term count each ordered positive-to-negative interaction once, which already takes account of the factor one half. At each positive defect the negative sites including all periodic copies are a subset of Y. Thus their total attraction per positive site cannot exceed 4K D in magnitude. This gives

    Q ≥ −4K k (2α/√π + D).

The cost ceiling per pair is below 33.420184 eV. Combining with the independently bounded L proves the claimed result.

**Scale check.** Reverse every Sr and Ti site. Now the defect array is primitive periodic and Q/k = 4K(g₀−g₁). Its full cost per pair is between 35.110113 and 35.110137 eV, giving an upper bound on the best possible universal lower-bound coefficient. These estimates leave the infimum open. The [subsequent sharp bound](SHARP_EXCHANGE.md) proposes full reversal as the unique minimizer of the cost per exchanged pair.

**Parameter criterion.** With the same positions, for two cations whose charges differ by z and a neutral reference, the same argument gives a sufficient condition for strict exchange stability. Compute the new linear exchange cost L from z times the potential difference and the changes of fixed-site interactions. Provided that the only quadratic change comes from Coulomb interactions, it suffices that L exceed K z² times the smaller of 2/d and 2α/√π + D. Additional compositions need their own model and coefficient checks.

## Exact arithmetic and truncation

For the primitive kernels the checker uses the usual real sum of erfc(βr)/r with its zero-distance term omitted, the correction −2β/√π at the origin and the reciprocal sum over nonzero integer vectors m of

    exp[−(π/(βa))² |m|²] cos(2π m·x/4)/(π a |m|²).

All phases used are exact signs. The checker compares β = 1 and 4/5 Å⁻¹. It computes the defect attraction D separately at α = 43/100 Å⁻¹.

- The direct sums retain image indices of maximum norm at most 3 and scaled distance at most 5. Within this cube the dropped terms together are bounded by 343 exp(−25)/5 < 10⁻⁸ using erfc(u) ≤ exp(−u²) for u ≥ 5. At maximum index m ≥ 4 the minimum distance is a(m−1/2) and each shell has 24m²+2 points. Even at the smallest splitting parameter the first omitted shell is below 10⁻¹² and successive upper bounds decrease by a factor greater than two. The total direct tail is below 10⁻⁸. All Buckingham images through 10 Å are inside this cube.
- Reciprocal indices have maximum norm at most 7. For m ≥ 8 the omitted shell is bounded by (24m²+2) exp(−0.6 m²)/(π a m²). The first term is below 10⁻¹⁵ and successive bounds decrease by a factor greater than two. A radius of 10⁻⁸ covers each direct and reciprocal tail separately.
- The program uses integer endpoints in units of 10⁻⁴², directed division and integer square roots. Machin's formula for π uses the alternating arctangent series. For erfc it brackets the erf series at scaled distances ≤ 5 by 180 and 181 terms. For exp it divides the argument by 16, brackets by the sums through degrees 96 and 97 and squares four times. The alternating tails decrease at the respective truncation points. No floating-point special function enters a comparison.

Run from the problem directory with Node.js supporting BigInt and the built-in strict assertion module. The output bounds are rounded outward to micro-eV.

```bash
set -eo pipefail
node scripts/antisites.cjs | diff -u results/antisites.txt -
```

These are mathematical model bounds. The two lower-bound arguments share the primitive-cell field calculation. The two field evaluations share the same interval code. Independent external verification and a priority search are outstanding.
