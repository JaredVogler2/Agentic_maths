# PS-L040 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-09-27 (earlier program, branch claude/relaxed-euler-glw42o; summarised at import)
- Did: deep dive + pilot (9554/6071), baseline reproduction, project PS-A03: enumeration of (graph, terminal) instances
  n ≤ 6, heuristic and exhaustive pattern search (≈ 2.1 CPU-hours), exact families, three checkers + orchestrator's
  fourth checker. Commits 1d15d3f8 … 6ab4279d, 6be6ad4d.
- Found: F01–F06. Kill criterion 2 met → PARKED by the orchestrator.

## 2026-10-03 (bootstrap step 4 import; branch claude/jolly-faraday-w0hui6; no commits by this session)
- Did: created this folder from templates; imported byte-identical copies from `origin/claude/relaxed-euler-glw42o` @
  `2d1b607cc92ba590d39d2550418a6dcfe65cea1c` via `git archive` (`work/README.md`); card, README, STATUS, lead,
  deep_dive, 6 FINDING.md. No PDFs on the branch for this project. One confirmatory web search (nothing new).
- Re-ran the cheap committed verifiers inside a pristine export (`verification/rerun_20261003/`, < 10 CPU-seconds):
  * `verify/check3.py` on the 8 certificates: 8/8 `agree=True`.
  * `verify_orchestrator/check_orch.py`: 9/9 MATCH (8 certificates + DFKM 1769/1126).
  * `code/certify_all.py`: "8 instances, 8 certified by >= 2 checkers in agreement, 0 not" (all three checkers agree).
  * `verify/mutation_tests.py`: 32 ok, FAILURES: 0.
  * `code/exact_family.py` for both specs: exact verification on (0, 1/10000] True; sup 4819/3062 and 1451/922;
    regenerated family/δ files byte-identical to the committed ones (6/6).
  * Not re-run: `code/exhaustive_fast.py` K5 search (needs `highspy`, not installed; attempt logged), long searches.
- Found: committed artifacts still verify as committed. Status stays parked, role none; ladder recorded as 3.
- Next: none unless the owner unparks (see README "Next gate").
