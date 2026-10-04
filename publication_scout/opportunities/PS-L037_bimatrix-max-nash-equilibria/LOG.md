# PS-L037 log

Append-only. One dated entry for every run that touched this folder.

## 2026-10-04 run claude/jolly-faraday-ydip6g
- Did: created the folder. Read arXiv:2609.24878 (S1) in full and arXiv:2411.12385v3 (S2, Thm 3); arXiv listing and
  API search for later work (none); Firsching 2017 classification statement. Wrote two exact equilibrium enumerators
  (support enumeration; best-response-polytope vertex enumeration) and an exact nondegeneracy check; built the
  dual-cyclic swap games of S1. Downloaded Firsching's polytope data (8, 9, 10 vertices) and computed the stable-set
  bound for every simple 4-polytope with 8, 9, 10 facets (CP-SAT), plus an independent SAT check.
- Found: F01 (open gate, high priority risk), F02 (all baselines reproduced, incl. S1's 39 types with bound 20),
  F03 (max stable-set bound over 10 facets is 30 -> 4x6 maximum = 29, matching S1 Conjecture 16), F04 (3 types reach 30).
- Compute: about 1.6 CPU-hours, at most 2 cores. Two completeness controls (exact check of all hulls; pairwise
  distinctness of the data) were killed unfinished at the time cap; A3 local search not run.
- Decision: GO (signal, §9.6).
- Next: red team F03; statement fidelity; owner decision on priority.

## 2026-10-04 run claude/jolly-faraday-ydip6g (red team)
- Did: red team of F03 (red_team/RED_TEAM_2026-10-04.md). Own exact C/GMP checker (chirotope facets, solver-free
  stable-set-pair test, canonical forms) over all 162,004 + 1,142 + 37 Firsching entries; own equilibrium enumerator
  for the 29-equilibrium game; negative controls; re-read S2 Thm 3 / Def 1 (artificial equilibrium counted); 5 arXiv
  API + 3 web searches + authors' data page.
- Found: all verdicts SURVIVES; completeness gaps closed (0 flagged, 162,004 distinct types); F04 scope corrected
  (types with 30-31 facets now covered; still exactly 3). Own checker v1 had 4 false DEGENERATE flags (affinely
  dependent 4-subsets), fixed and rerun.
- Compute: about 25 CPU-min, 2 cores.
- Decision: GO kept; ladder 3 -> 4; label VERIFIED_FINITE_RESULT kept.
- Next: level 5 blind replication (other model family / human); owner decision on priority.
