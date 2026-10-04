# PS-L027 search ledger

| date | attack / region | method | outcome | files |
|---|---|---|---|---|
| 2026-10-04 | baseline: Shmalo 64-state numbers | exact Fractions + mpmath + float spectral formula | reproduced (F03) | work/A0_baseline/ |
| 2026-10-04 | single damped mode e^{-dt}cos t, threshold in d | float bisection, c in (0,400] | d* = 0.133482 → cyclic family needs m >= 24 | work/A1_lighttraffic_search/cycle_scan.py |
| 2026-10-04 | single mode with phase phi, Bochner-feasible | float grid d in [0.10,0.25] step 0.001, phi in [-0.2,0.05] | max feasible d ≈ 0.190 at phi ≈ -0.19 | single_mode*.py/.out |
| 2026-10-04 | cyclic family m = 20..64, service det / Erlang-k (k=100..1000), c in [0.05,40] | float scan | det: m>=24; Erlang-1000: m>=25; k=400: 26; k=200: 27/28; k=100: 30-32 (m>=40 needs larger c-grid, not an absence) | cycle_scan.py |
| 2026-10-04 | general n=3 (30 restarts), n=4 (400), n=6 (263, time limit) | Nelder–Mead/Powell on rise over c-grid [0.05,200] (log) | no second-order reversal | search_n*.py/.out (n=3 run printed to terminal only: "best rise 0") |
| 2026-10-04 | general n = 19..24, all rates free, c1, c2 free | L-BFGS-B, numerical gradient, 2 restarts (n=24..18) and 25 restarts (n=19..23) from perturbed cycles | n=24 positive (3.7e-5 normalised); n<=23 only degenerate c2→c1 | grad_search*.py/.out |
| 2026-10-04 | non-uniform directed cycles n = 20..24 | L-BFGS-B + Nelder–Mead, 30 restarts each | n=24 positive (6.3e-5); n=20..23 none | grad_cycle.py/.out |
| 2026-10-04 | certificate m=24, eta=1/10000, c=29 vs 152/5, deterministic service | arb 256-bit + exact rationals + Shmalo Cor 2.4 | Δ = 1.0121e-5 > 0, eps <= 2^-22 (F04); U[0.995,1.005] eps <= 2^-23 | work/A2_certify/ |
| 2026-10-04 | certificate m=28, Erlang-200, c=164/5 vs 719/20 | exact rationals (fmpq) | Δ = 8.649e-5, eps <= 2^-19 (F04) | work/A2_certify/certify_erlang_exact.py |
| 2026-10-04 | certifier negative controls | swapped c, m=23, eta=1/1000, c1=c2 | all rejected | work/A2_certify/negative_controls_det.out |
| 2026-10-04 | 3-state second order, complex pair | sympy Bochner range; dense float scan; arb branch-and-bound (439 boxes) + analytic regions | proved (draft): D <= 0 (F07) | work/A4_three_state_second_order/ |
| 2026-10-04 | 4-state two-mode covariance family (complex pair d>=1 + one real mode, total Bochner) | 300 Nelder–Mead restarts | max D/K(0) = 5e-11 (numerically 0): no reversal | four_state_modes.py/.out |
| 2026-10-04 | 3-state finite traffic, v1 | truncated CTMC, fixed Nmax, mean load 0.3/0.6/0.9 | **INVALID**: spurious rises from truncation (top-k mass up to 0.19; peak load > 1). Kept as scan3_v1_TRUNCATION_ARTIFACT.out | work/A3_finite_traffic_small_n/ |
| 2026-10-04 | 3-state finite traffic, v2 | peak load 0.3/0.6/0.9 (<1), adaptive Nmax (top-k mass < 1e-13), Erlang-10, 25 log-spaced c in [0.03,30], 368 environments | no rise in 1104 cases (F08) | work/A3_finite_traffic_small_n/scan3.out |

Dead approaches: fixed-truncation CTMC scans with peak load ≥ 1 (artifact). Not tried: SDP/SOS lower bounds on
n; interval-arithmetic proof of the complex case; moderate-traffic search for n = 4..23.
