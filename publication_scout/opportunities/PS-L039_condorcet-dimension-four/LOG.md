# PS-L039 log

Append-only. One dated entry for every run that touched this folder.

## 2026-10-03 (automated pilot; orchestrator commits)
- Did: openness/competition check (arXiv API, Semantic Scholar, Crossref, web search, Epoch AI page); read
  arXiv:2604.19851v1 and arXiv:1402.4303v2 in full, 2608.27653 in substantial part. Wrote the definition-level CWS
  checker and confirmed Geist's 6x6 dimension-3 profile. Analysed the simplified dual LP of 2604.19851 §5.3.
  Built a branch-and-Farkas search with exact integer certificates and an independent tree checker; ran the k=2
  positive control, k=3 for m=5..8 (m=8 time-capped), and a cyclic-profile restricted search.
- Found: F01 open as of 2026-10-03; F02 baseline reproduced; F03 the §5.3 dual conjecture holds trivially
  (u*_k = 1/(k+1)) and does not imply anything about CWS (correction); F04 certified: dimension <= 3 for all
  profiles on <= 7 candidates; F05/F06: see findings (cyclic class; m = 8 general).
- Commits / CI: none by this agent (orchestrator commits).
- Next: see STATUS.md next gate.

## 2026-10-03 (continuation agent after usage-limit cut-off; orchestrator commits)
- Did: created `opportunity.json`; verified the cyclic trees with v1 and a fixed checker v2 (all m! full rankings,
  ranking-relabelling code path, mutations guaranteed to change the tree, explicit check of the m = 7 cyclic
  candidate); wrote F05 and F06; implemented orbit pruning of challenger maps under Stab(f) ∩ Stab(W) and evaluated
  it with Knuth's estimator (m = 7 calibration, m = 8 1000 probes); drafted the owner-decision note on F03 in STATUS.md.
- Found: F05 (cyclic m = 8, 9, 10 refuted; m = 7 cyclic dimension-3 profile); F06 (m = 8 general incomplete; orbit
  pruning estimated ~6x smaller tree, ~2.4e4 nodes). v1 cyclic checker's negative controls could draw a no-op mutation
  (m = 10, 11/12); not a checker defect.
- Compute: ~15 CPU-min, one core (checkers ~1 min, m = 7 estimator 1 min, m = 8 estimator 11.6 min).
- Did not touch F03/F04 FINDING.md (red team at work). No git operations.
- Next: STATUS.md next gate.
