# PS-L041 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-03 (run claude/jolly-faraday-hmxakl, high-ceiling probe agent)
- Did: created the folder; re-read OEIS A357269, A357271 (+ revision history), A351413, A069156, A368419, A069124 and
  the Ong et al. 2025 instance file; arXiv API and web searches (deep_dive §2 written before the search compute).
  Wrote two definition-level counters (brute force; Gale-Shapley + rotation lattice), rebuilt and recounted every
  published instance; wrote a C annealer (A1), a regular-group exhaustive search (A2), two CP-SAT models (A4).
  About 100 CPU-minutes in total on at most 2 cores (a few minutes on 3).
- Found: F01 baselines reproduced (all published counts match). F02 order 6: nothing above 48 (annealing, S3/Z6
  enumeration, CP-SAT K=49 UNKNOWN at 600 s). F03 order 7: instances with 85 and 83 stable matchings (> 81 published; 18 random-start restarts ended at 74-85).
  F04 order 9: instance with 388 (> 365 published), annealed from the published 365 instance. F05 regular-group
  enumeration. n = 8 (from G(8) = 268) and n = 11 (from 1690) runs found no improvement; n = 8 from a random start reached only 254 < 268.
  The lead record's n = 7, 9 bounds (71, 330) and its attribution of 3.55^n to KOW were wrong; corrected in lead.md.
- Commits / CI: none by this agent (orchestrator commits).
- Next: red team for F03/F04; then either a family search at n = 11, 13, 15 with a faster incremental counter, or an
  exact attack on M(6) (rotation-poset realizability; proof-logged SAT calibrated on M(5) = 16).

## 2026-10-03 ~16:20 UTC (claude/jolly-faraday-hmxakl, orchestrator after red team)
- Red team (separate agent; `red_team/RED_TEAM_REPORT_2026-10-03.md`): SURVIVES. Card, STATUS and level history updated
  by the orchestrator (correlated verification: same model family).
- Ladder 3 → 4; role exploratory probe; wave 2 follow-up (odd orders n = 11, 13) launched under kill criterion 4.
