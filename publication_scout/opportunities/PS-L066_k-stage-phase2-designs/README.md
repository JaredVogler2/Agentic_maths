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

**Layout.**
- `lead.md` — lead record and §5 comparative-advantage paragraph.
- `deep_dive.md` — frozen statement, prior-art audit, pilot, scores, decision.
- `STATUS.md`, `LOG.md` — status, kill criteria, level history; dated log.
- `literature/LITERATURE_NOTES.md` — every source with inspection level; `literature/sources/` local copies
  (JCGS supplement + code from figshare, NCSS PASS ch.130 text, abstracts).
- `work/A1_exact_bnb/` — `kstage.c` (branch-and-bound, float candidate generation), `certify.py` (exact rational
  decision), `run_batch.py` (all Table S1/S2 points), `results_C.jsonl` / `results_U.jsonl`, `summarize.py`.
- `work/A2_published_check/` — transcription and exact check of the 112 published PSO designs.
- `verification/` — `exact_eval.py` (two exact evaluators: DP and path enumeration) + `test_exact_eval.py`
  (published values, negative controls); `brute_force.py` (unpruned exhaustive search, integer arithmetic) +
  `compare_bruteforce.py`; `verify_results.py` (independent integer re-check of every certified design, the
  published design, and all one-step mutations).
- `findings/F01_…`, `F02_…`, … — one folder per recorded result.

**Reproduce (one core, minutes):**
```
cd work/A1_exact_bnb && gcc -O2 -o kstage kstage.c -lm
python3 ../A2_published_check/parse_tables.py && python3 ../A2_published_check/check_published.py
python3 run_batch.py C 4 && python3 run_batch.py C 5 && python3 summarize.py C
cd ../../verification && python3 test_exact_eval.py && ./run_bruteforce_xcheck.sh && python3 compare_bruteforce.py && python3 verify_results.py C
```
