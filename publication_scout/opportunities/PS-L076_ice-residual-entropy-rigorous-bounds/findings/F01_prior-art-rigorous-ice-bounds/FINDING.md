# F01 — 2026 rigorous ice-I entropy certificate package collides with PS-L076

**Label:** `PRIOR_ART_COLLISION`

## Claim
The proposed PS-L076 minimum publishable contribution is already substantially occupied by a public August 2026 artifact: Zhengyue Chen and Sheng Ran, *Verification code and certificates for rigorous bounds on the proton configurational entropy of ice I polytypes*, accompanying the manuscript *Hexagonal Stacking Maximizes Proton Configurational Entropy among Ice-I Polytypes*.

The public record states that the package contains machine-readable exact certificate vectors, independent checks, production-scale reconstructions for stacking comparison and common/hexagonal bounds, and a C++17 arbitrary-precision verifier for a 33,536-state cubic quotient; the replay evaluates the load-bearing Collatz–Wielandt inequalities.

## Why this kills the lead as framed
PS-L076 was specifically motivated by the apparent absence of rigorous tight upper bounds and proposed transfer-matrix/Perron eigenvalue certificates with independent verification. The 2026 package matches both the scientific target and verification architecture. Spending compute to recreate that contribution would violate the program's novelty-before-compute rule.

## Evidence checked 2026-10-04
- Zenodo record 21749313, v1.0.0, published 2026-08-01.
- Zenodo record 21753932, v1.0.1, published 2026-08-02.
- Related public software repository named `zhengyuechen/ice-i-polytype-entropy-bounds`.
- 2024 Li et al. PRB transfer-matrix paper and 2026 Xu–Lin–Zhang PRB tensor-network paper remain relevant background, but the Chen–Ran package is the decisive collision.

## Caveat
This run did not establish that every conceivable theorem about Ih/Ic entropy is closed. It establishes only that the lead's proposed rigorous-bound/certificate contribution is no longer novel enough to pursue without a distinct theorem.
