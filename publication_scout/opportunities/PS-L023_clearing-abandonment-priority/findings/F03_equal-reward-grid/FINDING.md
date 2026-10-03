# F03 Conjecture 1(ii), case w1 = w2 (= Argon–Ziya–Righter 2008 Conjecture 1): no counterexample on an exact grid of 2,457 points

Opportunity: PS-L023 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
Normalise w1 = w2 = 1 and γ2 = 1 (WLOG). Then (C) ⇔ µ1 ≥ µ2 and γ1µ1 ≥ µ2. This is AZR 2008 Conjecture 1 with the
labels swapped: "If µ1 < µ2 and r1µ1 ≤ r2µ2, then V(x1,x2;P2) ≥ V(x1,x2;P1) for all xi", S3 p. 317. Grid: µ1, µ2,
γ1 ∈ M13 = {1/8, …, 8} (identical types excluded), plus boundary points γ1 = (µ2/µ1)(1+s), s ∈ {0, +1/1000, +1/100,
−1/100}, for each µ1 > µ2; 2,457 distinct points. For every one of the 1,129 points satisfying (C), **SP1 is optimal
for every initial state in D = [0..60]² ∪ {min(n1,n2) ≤ 2, max(n1,n2) ≤ 300}**, decided in exact rational arithmetic.
11,203,920 exact Δ values were computed in total.
* Ties: 78 (C)-true points have Δ = 0 at exactly (1,1) (the C2-tight boundary γ1µ1 = µ2). Elsewhere the minimum of Δ
  over D is at least 9.9e−5.
* All 1,328 (C)-false points have an exact violation in D: at (1,1) when C2 fails (1,131 points), and on the edge
  n1 = 1 at n2 ≤ 14 when only C1 fails (µ1 < µ2; 197 points). This is consistent with F04 (necessity).

## Evidence
`work/A1_exact_dp/run_grid.py W 60 300` (659 s, one core); raw results `work/A1_exact_dp/results/W_N60_L300.jsonl`;
summary `W_N60_L300_summary.json` (copied here).

## Verification
Same DP as F02, validated in F01. Cross-checked against the independent verifier on random points
(`verification/cross_check.py`) and on spot certificates drawn from this grid (`verification/grid_spot_certificates.json`;
60 certificates over the three grids, 0 failures).
Correlated-verification caveat: same model family.

## Novelty
AZR proved this conjecture on the edges min(n1,n2) ≤ 1 (their Prop. 7) and when γ1 ≥ µ1 > µ2, γ2 ≥ µ2 (their
Prop. 5, in S1 labels). They reported "extensive numerical experiments" without exact arithmetic. This finding is an
exact finite verification that includes interior states up to 60 × 60. Novelty class: stronger or certified
verification of a known claim (finite range only).

## Caveats and open questions
Finite domain and grid only; rates span 1/8..8. The interior (min(n1,n2) ≥ 2) remains unproved for all n.

## Provenance
Agent session 2026-10-03 (PS-L023 research agent). Reproduce: `cd work/A1_exact_dp && python3 run_grid.py W 60 300`.
Disclosure status: private.

## Promotion
Not promoted.
