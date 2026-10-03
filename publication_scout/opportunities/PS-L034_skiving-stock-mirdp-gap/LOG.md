# PS-L034 log

Append-only.

## 2026-10-03 (workflow agent, no git operations; orchestrator commits)
- Did: openness/novelty gate (web, Crossref, Semantic Scholar, arXiv API); froze statement from Martinovic 2020;
  built exact rational SSP evaluator (column generation + IP recursion), independent certificate checker with CP-SAT
  proof, negative controls, evaluator cross-check; exhaustive search L in [3,16], n in [2,8]; 10-min annealing search.
- Found: MIRDP open; record in print 1.1795 (Kartak-Ripatti 2019), lead's "1.2" not confirmed; reproduced 43/42 and
  20/21 exactly; no gap > 1 in the exhaustive region (1,307,361 instances); annealing best 11/10 (certified).
  CPU used: about 26 CPU-minutes on one core.
- Commits / CI: none (orchestrator commits).
- Next: obtain record instance data; C++ dominance-cut search under the pre-registered 5 CPU-hour budget.
