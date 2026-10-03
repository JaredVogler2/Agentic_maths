# PS-L024 search ledger

All runs 2026-10-03, branch claude/jolly-faraday-hmxakl (commit made by the orchestrator). Model and conventions:
`deep_dive.md` §1. "Violation" = strict violation of one half of the conjecture inside [1, M]².

| id | method | region / parameters | box, rule | criterion | outcome | files |
|---|---|---|---|---|---|---|
| S0 | float PI smoke test | B45, B46 (Thm 4.5 c.2 / 4.6 c.2 instances) | L=30 block | avg, α=0.1 | static priorities reproduced | `A1_float_policy_iteration/smoke.py` |
| S1 | random log-uniform sweep (float PI) | λ1∈[0.2,10], λ2∈[0.01,5], µ∈[0.2,20], β∈[0.01,10], h∈[0.01,10], K∈[0.01,30], p∈{0,¼,½,¾,1,U}; 300 draws, seed 1 | L=40 block, M=15 | avg | 26/300 with violations (some at tiny β, not re-checked for truncation) | `A3_sweep/pilot_sweep.py`, `pilot_hits.jsonl` |
| S2 | random draws from a grid of simple rationals (float PI) | λ1∈{1,2,3}, λ2∈{½,1}, µ∈{1,2,4,8}, β∈{¼,½,1,2,4}, h∈{1,2,4}, K∈{0,1,4}, p∈{0,½,1}; 1,500 draws each, seeds 11 (avg) and 12 (α=1/10) | L=30 block, M=8 | avg; α=1/10 | 102/1500 (avg), 106/1500 (α=1/10) with violation margin > 1e-6; all p values, both halves | `A3_sweep/grid_search.py`, `grid_avg.jsonl`, `grid_disc.jsonl` |
| S3 | exact PI + certificates | cases C1–C6, D1, D2, B45, B46 | L=14, 20, 30 block; L=20 SRT | avg, α=1/10, α=1/100 | 28 strict violations certified on truncated chains (F02–F04); baselines clean (F01) | `A2_exact_certification/*` |
| S4 | SRT convergence (float) | C1–C6 | SRT L=80,160,320 vs block L=40 | avg | SRT values converge to block values, O(1/L); C4@(2,7) still unsigned at L=320 | `A3_sweep/srt_convergence.*` |
| S5 | ZC&C online-appendix design (float PI) | λ1=3, K2=1, corners λ2∈{0,1}, µ1,µ2∈{4,12}, β1,β2∈{0.1,3}, p∈{¼,1}; h1,h2,K1~U[0.1,3], 100 draws/corner, seeds 1000+corner | L=40 block, M=10 | avg | see F05 | `A3_sweep/paper_design_sweep.py`, `paper_design.jsonl`, `paper_design.log` |
| S6 | exact truncation-error bound (discounted) | C1–C6, D1, D2 | L=14 and L=30 | α=1/10, 1/100 | see `verification/truncation_bound_L*.out` | `verification/truncation_bound.py` |

Dead ends / not done: Theorem 4.5/4.6 condition 1 (β = 0) baselines (unbounded station, outside the irreducibility
argument); the average criterion on the infinite chain (no bound yet); the Ayhan (2022) open question (text not
accessible).
