# PS-L032 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-09-27 (earlier program, branch claude/relaxed-euler-glw42o; summarised at import)
- Did: deep dive, pilots, project PS-A01: exact search, proof draft, certificates k = 3..40 (Python/GP/Node), red team,
  novelty audit, manuscript draft, expert packet, venue fit. Commits a994d6c7 … 4fff3eba, 17c6444b, 37ee31c2, b6df2e0b.
- Found: F01–F09 (see README). Novelty `OPENNESS_UNCONFIRMED`.

## 2026-10-03 (bootstrap step 4 import; branch claude/jolly-faraday-w0hui6; no commits by this session)
- Did: created this folder from templates; imported byte-identical copies of the PS-A01 material from
  `origin/claude/relaxed-euler-glw42o` @ `2d1b607cc92ba590d39d2550418a6dcfe65cea1c` via `git archive` (mapping in
  `work/README.md`); wrote card, README, STATUS, lead, deep_dive, 9 FINDING.md files. No PDFs on the branch for this
  project. Two confirmatory web searches (nothing new; deep_dive §2).
- Re-ran the cheap committed verifiers (`verification/rerun_20261003/`, 1 core, ≈ 3 CPU-minutes total):
  * `certify.py` floor/ceil: ALL 38 CERTIFICATES VERIFIED ×2 (floor output identical to committed `certify_py_output.txt`).
  * `certify.mjs` floor/ceil: ALL 38 VERIFIED ×2 (Node BigInt + counting DP; differs from committed `certify_js_output.txt`
    only in the final summary line, because the committed output predates the DP cross-check).
  * `find_first.py 3 40 floor|ceil` (15 s each): regenerated ceil certificates identical; floor identical after dropping
    the later-added `convention` key (38/38 records).
  * `exact_threshold.py` 3–12 (F), 13–40 (F), 3–40 (C): outputs identical to committed. `lemma_checks.py 60 40`: ALL
    LEMMA CHECKS PASSED, identical. `narrow_reading.py 3 40`: identical.
  * Not re-run: GP scripts (PARI/GP not installed), red-team replication logs, pilot long runs.
- Found: committed artifacts still verify as committed. Ladder recorded as 7 (was 10 on the branch) because levels 8–9
  are not met.
- Next: human reads Chang–Chen–Hwang 2002 / Zhu–Yao–Kuo 2012 / Kuo–Zhu 2012 ch. 8; then CI gate.
