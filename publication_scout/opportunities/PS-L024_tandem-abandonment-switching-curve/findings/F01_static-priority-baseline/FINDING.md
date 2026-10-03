# F01 Static-priority baselines of Theorems 4.5 and 4.6 reproduced exactly on truncated chains

Opportunity: PS-L024 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
For two parameter sets satisfying the sufficient conditions of Zayas-Cabán & Cochran (2023), Theorem 4.5 condition 2
(B45: λ1=3, λ2=1, µ1=µ2=4, β1=6, β2=1, h1=1, h2=1, K1=1/10, K2=1, p=1/2) and Theorem 4.6 condition 2 (B46: λ1=3,
λ2=1, µ1=µ2=4, β1=1, β2=2, h1=3, h2=1/2, K1=1, K2=1/4, p=1/2), the optimal policy of the truncated MDP (box
{0..14}², block rule) serves station 2 (B45), respectively station 1 (B46), in every interior state, under the
average criterion and under discounting with α = 1/10 and 1/100. Computationally certified in exact rational
arithmetic on the truncated chain; consistent with the theorems (which are for the infinite chain).

## Evidence
`work/A2_exact_certification/certs/B45_*_L14.json.gz`, `B46_*_L14.json.gz` (exact values + policy);
`work/A2_exact_certification/make_certs.out` (L = 20 exact, all 64 interior states of [1,8]² with the expected
action); `work/A1_float_policy_iteration/smoke.py` (L = 30 float).

## Verification
`verification/verify_certificates.py` substitutes the exact values into the optimality equations (no solving);
`verification/negative_controls.py` prints 196/196 interior actions equal to 2 (B45) and 1 (B46). Both written by the
same agent as the search code (correlated-verification caveat), but with no shared code.

## Novelty
Not novel: reproduces published theorems. Novelty class (§10): stronger or certified verification of a known claim
(on truncated chains only; minor).

## Caveats and open questions
Theorem 4.5 condition 1 and Theorem 4.6 condition 1 need β2 = 0 or β1 = 0 (an unbounded station), which our
irreducibility-based verifier excludes; not reproduced.

## Provenance
Found by the PS-L024 discovery agent, run 2026-10-03, branch claude/jolly-faraday-hmxakl. Reproduce:
`cd work/A2_exact_certification && python3 make_certs.py B45 B46 && python3 make_small_certs.py` (the latter rewrites
all certificates), then `cd ../../verification && python3 verify_certificates.py`. Private.

## Promotion
Not promoted (baseline only).
