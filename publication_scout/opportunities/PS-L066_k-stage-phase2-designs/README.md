# PS-L066 — Certified optimal and minimax K-stage single-arm phase II designs

Computational biostatistics only: exact operating characteristics of Simon-type multi-stage futility designs
(no patient data, no clinical recommendation, brief §3.2).

**Question.** For a single-arm trial with a binary endpoint, testing H0: p <= p0 against H1: p >= p1, a K-stage
futility design has cumulative stage sizes N_1 < ... < N_K and cumulative boundaries R_1 <= ... <= R_K; the trial
stops after stage k if the cumulative number of responses is <= R_k, and H0 is rejected only if the trial is never
stopped. The *optimal* design minimises EN(p0) subject to P_{p0}(reject) <= alpha and P_{p1}(reject) >= 1 − beta;
the *minimax* design minimises N_K, then EN(p0). Simon (1989) solved K = 2 exhaustively; Chen (1997) K = 3;
Chen et al. (JCGS 2026) used particle swarm optimisation (PSO) for K = 3, 4, 5 and state that exhaustive search
is infeasible for K >= 3. We certify optima for K = 4, 5 at the published parameter points.

**State (2026-10-05).** Ladder 5 · label `INDEPENDENTLY_VERIFIED_CANDIDATE` · decision GO (secondary).
- F01 `REPRODUCED_BASELINE`: Simon 1989, Chen 1997 (2 designs via PASS) and the JCGS K = 3 example reproduced; 96 K = 3
  searches certified.
- F02 `VERIFIED_FINITE_RESULT`: 108/112 JCGS Table S1/S2 searches certified (all 96 K = 4, 12/16 K = 5); published
  design = certified optimum in 73.
- F03: 35 published PSO benchmark designs strictly improvable (EN0 saving up to 7.42; K=5 p0=0.8 minimax N 31 -> 30). A separately written second search independently reproduces all 35 corrections.
- F04 `VERIFIED_FINITE_RESULT`: 5/8 published five-stage minimax designs beaten by the paper's own four-stage minimax
  designs (one vacuous look); search-free.
- All 112 published designs are exactly feasible (no alpha/power violations). The JCGS main text is now audited and explicitly allows degenerate designs in the unconstrained formulation; it describes the K=4/5 reported optima as best PSO configurations found numerically.

**Layout.**
- `lead.md` — lead record and §5 comparative-advantage paragraph.
- `deep_dive.md` — frozen statement, prior-art audit, pilot, scores, decision.
- `STATUS.md`, `LOG.md` — status, kill criteria, level history; dated log.
- `literature/LITERATURE_NOTES.md` — every source with inspection level; `literature/sources/` local copies
  (JCGS supplement + code from figshare, NCSS PASS ch.130 text, abstracts).
- `work/A1_exact_bnb/` — `README.md` (pruning-validity argument), `kstage.c` (branch-and-bound, float candidate
  generation), `kstage_p4.c` + `audit_p4.py` (P4 tolerance-gap audit), `certify.py` (exact rational decision),
  `run_batch.py` (all Table S1/S2 points), `results_C.jsonl`, `timeouts_C.jsonl`, `results_K3_grid.jsonl`,
  `simon_check.jsonl`, `summarize.py` → `summary_C.md`, `corrections.py` → `corrections.out`. Class U for K >= 4 not
  run yet.
- `work/A2_published_check/` — transcription and exact check of the 112 published PSO designs.
- `verification/` — `exact_eval.py` (two exact evaluators: DP and path enumeration) + `test_exact_eval.py`
  (published values, negative controls); `brute_force.py` (unpruned exhaustive search, integer arithmetic) +
  `compare_bruteforce.py`; `verify_results.py` (independent integer re-check of every certified design, the
  published design, and all one-step mutations; modes `C` and `K3`, with negative controls);
  `internal_consistency.py` (Table S2 vs Table S1, F04).
- `findings/F01_baseline-simon-chen-k3-reproduced`, `F02_certified-k4-k5-optima`, `F03_pso-table-designs-improvable`,
  `F04_table-s2-minimax-internal-inconsistency`.

**Reproduce (one core; about 65 min for the full class-C batch, seconds for the checks):**
```
cd work/A1_exact_bnb && gcc -O2 -o kstage kstage.c -lm
python3 ../A2_published_check/parse_tables.py && python3 ../A2_published_check/check_published.py
python3 run_batch.py C 4 && CERT_TIMEOUT=600 python3 run_batch.py C 5 && python3 summarize.py C && python3 corrections.py
cd ../../verification && python3 test_exact_eval.py && ./run_bruteforce_xcheck.sh && python3 compare_bruteforce.py \
  && python3 verify_results.py C && python3 verify_results.py K3 && python3 internal_consistency.py
```


## Publication package
- `literature/MAIN_TEXT_AUDIT_2026-10-05.md`
- `HARVEST.md`
- `manuscript/CERTIFIED_REANALYSIS_DRAFT.md`
- `expert_review/PRE_SUBMISSION_REVIEW_PACKET.md`
- `red_team/INDEPENDENT_REPLICATION_2026-10-03.md`
