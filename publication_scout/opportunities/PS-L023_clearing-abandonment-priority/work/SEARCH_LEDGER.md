# PS-L023 search ledger

Every region, range, parameter set and method explored, with outcome. Normalisations: γ2 = 1 or µ2 = 1 (time unit)
and w2 = 1 (reward unit), both WLOG. "Domain" = box [0..N]² ∪ strips {min(n1,n2) ≤ 2, max ≤ L} unless stated.
All verdicts are exact (gmpy2 rationals) unless marked float.

| date | attack | region / parameters | domain | method | outcome |
|---|---|---|---|---|---|
| 2026-10-03 | A1 baseline | CGL Table 1 (3 vectors, 4-decimal rationals) | box 40² | exact DP + independent verifier | reproduced; first violations (1,3), (1,3), (10,1) (F01) |
| 2026-10-03 | A1 baseline | µ1 = µ2 = 1, γi ∈ {1/4,1/2,1,2,4}, w1 ∈ {1/2,…,3} (220 pts) | box 30² | exact DP | consistent with Theorem 1; 0 inconsistencies (F01) |
| 2026-10-03 | A1 grid G | γ1 = γ2 = 1, µ1, µ2 ∈ M13, w1 ∈ W15 + boundary points (3146 pts) | box 80², strips L = 800 | exact DP | see F02 |
| 2026-10-03 | A1 grid W | w1 = w2 = 1, γ2 = 1, µ1, µ2, γ1 ∈ M13 + boundary points (2496 pts) | box 60², strips L = 300 | exact DP | see F03 |
| 2026-10-03 | A1 grid O | µ2 = 1, µ1 ≥ 1, w1 ≥ 1, γ1, γ2 ∈ {1/8..8} + C2-boundary points (2487 pts) | box 60², strips L = 300 | exact DP | see F05 |
| 2026-10-03 | A2 bound | 6 parameter vectors with C1 false | strip (1, n ≤ 3000) | exact bound B(n) | necessity mechanism confirmed (F04) |
| 2026-10-03 | float scan | γ-common C1-boundary family, µ1 ∈ {1.1,…,20}, µ2/µ1 ∈ {1.01,…,10} (42 pts) | strip (1, n ≤ 20000) | float64 (screening) | Δ(1,n) > 0, ~n^{-min(α,2)} decay (F06) |
| 2026-10-03 | A3 random | see `A3_random_boundary_search/results/` | box 30² + strips 2000 (float), exact re-check | float screen + exact | see F06 |

M13 = {1/8, 1/4, 1/3, 1/2, 2/3, 3/4, 1, 4/3, 3/2, 2, 3, 4, 8}; W15 = {1/4, 1/3, 1/2, 2/3, 3/4, 4/5, 9/10, 1, 10/9, 5/4,
4/3, 3/2, 2, 3, 4}. Boundary points: the binding parameter set exactly at the (C) boundary and at relative slack
+1/1000, +1/100 (inside (C)) and −1/100 (outside (C)).

Dead approaches / not yet tried: proof of (ii) on the strips min(n1, n2) ≤ 1 for γ1 = γ2 (AZR Prop. 7 analogue); LP or
SOS certificates for all n (no attempt yet).
