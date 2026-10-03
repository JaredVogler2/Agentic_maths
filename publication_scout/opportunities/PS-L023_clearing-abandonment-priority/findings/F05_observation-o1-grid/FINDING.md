# F05 Observation O1 (w1 ≥ w2 and µ1 ≥ µ2 ⇒ (C) sufficient): no counterexample on an exact grid of 2,470 points

Opportunity: PS-L023 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
S1 §3 states, as a numerical observation without a common-parameter restriction: "if both w1 ≥ w2 and µ1 ≥ µ2,
then (C) is still a set of sufficient conditions for SP1 to be optimal." Under these hypotheses C1 holds automatically,
so (C) reduces to C2. Grid (normalised µ2 = w2 = 1): µ1 ∈ {1, 5/4, 3/2, 2, 3, 4, 8}, w1 ∈ {1, 11/10, 5/4, 3/2, 2, 3},
γ1, γ2 ∈ {1/8, 1/4, 1/2, 1, 2, 4, 8} (identical types excluded). Boundary points w1 = w*(1+s), with w* the C2-tight
reward and s ∈ {0, +1/1000, +1/100, −1/100}, are added where w* > 1. That is 2,470 distinct points. For every one of
the 1,889 points satisfying (C), **SP1 is optimal for every initial state in D = [0..60]² ∪ {min(n1,n2) ≤ 2,
max(n1,n2) ≤ 300}**, decided exactly. 11,263,200 exact Δ values were computed.
* 124 (C)-true points have Δ = 0 exactly at (1,1) (C2 tight) and nowhere else. Otherwise min Δ over D ≥ 1.43e−4.
* All 581 (C)-false points (necessarily C2-false) violate at (1,1), as Lemma 0 of F04 requires.

## Evidence
`work/A1_exact_dp/run_grid.py O 60 300` (355 s, one core); raw results `work/A1_exact_dp/results/O_N60_L300.jsonl`;
summary `O_N60_L300_summary.json` (copied here).

## Verification
Same DP and cross-checks as F02 (F01, `verification/cross_check.py`, `verification/grid_spot_certificates.json`).
Correlated-verification caveat applies.

## Novelty
Exact finite verification of an observation that S1 reports from floating-point experiments. Novelty class: stronger
or certified verification of a known claim (finite range only). This observation covers parameters with no common
parameter, the regime where Table 1 shows (C) can fail to be sufficient. All three Table 1 counterexamples violate
w1 ≥ w2 or µ1 ≥ µ2, consistent with O1.

## Caveats and open questions
Finite domain and grid; γ ratios up to 64. Not a proof. A proof of O1 would subsume the γ1 = γ2, w1 ≥ w2 sub-case of
(ii).

## Provenance
Agent session 2026-10-03 (PS-L023 research agent). Reproduce: `cd work/A1_exact_dp && python3 run_grid.py O 60 300`.
Disclosure status: private.

## Promotion
Not promoted.
