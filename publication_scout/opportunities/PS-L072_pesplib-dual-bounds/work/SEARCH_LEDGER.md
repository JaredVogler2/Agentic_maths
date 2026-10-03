# PS-L072 search ledger

| date | attack | instance(s) | parameters / range | outcome | files |
|---|---|---|---|---|---|
| 2026-10-03 | A0 solution checking | BL1 (2 files), BL2, BL3, BL4, R1L1 best published solutions | own checker (integer, BFS potentials) + official verification.cpp (C++98) | all 6 objectives reproduced exactly; BL files omit all zero-weight activities (BL1: 2,056 of 7,985), official verifier then reports 2,056 edge and 2,119 cycle infeasibility lines on BL1 while own checker with zero-weight completion accepts | `verification/check_solution.py`, `work/A0_official_verifier/` |
| 2026-10-03 | A1 Lagrangian cycle decomposition, projected supergradient | BL1 | fundamental cycles of Kruskal trees keyed by cap / w / cap*(w+1); 1 iteration each; then key w, 120 iterations, eta0 in {5,50,500}, decay 0.98 | best float LB 70,439 (eta0=5) vs best known 4,252,778: dead end as implemented (fixed cycle family, slow ascent) | `work/A1_cycle_lagrangian/` |
| 2026-10-03 | A2 cutting-plane LP, simple cycle inequalities, HiGHS 1.15.1 | BL1 (900 s), R1L1 (840 s) | separation on fundamental cycles of MST w.r.t. current LP slack (+ random perturbation), seed 1 | see F04 for certified values | `work/A2_cycle_cut_lp/` |
