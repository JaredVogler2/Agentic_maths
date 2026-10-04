# F02 m = 3 baseline reproduced exactly; published "optimal" values are under-converged and Fig. 4 data carry an extra factor 0.95

Opportunity: PS-L064 · Date found: 2026-10-04 · Label: `REPRODUCED_BASELINE` · Track(s): P, O

## Claim
For all 36 m = 3 settings of S1 (κ ∈ {10,100}, h = 1, l = 20, θ ∈ {5,20,80}, six logit settings (c0^2, c0^3) = (1, 0.5)
with the c1 values of the Figure 6 CSV), with the model of S1 eqs. (1)-(9), (25), (26) and the code's action set
z <= 20 - Σx:
1. A replica of the authors' value-iteration loop (Jacobi weekly sweep from V = 0, stop when max change < 0.1, return
   the previous iterate) reproduces the Figure 6 `Optimal` column to within 3.8e-11 in all 36 settings (computationally
   observed; exact reproduction).
2. The certified optimal value V*(τ=0, x=0) is larger than the published `Optimal` value by between 1.2365 and 1.7255
   (0.067% to 0.489%) in every setting. The certificate is weekly MacQueen bounds of width < 7e-10 plus a float64
   rounding margin < 3e-8. The published values are under-converged lower estimates.
3. The Figure 4 CSV columns `Optimal` and `Cost` equal 0.95 times our replica of the authors' simulation estimator
   (ExpCost: 1000 replications × 100 periods, RandomState seeds 5 and 6, start (0, 0)) to 12 significant digits
   (24/24 `Optimal` rows; 6/6 iteration-0 `Cost` rows checked). The published Figure 4 absolute costs therefore carry one
   extra discount factor α relative to the code in the repository. Relative gaps are unaffected.
4. The information-relaxation lower bound (Figure 6 `InfoRelax`) is below the certified V* in 36/36 settings. Its gap
   to V* is mean 5.13% and max 14.60%, against 4.95% and 14.46% when measured against the published `Optimal`.

## Evidence
`work/A1_exact_vi/run_m3.py` → `m3_results.csv`, `m3_log.txt`, `m3_summary.txt`; `m3_myopic_check.txt` (item 3,
myopic rows); solver `platelet_mdp.py`; replicas `replica.py`.

## Verification
- Second algorithm (A2, recursive one-unit convolution, numba): V*(0,0) = 682.4964929552 for setting 1, identical to
  A1 to 1e-10.
- Independent plain-Python Bellman residual check from the paper's equations: 200 random states of
  [100,1,20,80] / logit [1,0.5,0.4,0.8]; max |TV - V| = 5.0e-12; greedy order agrees 200/200. The negative control
  (V corrupted by +1 at x = 0) is rejected (`verify_m3.txt`).
- All checks were written by one agent session (correlated evidence). The replica of the authors' loop is a
  re-implementation, not their code: their Python scripts were not executed (pure-Python loops written for a
  40-process pool).

## Novelty
Novelty class (§10): correction of a published claim (minor: under-converged "optimal" values and a scaling
inconsistency in released data) plus stronger/certified verification of a known claim.

## Caveats and open questions
Item 3 could be a deliberate convention (costs counted from t = 1) in an older code version. It is a data/documentation
inconsistency, not an error in the paper's conclusions.

## Provenance
Run claude/jolly-faraday-7vsbpx, 2026-10-04. Reproduce: see `reproduction/REPRODUCTION.md`.

## Promotion
Not promoted.
