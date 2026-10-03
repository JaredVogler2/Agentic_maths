# F01 Exact reproduction of CGL Table 1 and consistency with the proved Theorem 1

Opportunity: PS-L023 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
(a) **Table 1 of Chen–Gayon–Lemaire (author version, S1)** is reproduced exactly. For each of the three published
parameter vectors (four-decimal values read as exact rationals), both conditions (C) hold, and SP1 is strictly
suboptimal from some initial state. The exact first violating states, by n1 + n2, are:

| case (paper's label) | C1 margin w1µ1 − w2µ2 | C2 margin | first violating states | Δ at the first one |
|---|---|---|---|---|
| w1 > w2 | 340507/10^8 ≈ 3.41e-3 | ≈ 7.40e-4 | (1,3), (2,2), (3,1) | −2.7817e-4 |
| µ1 > µ2 | 108361/10^8 ≈ 1.08e-3 | ≈ 7.67e-3 | (1,3), (1,4), (2,3) | −8.2923e-4 |
| γ1 > γ2 | 122811/(2.5·10^7) ≈ 4.91e-3 | ≈ 3.53e-3 | (10,1), (11,1) only (box 40×40) | −7.9544e-6 |

The paper does not say at which states SP1 fails; these locations are new information. The γ1 > γ2 example is
delicate: only 2 of 1600 states in the 40×40 box violate, with |Δ| ≈ 8e-6. Floating-point value iteration at tolerance
1e-5 could have missed it. The authors evidently resolved it.

(b) **Theorem 1 (homogeneous exponential service, proved in the paper)** is consistent with the exact DP. On a grid of
220 parameter points (µ1 = µ2 = 1, γ1, γ2 ∈ {1/4, 1/2, 1, 2, 4}, w1 ∈ {1/2, …, 3}, w2 = 1; 198,000 exact Δ values,
box 30×30), there were 0 inconsistencies. Every point satisfying (S) has Δ ≥ 0 on the box. Every point with C2
false has Δ(1,1) < 0. Of the 24 points with w1 < w2 and C2 true, 22 show a violation in the box, always first on the
edge (1, n2). The other 2 (w1 = 9/10) violate outside it: F04's bound certifies (1, 37).

## Evidence
`work/A1_exact_dp/clearing_dp.py` (exact DP, gmpy2 rationals), `work/A1_exact_dp/run_homogeneous.py`;
artifacts in this folder: `table1_reproduction.json`, `table1_certificates.json`, `homogeneous_N30.json`.

## Verification
* Independent verifier `verification/verify_independent.py`, a different algorithm: SP1 policy evaluation with the
  paper's service-period transition law P_{nn'}(u), inclusion–exclusion closed form, Python `Fraction`. Every
  transition row is checked to sum to exactly 1. It confirms all three Table 1 violations and SP1-optimality on the
  9×9 box below the γ1 > γ2 violation. Run: `python3 verification/verify_independent.py
  verification/table1_certificates.json` (4 certificates, 84 states, 0 failures). Both implementations give
  Δ(10,1) = −7.954431e−06 for the γ1 > γ2 row.
* Self-test with negative controls: `python3 verification/verify_independent.py --selftest` (7 checks; a false
  violation claim is rejected and a Theorem-1 instance passes).
* Cross-check `verification/cross_check.py 120 6`: 120 seeded random points, 1,870 exact state comparisons, 0
  mismatches.
* Caveat: every implementation was written by instances of the same model family (correlated verification).

## Novelty
Reproduction of a published table; not a new result. Novelty class: stronger or certified verification of a known
claim (exact certificates and violation locations for Table 1).

## Caveats and open questions
The four-decimal Table 1 values were taken as exact rationals. The authors' own values may have had more digits.
The version of record was not inspected (HTTP 403).

## Provenance
Agent session 2026-10-03 (PS-L023 research agent, workflow run). Reproduce: `cd work/A1_exact_dp && python3
clearing_dp.py 40 && python3 run_homogeneous.py 30`. Disclosure status: private.

## Promotion
Not promoted (baseline only).
