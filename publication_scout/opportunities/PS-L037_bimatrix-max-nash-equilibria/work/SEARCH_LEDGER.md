# PS-L037 search ledger

| date | attack | region / parameters | outcome | where |
|---|---|---|---|---|
| 2026-10-04 | A1 exact enumerators (support enum + vertex enum, Fractions) | coordination 3x3, 4x4; S1 eq.(7) 3x6; dual-cyclic swap games 4x4, 4x5, 4x6, 4x7, 4x8, 6x6 | 7, 15, 13, 15, 17, 29, 31, 47, 75; identical sets; all nondegenerate | work/A1_exact_enumerator/validation_*.out |
| 2026-10-04 | A2 stable-set bound (CP-SAT, 2 cores) | simple 4-polytopes, 8 facets (37 types) | max 16, 3 types (= S1) | work/A2_stable_set_4x6/ssb_8facets_summary.out |
| 2026-10-04 | A2 | 9 facets (1142 types) | max 20, 39 types (= S1 Thm 9 proof) | ssb_9facets_summary.out |
| 2026-10-04 | A2 | 10 facets: hulls of all 162,004; the 30,911 with >= 32 facets solved | max 30 (3 types); none >= 32 -> 4x6 <= 29 | hulls.out, ssb_10facets_summary.out (3 min) |
| 2026-10-04 | A2-V independent SAT (CaDiCaL), own graph construction | 30,911 types, K=16; positive control K=15 on 3 types | UNSAT for all; SAT for the 3 controls | indep_sat_K16_all.out, indep_sat_K15_positive_control.out |
| 2026-10-04 | A2-C completeness: exact facet verification of all 162,004 hulls + pseudomanifold check | all | NOT COMPLETED: killed after ~34 CPU-min (over the 20-min cap) with no output; rerun next run | check_all_hulls.py |
| 2026-10-04 | A2-C pairwise distinctness of the 162,004 entries (WL hash + VF2 on collisions) | all | NOT COMPLETED: killed after ~34 CPU-min with no output (pure-Python WL hashing too slow); next run | distinct_types.py |
| 2026-10-04 | A3 hill climbing, integer payoffs 0..30, exact counts | 4x6 | NOT RUN (stopped to respect the 2-core cap; superseded by F03) | - |

Not tried / not feasible here: 4x7 (needs simplicial 4-polytopes with 11 vertices: not classified); 5x6, 6x6 (need
simple 5-polytopes with 11 facets / 6-polytopes with 12 facets: not classified); labelling search for F04's two
non-cyclic polytopes (needs a Q-side 6-polytope family).
