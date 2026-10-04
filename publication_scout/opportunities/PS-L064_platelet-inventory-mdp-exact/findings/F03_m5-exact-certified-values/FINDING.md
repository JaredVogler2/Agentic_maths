# F03 m = 5: the authors' coded model has 74,382 states and is solved exactly with certificates in seconds on one CPU core (all 36 published settings)

Opportunity: PS-L064 · Date found: 2026-10-04 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P, O

## Claim
(Computationally certified, two implementations, agent-only.) Take the platelet MDP of S1 (arXiv:2307.09395v2,
eqs. (1)-(9), (25), (26)) with m = 5, α = 0.95, h = 1, l = 20, κ ∈ {10, 100}, θ ∈ {5, 20, 80}, the six shelf-life
settings of the Figure 7 CSV, and the action set of the authors' code, z ∈ {0, ..., 20 - Σx}
(github.com/INFORMSJoC/2023.0245 @ b9c4b01, `src/ m = 5/ADP.py`, `InventoryMDP.orders`). Then:
1. The state space reachable from any state is {(τ, x) : x ∈ Z^4_+, Σx <= 20}, i.e. 7 × C(24,4) = 74,382 states, not
   7 × 21^4 = 1,361,367 (S1 §5) or 7 × 20^4 (thesis S4). Proof sketch: post-order stock Σx + z <= 20 and demand only
   removes units, so Σx' <= 20. One Bellman step touches 10,015,005 (x, z, Y) triples per weekday.
2. For each of the 36 settings, V*(τ=0, x=0) is enclosed in an interval of width <= 9.6e-10, plus a float64 rounding
   margin <= 8.3e-7. Values are in `work/A1_exact_vi/m5_vstar_table.txt`; e.g. 353.513762 for [10,1,20,5] /
   logit [1.9,3.1,3.1,2.5,-0.1,-0.2,-0.3,-0.4], and 1201.881065 for [100,1,20,80] / exogenous [1.6,2.6,2.8,1.6].
   The optimal policy for all 74,382 states is computed. One solve takes about 4 s (A1, numpy) or about 1 s
   (A2, numba) on one core.
3. In the same runs, the exact Myopic policy (b = 0 in the authors' ADP, i.e. argmin of the expected one-period cost,
   ties to the smallest z) fed to a replica of the authors' simulation estimator (ExpCost, 1000 × 100, seeds 5/6)
   reproduces the published iteration-0 costs of the Figure 7 CSV to <= 2.3e-13 in all 36 settings. This checks that
   our model, parameters and policy coincide with the authors' on every state their simulation visits.

## Evidence
`work/A1_exact_vi/run_m5.py` → `m5_results.jsonl`, `m5_log.txt`, `m5_summary.txt`, `m5_vstar_table.txt`.
Certificate: weekly MacQueen bounds. The weekly operator W = T_0···T_6 is monotone and satisfies
W(V + c) = W(V) + α^7 c, so V' + β/(1-β) min(V'-V) <= V*_0 <= V' + β/(1-β) max(V'-V) with β = α^7.

## Verification
- A2 (`work/A2_recursive_convolution/`) is a different algorithm: a one-unit-at-a-time multinomial recursion with
  binary-search ranking, sharing no index structure with A1. It agrees with A1 on V*(0,0) to 2.7e-10 in 36/36 settings
  (`crosscheck_m5.txt`).
- An independent plain-Python Bellman right-hand side, written from the paper's equations (`verify_bellman.py`), at
  30 random states of [100,1,20,80] / logit sens. 3 gives max |TV - V| = 3.2e-12 with the greedy order agreeing 30/30.
  A negative control is rejected (`verify_m5.txt`). The verifier checks samples only; the full certificate is the
  MacQueen interval.
- Item 3 is an end-to-end match with an artifact the authors produced.
- Correlation caveat: A1, A2 and the verifier were all written by one agent session from the same reading of the
  model. A shared misreading (for example of the OUFO update or the holding-cost convention) would not be caught by
  their agreement. Item 3 guards against this only on states the myopic policy visits.

## Novelty
Searched: S1, S3, S4, S5, S3's citation list, web (deep_dive.md §2). S3 solved 2 of these 36 settings
(κ = 10, θ = 5, exogenous and baseline endogenous) under a **per-age capacity** model with 1,361,367 states in 49.5
GPU-hours. Our κ = 10, θ = 5 values come from the authors' coded model and are not comparable to S3's simulated
"mean return" numbers. Novelty class (§10): stronger or certified verification of a known claim, combined with a new
result for the 34 settings not solved in S3. Only to the depth of the audit; owner tasks T1-T4 are open.

## Caveats and open questions
- The paper's text model (z̄ arbitrary, per-coordinate cap 20) and the code model (order-up-to-20) differ. The
  published ADP and Myopic numbers were produced by the code model, so that is the model for which gaps are meaningful.
  S3's per-age-capacity variant is a third model.
- The float rounding margin is an a-priori bound (`rounding_margin()`). It has not been audited by interval arithmetic.
- m = 3 and m = 5 only here. The m = 8 status is in README/LOG.

## Provenance
Run claude/jolly-faraday-7vsbpx, 2026-10-04. Reproduce: `reproduction/REPRODUCTION.md`.

## Promotion
Not promoted. It belongs with F04 in one reproducibility/benchmark note.
