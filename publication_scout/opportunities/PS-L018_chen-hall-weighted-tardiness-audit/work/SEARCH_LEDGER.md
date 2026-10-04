# PS-L018 search ledger

| date | attack | region explored | method | outcome | artifact |
|---|---|---|---|---|---|
| 2026-10-04 | A0 reading | all of arXiv:2609.28751v1 (Lemmas 1-7, Props 1-3, Thms 1-2, algebra (25)-(29)) | line-by-line re-derivation by hand (agent) | no gap found; only remark: Table 5 exponents are loose upper bounds (observed growth K ~ n^19, not n^28) | `deep_dive.md` §2-3 |
| 2026-10-04 | A1 exact solve, graph Deltas | all 17 graphs on 2-4 vertices (atlas) | generic C++ DP over (set, completion time) with exact LB pruning (UB = verified K) + SCIP time-indexed MIP + exact LP-dual LB | exact OPT = (29) for 17/17; SCIP agrees 17/17; (31) holds for all 40 kappa | `work/A1_reduction_audit/results/table_graphs_n{2,3,4}.jsonl` |
| 2026-10-04 | A1 general Delta (Prop. 2) | 40 random arrays on K_3 (Delta in [1,60]) + 12 on K_4 (Delta in [1,30]) incl. all-ones and all-max | same | 52/52 match | `results/table_delta_n{3,4}.jsonl` |
| 2026-10-04 | A1 solver-reported range | all 34 graphs on 5 vertices; all 156 graphs on 6 vertices | SCIP time-indexed MIP (floating point) + canonical schedule check | n=5: 34/34 match (see SUMMARY for n=6) | `results/table_graphs_n5_scip.jsonl`, `..._n6_scip.jsonl` |
| 2026-10-04 | A1 canonical identity | all graphs n <= 6, every x in {0,1}^n (11 288 canonical schedules) | definition-level evaluation | (29) = (30) = definition cost in all cases | `results/canonical_sweep.txt` |
| 2026-10-04 | A1 DP at n=5 | path P_5 (50 jobs) | dp_exact3, 6 GB / 20 min cap | see `results/dp_n5_path_ubclaimed.txt` | K2 boundary |
| 2026-10-04 | A1 CP-SAT (dead end) | n=3 | interval model and time-indexed boolean model, 2 workers, 240-300 s | found optimum as incumbent but proved no useful bound (bound 1.2e7 resp. 0 vs 1.5e8); dropped as a certifying method | (not kept; `solve_cpsat.py`, `solve_ti.py` remain) |
| 2026-10-04 | A2 phase-grid exhaustive | N=1..4 all multisets of job types over stated ranges (about 14.0M instances) + random N=5,6,7 (420k) | C++ literal algorithm (Hungarian) + permutation optimum + per-phase permutation cross-check of Lemma 6 | 0 violations of (34), (35), 3/2-1/(2N), 3/2-1/(2q), Lemma 6; max ratio attains 3/2-1/(2N) for N=1,2,3 | `work/A2_phase_grid_audit/results/*.txt` |
| 2026-10-04 | A2 independent Python | Prop. 3 family N=1..9; 3000 random tiny instances with brute-force over all integer start vectors; argmax re-evaluation | DP matching, brute-force F* | family ratio = 3/2-1/(2N) exactly for N=1..9; 0 violations; 6/6 argmax agree with C++ | `results/python_reference.txt` |
