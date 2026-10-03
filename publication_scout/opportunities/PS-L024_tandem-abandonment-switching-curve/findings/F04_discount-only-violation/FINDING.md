# F04 A violation that appears under discounting (α = 1/10) but not under the average criterion or α = 1/100

Opportunity: PS-L024 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
D2: p = 1, λ1 = 2, λ2 = 1, µ1 = 8, µ2 = 4, β1 = 1/4, β2 = 1, h1 = h2 = 4, K1 = K2 = 1. On the truncated chain
(block rule, L = 14, 20, 30, exact): under α = 1/10 station 2 is the unique optimal action at (1,1) and station 1 at
(1,2) (Δ = +0.2839, −0.2104): the x2-half fails. Under the average criterion and under α = 1/100 there is no strict
violation in [1,8]². So the answer to the conjecture can depend on the criterion; the paper states it without fixing
one. Observed on one instance; certified on truncated chains only.

## Evidence
`work/A2_exact_certification/make_certs.out` (D2 lines), certificates `certs/D2_*_L14.json.gz`.

## Verification
`verification/verify_certificates.py` (all three D2 certificates pass; 1 claim for α = 1/10, 0 for the others, and the
rescan confirms there are none in [1,8]² for those).

## Novelty
Novelty class (§10): new result (minor, observational). Criterion dependence of structure is common in MDPs; not
searched separately.

## Caveats and open questions
Not swept systematically over α. The exact truncation bound at L = 30 is too weak for D2 (bound 2.4 vs margin 0.21;
β1 = 1/4), so even the α = 1/10 violation is certified on truncated chains only.

## Provenance
PS-L024 discovery agent, 2026-10-03, branch claude/jolly-faraday-hmxakl. Private.

## Promotion
Not promoted.
