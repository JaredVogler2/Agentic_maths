# F05 In the authors' own single-server parameter design, about 23% of sampled instances have a non-monotone optimal policy

Opportunity: PS-L024 · Date found: 2026-10-03 · Label: `EXPERIMENTAL_SIGNAL` · Track(s): P

## Claim
Design: Zayas-Cabán & Cochran, online appendix A.4, "General single-server scenario" (supplement Table 1): λ1 = 3,
K2 = 1, the 64 corners of λ2 ∈ {0, 1}, µ1, µ2 ∈ {4, 12}, β1, β2 ∈ {0.1, 3}, p ∈ {0.25, 1}, and costs h1, h2,
K1 ~ U[0.1, 3] (the authors drew 10,000 cost vectors per corner; we drew 100, seeds 1000 + corner index, rounded to 3
decimals). For each instance we solved the average-cost MDP by floating-point policy iteration on {0..40}² (block
rule) and looked for strict violations of either half of the conjecture in [1, 10]² (relative tolerance 1e-8).

Result: **1,501 of 6,400 instances (23.5%)** have a strict violation; 54 of the 64 corners have at least one. Rates by
factor level: p = 0.25: 792/3200, p = 1: 709/3200; β1 = 0.1: 760/3200, β1 = 3: 741/3200; β2 = 0.1: 717/3200,
β2 = 3: 784/3200; λ2 = 0: 746/3200, λ2 = 1: 755/3200; µ1 = 4: 616/3200, µ1 = 12: 885/3200; µ2 = 4: 655/3200,
µ2 = 12: 846/3200. Both halves occur (first stored violation: x1-half 120, x2-half 85 of 205 stored hits).
Re-solving the 205 stored hits on {0..80}² keeps the same strict violation in 205/205.

This is floating-point evidence (label `EXPERIMENTAL_SIGNAL`), not a certified count. Three instances from the design
(P46, P54, P55; corners 46, 54, 55) were certified exactly and, for discounted criteria, lifted to the infinite
model (F03).

## Evidence
`work/A3_sweep/paper_design_sweep.py` → `paper_design.jsonl`, `paper_design.log`, `paper_design_summary.out`;
re-check `paper_design_recheck.py` → `paper_design_recheck.out`.

## Verification
Float only, with the L = 40 → 80 re-check of all stored hits. The exact pipeline (F03) confirms 3 of them. No
independent re-implementation of the sweep.

## Novelty
The authors simulated heuristic policies on this design but never computed optimal policies; we found no source that
reports how often the optimal policy is non-monotone. Novelty class (§10): new result (observational, minor).

## Caveats and open questions
Count depends on the window [1, 10]² and on the tolerance; violations outside the window are not counted, so 23.5% is
a lower bound for "non-monotone somewhere" under these choices. λ2 = 0 corners are not irreducible in our sense (the
exact verifier requires λ2 > 0), which matters only for certification, not for the float count.

## Provenance
PS-L024 discovery agent, 2026-10-03, branch claude/jolly-faraday-hmxakl. Reproduce: `cd work/A3_sweep && python3
paper_design_sweep.py 100 40 10 out.jsonl 0 1` (about 30 min on one core; checkpoints per corner). Private.

## Promotion
Not promoted.
