# A small continuous neighborhood certificate and a tilt diagnostic

[Problem](README.md) · [Discrete bounds](GRID_SERIES.md) · [Model](PROOF.md) · [Numerical cross-check](scripts/bridge.cjs) · [Results](results/bridge.txt)

**Proof draft · 27 December 2026.** Keep the cubic cell and pair model fixed. Give each ion an independent displacement vector of Euclidean length at most ε Å, repeated periodically. Let N be the number of ions, G the lower bound in eV on the energy gap to every discrete competitor outside the translation orbit, and E★ the discrete reference energy. If the initial grid arrangement is feasible and outside that orbit, then for ε ≤ 0.001 Å,

    E(displaced competitor) ≥ E★ + G − 800 N(N−1) ε.

In particular ε ≤ G/[1600 N(N−1)] retains at least half the gap, measured against the undisplaced reference. Explicit radii rounded down are below.

| N | G in eV per cell | ε in Å | Retained gap in eV per cell |
|---:|---:|---:|---:|
| 40 | 0.69625 | 2.78 × 10⁻⁷ | 0.348125 |
| 135 | 0.20714 | 7.15 × 10⁻⁹ | 0.103570 |
| 320 | 0.13502 | 8.26 × 10⁻¹⁰ | 0.067510 |
| 625 | 0.06751 | 1.08 × 10⁻¹⁰ | 0.033755 |
| 1,080 | 0.03388 | 1.81 × 10⁻¹¹ | 0.016940 |

Any minimizer over the union of these closed neighborhoods of feasible grids must belong to a neighborhood of a reference translate. The radii are tiny because we sum absolute bounds on all pair forces without cancellation. This result leaves open possible lower energies near the reference and away from all these neighborhoods. It does not provide an unrestricted continuous minimum.

## Smoothness along the displacement

Each pair-image length changes by at most 2ε. All initial lengths are 0.975√s for nonnegative integers s. The values 2.025, 1.8975 and 1.3275 Å for the O–O, O–Sr and O–Ti exclusions fall strictly between consecutive grid lengths starting at s = 4, 3 and 1 respectively. The Buckingham cutoff of 10 Å falls between the lengths at s = 105 and 106. Every endpoint is more than 0.002 Å from the respective threshold, by squaring. Pairs in distinct grid sites stay separated by at least 0.973 Å. Hence the interpolation crosses neither a singularity nor a cutoff. Self images are unchanged.

## A uniform derivative estimate

Take the [neutral Ewald convention](AUDIT.md), with L ≥ 7.8 Å and α = 4/L. For a distinct pair choose a minimum-image displacement at the initial grid. Keep its image indices fixed along the interpolation even across a cell boundary. The radial derivative of erfc(αd)/d has magnitude P(αd)/d², where

    P(z) = erfc(z) + 2 z exp(−z²)/√π.

This function decreases from one, as differentiation shows. The primary image therefore contributes at most 1/0.973² to the gradient norm. For image indices with maximum absolute coordinate m ≥ 1 there are 24m²+2 ≤ 26m² terms and

    d ≥ L(m−1/2)−0.002 ≥ 0.499Lm > 3.8m.

Use monotonicity at z = 1.996m and erfc(z) ≤ exp(−z²) to obtain P(αd) ≤ 5m/32ᵐ. Indeed erf complement is bounded by shifting its integral by z and discarding the cross term in the exponent. The nonprimary contribution is at most (130/3.8²) ∑ m/32ᵐ = 130·32/(3.8²·31²).

Differentiating the reciprocal cosine for wave index k gives a gradient bounded by 2 exp(−π²|k|²/16)/(L² |k|). Summing shells bounds the norm by

    (52/L²) ∑ m exp(−m²/2) ≤ (52/7.8²) (2/3) (16/9),

using m² ≥ 3m−2, exp(1/2)>3/2 and exp(3/2)>4. Both derivative series converge uniformly under these estimates. The three bounds add to less than 2.5 Å⁻². Multiplying by the electrostatic constant below 15 eV Å and the maximum absolute charge product 16 gives less than 600 eV/Å.

For a Buckingham interaction the absolute radial derivative is at most

    (A/ρ) exp(−d/ρ) + 6C/d⁷.

The [model parameters](scripts/verify_local.py) give A/ρ < 17600 and C ≤ 175. For the primary image d/ρ > 5 in each of the three applicable cases, by the allowed grid lengths minus 0.002. If C > 0 then d ≥ 1.94 Å. Only the 26 images at m = 1 can contribute beyond the primary one, since m ≥ 2 gives d ≥ 11.698 Å. Each secondary distance exceeds 3.89 Å and satisfies d/ρ > 10. Using exp(5)>128, the total derivative is less than

    17600/128 + 1050/1.94⁷ + 26(17600/16384 + 1050/3.89⁷) < 200 eV/Å.

Integrate the combined norm bound of 800 eV/Å along each relative displacement of at most 2ε Å, then sum over N(N−1)/2 unordered distinct pairs. Subtract the resulting error from the discrete guarantee to obtain the claim.

## Directional check at the reference

A separate double-precision calculation uses the 2 × 2 × 2 repeat cell. In one primitive cell, in grid-step coordinates, displace O at (0,2,2) along −y and O at (2,0,2) along +x, with displacement parameter t in Å. All other ions remain fixed. Multiply both direction vectors in primitive cell j by (−1) raised to w·j for the three listed binary wave labels w. Inversion makes the first derivative at zero vanish. The second derivatives per formula unit in eV/Å² are approximately

| Wave | Curvature |
|---|---:|
| 111 | 3.49793534 |
| 110 | 3.68714720 |
| 000 | 36.57297063 |

For each relative direction v and image vector D of length d, put u = (D·v)²/d². A radial pair term f contributes f″(d)u + f′(d)(|v|²−u)/d. For reciprocal terms the cosine receives the factor −(2πk·v/L)². The calculation sums one primitive cell against the eight cell translations and halves the ordered pair totals. The other seven choices of base cell give the same quadratic value because both directions acquire the same common sign.

The script uses direct image indices through 2 and reciprocal indices through 10 in maximum norm, two values of αL, and a floating-point series for erfc. The totals at αL = 4 and 3.2 agree within 10⁻⁸. This experiment probes three directions only. Its floating-point estimates play no role in the proof above.

Run from the problem directory using Node.js 18 or later.

```bash
set -eo pipefail
node scripts/bridge.cjs | diff -u results/bridge.txt -
```
