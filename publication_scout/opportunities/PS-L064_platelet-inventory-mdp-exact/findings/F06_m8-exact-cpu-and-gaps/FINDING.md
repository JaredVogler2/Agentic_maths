# F06 m = 8: the coded model (6,216,210 states) is solved exactly on one CPU core; first true gaps of the published m = 8 ADP

Opportunity: PS-L064 · Date found: 2026-10-04 · Label: `EXPERIMENTAL_SIGNAL` · Track(s): P, O

## Claim
(Computationally certified for V*; empirically estimated for gaps; one implementation for m = 8.) Take the m = 8 model
of S1 with the authors' action set (`src/m = 8/ADP.py` lines 158-159: order-up-to-20), α = 0.95, h = 1, l = 20, the
Table 2 m = 8 intercepts (0.8, 1.4, 1.9, 2.3, 1.7, 1.2, 0.8) and the settings of the Figure EC.1 CSV. Then:
1. The state space is 7 × C(27,7) = 6,216,210 states, with 3,108,105 post-order vectors. S3 reports 12.6 billion states
   for its per-age capacity variant and calls m = 8 infeasible; S1 compares m = 8 only with Myopic.
2. A2 certifies V*(τ=0, x=0) with MacQueen interval width < 1e-6 for the 6 exogenous settings (c1 = 0;
   κ ∈ {10,100} × θ ∈ {5,20,80}): 297.157075 (10,5), 303.860383 (10,20), 324.258647 (10,80), 891.235409 (100,5),
   902.749800 (100,20), 947.682052 (100,80). Each takes about 80-95 s on one core including the simulation replica.
   It also certifies the 3 baseline-endogenous settings with κ = 10 (c1 = -0.03..-0.09): 300.333125 (θ = 5),
   312.653206 (θ = 20), 345.278213 (θ = 80), about 135 s each. Endogenous Bellman steps take 2.2 s per weekday
   (`m8_endogenous_timing.txt`), so all 36 settings fit in about 2 core-hours. 9 of 36 are done.
3. Paired with the published m = 8 cost estimates (Figure EC.1 CSV: 100 replications × 100 periods, same seeds), a
   replica of the authors' estimator under the exact optimal policy gives the following true gaps of the published
   policies for the exogenous settings. Approximate-Myopic (iteration 0): 9.8%, 11.6%, 5.5% (κ = 10) and 45.2%, 46.4%,
   40.5% (κ = 100). ADP best iterate: 7.4%, 7.5%, 4.9% (κ = 10) and 3.1%, 2.2%, 6.7% (κ = 100). For the κ = 10 baseline-endogenous settings
   (θ = 5, 20, 80), approximate Myopic: 10.9%, 5.8%, 4.8%; ADP best: 4.7%, 2.4%, 4.3% (`m8_summary.txt`).

## Evidence
`work/A2_recursive_convolution/run_m8.py` → `m8_results.jsonl`, `m8_log.txt`; spot verifier `verify_m8.py` →
`verify_m8.txt` (if present).

## Verification
- A2 agrees with A1 at m = 3 and m = 5 (36/36 settings, 2.7e-10). At m = 8 there is only A2 plus a plain-Python
  Bellman spot check at 15 random states with total stock >= 14 for [10,1,20,5] exogenous: max |TV - V| = 3.1e-11,
  greedy order agrees 15/15 (`verify_m8.txt`). No second full implementation at m = 8, and low-stock states were not
  spot-checked (enumeration too slow in pure Python).
- The simulation replica is the same code that reproduces the m = 5 published Myopic costs exactly (F03). At m = 8 it
  has no published anchor, because the published iteration 0 uses the Monte Carlo greedy step affected by F05.
- 100 replications only (published protocol). The paired estimates still carry noise of roughly 1-3%. Agent-only.

## Novelty
S1 (only Myopic comparisons at m = 8) and S3 (m = 8 infeasible under its convention) were read in full; no other exact
m = 8 solution was found (deep_dive.md §2). Novelty class (§10): new result (benchmark), to audit depth.

## Caveats and open questions
- 27 of 36 m = 8 settings are not done yet (done: 6 exogenous and 3 baseline-endogenous with κ = 10).
- The gaps include the effect of the F05 defect in the authors' decision rule.

## Provenance
Run claude/jolly-faraday-7vsbpx, 2026-10-04. `python3 run_m8.py $REPO [n]` (checkpointing).

## Promotion
Not promoted. It would be the headline of a benchmark note together with F03-F04.
