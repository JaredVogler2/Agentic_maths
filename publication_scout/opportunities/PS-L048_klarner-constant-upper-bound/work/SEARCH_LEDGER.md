# PS-L048 search ledger

| date | region / parameters | method | outcome |
|---|---|---|---|
| 2026-10-04 | Bui 6-type and 17-type systems, hat from n = 1 | float threshold bisection | 4.6287, 4.52354 (Bui's 4.5238 is ~tight) |
| 2026-10-04 | 2-type system (2412.20143) with exact initial terms N <= 14 | float | 4.828 -> 4.754 (N = 14); not pursued (17-type is better) |
| 2026-10-04 | 17-type system, exact initial terms N = 1..18 | float scan + rational certificates | N = 14: certified 4.5096; N = 18: certified 4.4980 (4.4979 infeasible at N = 18) |
| 2026-10-04 | Redelmeier enumeration with 3x4 window histogram | C, one core | n <= 18 in 10.8 min; n = 19 est. 40 min, n = 20 est. 2.5 h (not run) |
| 2026-10-04 | independent recount | Python set-growth | n <= 12 agree |

Dead / not yet tried: new hand-derived neighbourhood types (needs human-checkable decompositions); transfer-matrix
counting of marked-pattern occurrences (next step); applying exact initial terms to a larger neighbourhood system.
| 2026-10-04 | (integrator) RT01 C2 correction | - | RT01's rt_enum.c did n <= 20 in 12.8 min on each of 2 cores; the 2.5 h estimate above applies only to redel_hist.c |
