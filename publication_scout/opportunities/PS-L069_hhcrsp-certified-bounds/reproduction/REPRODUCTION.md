# PS-L069 reproduction

**Source and version.** Instances and best-known solutions: github.com/iolab-uniud/hhcrsp, commit
d4b8e9b76ef8fea99d608edb6d8876df50c9eca2 (2025-11-27), MIT; copied to `work/data/` (SHA-256 list in
`work/data/instances_sha256.txt`). Published values: Montemanni, Ceschia, Schaerf, EJCO 13 (2025) 100101, Tables 3-4
(full text read 2026-10-03). Definition: S1 Sec. 3 + IOLab validator `solution.py` (cost = travel/3 + total tardiness/3 +
max tardiness/3).

**Results reproduced.**
1. All 70 IOLab best-known solutions (sets A-G) are feasible under our independent exact-rational checker
   (`verification/check_solution.py`), and the recomputed costs match the MN-SA column of S1 Tables 3-4 to the printed
   0.1 (e.g. B6 464.622 vs 464.6; C1 943.728 vs 943.7; D1 1111.370 vs 1111.4; G1 1650.160 vs 1650.2). Output:
   `work/data/iolab_solutions_checked.txt` (70 lines, 70 FEASIBLE, 0 INFEASIBLE).
2. Set A (10 patients, 10 instances): CP-SAT (AddCircuit model, 2 workers), HiGHS (big-M MILP, 2 threads) and SCIP
   (same MILP, 1 thread) all report OPTIMAL with identical scaled integer objective on every instance; the optimum equals
   the IOLab solution cost exactly (e.g. A1 = 654596/3000 = 218.198667). `work/A1_cpsat_compact/results_A_mip.jsonl`. The 10
   CP-SAT solutions (`work/A1_cpsat_compact/sols/`) pass the checker.
   S1 does not report set A (it calls it not challenging); the comparison is with the IOLab best-known files.
3. B1 (25 patients): CP-SAT 2 workers 90 s finds 428.0967 (= BKS 428.1, which S1 proves optimal) but its LB is only
   274.72 (S1 used 12 threads for 1 h).

**Implementation.** `work/A1_cpsat_compact/hhc_model.py` (data scaled by 1000; scaling exactness checked on 1,531,354
numbers, all exact); `run_set.py` (resumable, JSONL checkpoint), `run_mip.py` (separate process: highspy 1.x and OR-Tools
9.15.6755 clash on HiGHS symbols in one process). Python 3.11, pyscipopt 6.2.1 (SCIP), 2 threads max. Hardware: shared
4-CPU container.

**Exact-arithmetic policy.** Checker uses `fractions.Fraction` built from the JSON decimal strings; models use integers
(scale 1000). MILP solver objectives are floating point; agreement is to < 1e-6 scaled units. Solver optimality claims are
not certificates (no VIPR / proof log) - they are cross-checks only.

**Discrepancies.** None found. Note that S1 Sec. 3 defines tardiness per *service* (both services of a double patient
count), as does the IOLab validator; our checker follows this, and the agreement on 70 solutions confirms it.

**Trust.** Strong enough to build on for upper-bound checking and small exact solves. Lower bounds on 25+ patients are far
weaker than the literature's at our compute.
