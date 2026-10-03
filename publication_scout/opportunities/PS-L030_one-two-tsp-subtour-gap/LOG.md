# PS-L030 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-03 (automated workflow run, novelty gate + pilot)
- Did: froze the conjecture from QSWV arXiv v3. Read CHP arXiv:2603.12995v5 in full: complete vertex lists to
  n = 16; old lists missed 1 class at n = 11 and 22 at n = 12; no 1,2-TSP content. Ran arXiv, Semantic Scholar and web
  searches (`literature/SOURCES.md`). Downloaded the CHP lists for n = 6..13 (bonndata v3.0, CC BY 4.0). Wrote
  `work/gap12.c` (exact subset mode, plus branch and bound) and `verification/check_small.py`.
- Found: gap_n = 16/15, 16/15, 18/17, 10/9, 11/10, 12/11, 13/12 for n = 6..12 over the complete lists, identical to
  QSWV Table 1. No class at n = 10..12 reaches 10/9. The independent checker passed (74 classes exhaustively,
  19 witness instances certified). About 38 CPU-min used on at most 2 cores; n = 13 not run (est. 75 CPU-min).
- Decision: PARK (comparative advantage 2, no MPU).
- Commits / CI: none by this agent (the orchestrator commits).
- Next: optional n = 13 threshold-10/9 run; red-team read of Mnich–Mömke full text.
