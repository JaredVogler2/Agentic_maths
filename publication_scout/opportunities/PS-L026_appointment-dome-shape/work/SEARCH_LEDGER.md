# PS-L026 search ledger

| date | attack | region / parameters | method | outcome | files |
|---|---|---|---|---|---|
| 2026-10-03 | A1 baseline | S4 Tables 1-3, scv = 1, omega = 0.5, 40 and 41 clients | Poisson-depletion chain, float + L-BFGS-B | reproduced with 41 clients (F01) | work/A1_poisson_chain/ |
| 2026-10-03 | A2 float sweep V1 | n = 3..15 x 15 omega in [0.01, 0.99] | L-BFGS-B, 3 starts, complex-step gradient | 195 optima, 0 dome violations, max KKT residual 1.1e-8 | work/A2_float_sweep/sweep_V1.jsonl |
| 2026-10-03 | A2 float sweep V2 (superseded) | n = 3..12, larger grid, 79 rows | as above, with overtime branch bug | discarded | sweep_V2_SUPERSEDED_overtime_branch_bug.jsonl |
| 2026-10-03 | A2 float sweep V2 | n = 3..10, wW = 1, wI in {0, 0.2, 1}, wO in {0.2, 1, 5, 25}, T/n in {0.6, 0.8, 1.0, 1.2} | L-BFGS-B, 1 start (convex) | 384 optima, 0 violations, max KKT 1.3e-7 | work/A2_float_sweep/sweep_V2.jsonl |
| 2026-10-03 | A3 certification | all A2 V1 and V2 instances | arb Krawczyk + hyper-dual Hessian + convexity | 579/579 certified DOME (F02) | work/A3_certify/ |
| 2026-10-03 | A4 large-n plateau | (20, .5), (20, .05), (25, .5), (30, .9), (30, .02) | A2 + A3 | certified DOME, monotone plateau approach (no oscillation) | work/A4_large_n_plateau/ |

Dead / not worth repeating: dense weight grids of V1 for n <= 15 (smooth, uniform margins); a float search for
counterexamples in V1/V2 at these sizes.
Not yet explored: parametric (interval-in-omega) certificates; n = 3 symbolic proof; non-exponential services
(Erlang/hyperexponential: same chain idea with phases); no-shows (Hassin-Mendel p < 1, where end-of-day zero gaps
appear and "zig-zag" may be possible); unpunctual customers.
