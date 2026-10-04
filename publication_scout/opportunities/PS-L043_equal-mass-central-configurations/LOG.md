# PS-L043 log

Append-only. One dated entry for every run that touched this folder.

## 2026-10-04 run claude/jolly-faraday-ydip6g
- Did: created the folder. Novelty gate: S1 (MZ 2019) and S3 (Doicu–Zhao–Doicu) read in full, S4 (FoCM 2023
  abstract) read, author directory checked (cc-symmetric.pdf = S1), arXiv API (5 queries), Semantic Scholar citations
  of S1 (18), web searches. Wrote a numpy multistart CC solver and an arb (python-flint) Krawczyk certifier on an
  augmented system that removes the rotation; a Python interval branch-and-bound cost pilot for the reduced
  reflection-symmetric system.
- Found: F01 open as of 2026-10-04 (no n = 8 or symmetric-class rigorous listing found). F02 S1's lists reproduced:
  2, 4, 5, 9, 14 classes for n = 3..7, all 34 certified, all match S1's P values. F03 n = 8: 20 certified classes
  (18 numerically symmetric, 2 asymmetric = S1 App. A.3.1), equal to S3's non-rigorous 20; completeness not
  certified. F04 naive interval exclusion: n = 5 subclass 9e6 boxes / 539 s with large near-collision residue;
  extrapolated about 3e10 boxes per n = 8 subclass -> CPU-days in compiled code; not feasible here.
- Compute: about 0.4 CPU-hours, at most 2 cores.
- Commits / CI: none (orchestrator commits).
- Decision: PARK.
- Next: owner decision; if reopened, compiled B&B pilot for (a,p) = (6,1) against K2.
- 2026-10-04 red team (run claude/jolly-faraday-ydip6g): independent mpmath.iv Krawczyk certifier with a different
  rotation gauge (`red_team/rt_krawczyk_mpiv.py`, `rt_controls.py`): n = 3..8 54/54 certified, 334 P-enclosure
  pairs disjoint, 28/28 controls pass. 6 fresh literature routes, no collision. F04 label
  `INFEASIBLE_WITH_CURRENT_RESOURCES` -> `OBSERVED_PATTERN`. Level 2, label, PARK unchanged (PARK reason restated).
