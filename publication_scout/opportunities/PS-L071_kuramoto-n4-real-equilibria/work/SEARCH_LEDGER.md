# PS-L071 search ledger

| date | space | method | budget | best (screen) | best certified | notes |
|---|---|---|---|---|---|---|
| 2026-10-03 | signed b, P = 0 | hill-climb on (#real, min |Im|), parameter homotopy | 3 runs x 2-3 min + 1 run 3 min seeded at 18 | 18 | 18 (F02) | remaining pair stays far from real torus |
| 2026-10-03 | signed b, free P | same | 3 runs x 4-4.5 min | 16 | not certified | harder space; seeding from 18 failed (homotopy start failure) |
| 2026-10-03 | b > 0, free P | same | 3 runs x 3-4.5 min | 16 | 16 (F04) | 4 endpoints at 16 |
| 2026-10-03 | b > 0, P = 0 | same | 1 run 2 min | 14 | 14 (exact, work/runs/posP0_s1_cert.out) | |
Dead approaches: none killed; local hill-climbing on the count is the weak point (F03 caveats).
| 2026-10-03 | signed b, free P | A3 CMA-ES on (#real, J = sum Im-theta over non-real pairs), C homotopy (work/A3_discriminant_search) | 172 308 (seeded F02, 180 s) + 224 240 (random restarts, 240 s) screened | 20 | 20 (A3 cert/fourth20_*, frustrated sign pattern; A+B+C) | 20 found in both runs |
| 2026-10-03 | b > 0, free P | A3 CMA-ES on (#real, J) | 155 085 (seeded F04, 180 s) + 212 240 (random restarts, 240 s) screened | 20 | 20 (A3 certificate_params.json: A, B, C, msolve; + 2 more) | near-uniform b ~ 4.08, tiny P; thin region |
| 2026-10-03 | signed b, free P | A3 Sobol, full solves | 20 599 screened (21 248 attempted) | 12 | - | uniform sampling never reaches >= 14 |
| 2026-10-03 | b > 0, free P | A3 Sobol, full solves | 17 924 screened (18 432 attempted) | 14 | - | |
| 2026-10-03 | signed b, P near 0 | A3 probe from F02 + (1+1) elitist keeping >= 18 | 83 965 screened | 18 (only at P = 0) | - | F02's 18 drops to 14 under |P| = 1e-3 (196/200 directions) |
| 2026-10-03 (4236np) | P = 0, signed and positive | A2: exact conic ∩ cubic reduction, 300k random samples + 180k hill-climb (A2); 10M samples + 3.07M hill-climb (red team) | see budgets | P = 0 max 18 (signed and positive) | 18 (F02, F07) | N_c − N_h ≤ 4 never violated; Conjecture C class-2 part open |
| 2026-10-03 (4236np) | signed / positive, free P | A3: Sobol (38,523 full solves) + CMA-ES on discriminant-aware objective; 886,361 screened evaluations | ~20 min, 2 cores | 20 | 20 (F05 + 3 more) | Sobol alone ≤ 14; CMA found 20 in 3 of 4 long runs |
| 2026-10-03 (4236np) | near-uniform positive, blow-up model | A4: local-model search + integer rounding | 35 min | 20 | 20 (F08 family) | P = 0 near uniform caps at 12 (model + exact) |
| 2026-10-03 (4236np) | K5 near-uniform | (1+1)-ES many-start Newton (not complete) | ~10 min | 38 | none | below LZBL ≥ 40; no claim |
