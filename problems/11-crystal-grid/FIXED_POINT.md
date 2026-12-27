# Independent integer replay of the five grid certificates

[Study](README.md) · [Five-grid theorem](GRID_SERIES.md) · [Checker](scripts/fixed_point.cjs) · [Recorded output](results/fixed_point.txt)

**27 December 2026 · Internal audit.** All five certificates pass an additional implementation using integer interval arithmetic. This check is independent of the search solver and the Arb library. It shares the archived multiplier lists, the physical model, the Fourier lower-bound argument and the [periodicity](PERIOD.md) and [residue](GAP.md) lemmas. It cannot detect a common modeling mistake.

## Reproduce

Run from this folder using Node.js with BigInt support. The original run used V8 with the JSON files supplied directly from the published repository at revision `165b143659b280eb431d9e74cad41295fe4a1be2`. The Node command uses the same JavaScript with ordinary file input. No solver or additional packages are needed.

```bash
set -eo pipefail
node scripts/fixed_point.cjs | diff -u results/fixed_point.txt -
```

## Implementation

A value is a pair of integers representing lower and upper endpoints in units of 10⁻⁴⁸. Decimal lexemes in the certificate are read before floating-point conversion. A decimal requiring finer resolution is rejected. Products use all four corners and outward division. For reciprocals a strictly positive lower endpoint is required. Integer square roots use Newton steps with an explicit check that the answer brackets the radicand between consecutive squares. Machine-number arithmetic is confined to small exact indices, counts and powers needed to enumerate cases. The comparisons proving the energy gap use BigInt.

For each grid, the checker constructs the reference ions explicitly, counts their pairs and enumerates every displacement class. It averages Fourier cosines by enumerating the frequency orbit and evaluates the dual inequalities in [the five-grid argument](GRID_SERIES.md). The three strict hard-core tests correspond to minimum allowed squared distances of 5, 4 and 2 grid units for O–O, O–Sr and O–Ti, respectively. The Buckingham cutoff uses 1521t ≤ 160000 for squared grid distance t.

An independent [packing](LOCAL_PACKING.md) check splits each titanium shell into two sets of 19 offsets, exhausts the 19-bit masks on both halves, and combines compatible subsets. It computes all distances on the actual torus, including wraparound. Each side gives 65,994 feasible subsets and 1,037 equalities. For each side the checker also tests all 60 oriented offsets with squared lengths 2, 5 or 6 to validate the bounds on common-neighbor counts.

## Analytic enclosures

- Machin's identity π = 16 atan(1/5) − 4 atan(1/239) is evaluated with 48 terms of each alternating arctangent series and the first omitted term as a bound. Cosines are evaluated on [0,π] through degree 96. The absolute remainder is bounded by the last included term because the later magnitudes decrease.
- For 0 ≤ x ≤ 65 the checker sums the positive exponential series and, separately, the series H(x) = ∑ⱼ (2x)ʲ/(2j+1)!! through j = 256. For both series every subsequent ratio is below 1/2, so the final term bounds the remaining tail. Taking a reciprocal gives exp(−x). This avoids cancellation in the exponential itself.
- Set α = 3.2/L and x = (αd)² for distance d. The direct Ewald summand equals 1/d − (2α/√π) exp(−x) H(x). To derive this, write erf(√x) = (2√x/√π) exp(−x) ∫₀¹ exp(x(1−u²)) du. Expanding and integrating termwise gives H since ∫₀¹(1−u²)ʲ du = 2ʲ j!/(2j+1)!!. The zero separation instead uses the regularized self term.
- Real images have maximum index at most 3 and reciprocal vectors have maximum index at most 10. In those cubes, direct and reciprocal exponential arguments above 64 may be dropped. The bound erfc(z) ≤ exp(−z²) and minimum positive distance 0.975 Å bound the direct omission by 343 exp(−64)/0.975. Reciprocal omissions are at most 9260 exp(−64)/(πL). All Buckingham images within 10 Å are included because their direct argument is at most (32/7.8)² < 64, and no real image outside the cube can be that close.
- The excluded real shells m ≥ 4 contribute at most (24m²+2) exp(−10.24(m−1/2)²)/(L(m−1/2)) each. Excluded reciprocal shells m ≥ 11 contribute at most (24m²+2) exp(−π²m²/10.24)/(πLm²) each. In both cases the first term is below 10⁻⁴⁸ and the successive ratios are below one half. Together all omitted terms are safely inside the ±10⁻²⁰ interval added to each Coulomb kernel.

Three altered 8³ inputs were rejected, with a negative boundary weight, a negative packing weight or all Fourier rows removed. These checks exercise the nonnegative-multiplier conditions and the final numerical inequality. The verified lower bounds concern total cell energy within the discrete model. They impose no bound on the continuous ground state.
