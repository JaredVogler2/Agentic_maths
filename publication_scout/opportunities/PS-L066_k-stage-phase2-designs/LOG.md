# PS-L066 log

Append-only. One dated entry for every run that touched this folder.

## 2026-10-03 (first session, cut off by a usage limit; no branch commits)
- Did: folder, lead record, literature audit (JCGS supplement + code from figshare read; main text 403), exact
  evaluators and tests, brute-force cross-check, B&B `kstage.c` + `certify.py`, Simon and K = 3 grid runs,
  transcription and exact check of the 112 PSO designs, class-C batch for K = 5 and most of K = 4.
- Found: all 112 published designs exactly feasible; first improved designs; K = 3 grid certified.
- Commits / CI: none.
- Next: finish K = 4 batch, verification, findings, decision.

## 2026-10-03 (second session)
- Did: let `run_batch.py C 4` finish (08:39:50 UTC; 96/96 certified); wrote the pruning-validity argument
  (`work/A1_exact_bnb/README.md`); found and closed the P4 tolerance gap (`kstage_p4.c`, `audit_p4.py`, audit of
  cheap rows); extended `verify_results.py` (K3 mode, negative controls) and ran all verifiers; wrote
  `internal_consistency.py`; probed first-stage restrictions at K = 5, p0 = 0.8; extra novelty searches; wrote
  F01–F04, STATUS, opportunity.json, deep-dive decision.
- Found: 108/112 Table S1/S2 searches certified; 73 published designs certified optimal; 35 strictly improvable
  (F03; up to 7.42 patients EN0; K = 5 p0 = 0.8 minimax N 31 → 30); 5/8 Table S2 minimax designs beaten by the
  paper's own Table S1 designs (F04, search-free); no feasibility errata; Chen 1997 (two accessible entries)
  confirmed optimal. No prior certified K >= 4 work found.
- Decision: GO (secondary). Ladder 0 → 4 (history in STATUS.md).
- Commits / CI: none (instructed: no commit/push).
- Next: JCGS main text (owner), independent second search (level 5), remaining K = 5 searches and class U.
