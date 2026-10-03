# PS-L044 search ledger

| date | attack | what ran | objects checked | outcome | files |
|---|---|---|---|---|---|
| 2026-10-03 | A0 float pilot | Newton + float Hessian at Wang's 5 classes | 5 | Morse indices 0,0,1,2,3 (float) | `A0_pilot_stability/` |
| 2026-10-03 | verifier self-test | `verification/re_check.py` (arb, 200-bit; Krawczyk on rotation-gauged (2N+1)-system; bordered-Hessian inertia by congruence + Gershgorin) | 7 (N=3: equilateral, collinear; N=4: square, triangle+centre, collinear; 2 perturbed negative controls) | equilateral idx 0, N3 collinear idx 1, square idx 0, N4 collinear idx 2; N4 triangle+centre FAILS Krawczyk because it is degenerate (float shape-Hessian eigenvalues -4,-4,0,0); both negative controls FAIL as required | `verification/selftest_output.txt` |
| 2026-10-03 | A1 ball cross-check | `A1_ball_crosscheck/certify_n5.py`: certify Wang's 5 classes, compare Delta with Wang's exact values, certified Morse index | 5 classes | all 5 PASS; Delta enclosures overlap Wang's values and are pairwise disjoint; certified indices pentagon 0, centred square 0, E- 1, E+ 2, collinear 3 | `A1_ball_crosscheck/certify_n5_output.txt` |
| 2026-10-03 | A1 float multistart | 4000 random starts, scipy hybr, seed 20261003 | 4000 starts, 4000 converged | exactly 5 distinct classes (Delta ~ 82.40, 801.56, 2347.84, 2384.19, 3125); NOT a completeness proof | same |

Not done (lead stopped for prior art, brief §8.5 short mode): homotopy continuation, N = 6, Krawczyk+exclusion completeness
proof. Completeness for N = 5 is supplied by Wang's exact Groebner/Sturm proof (script re-run by the openness agent)
and Faugere-Svartz 2012 (abstract only), not by this ledger.
