# PS-L048 log

## 2026-10-04 (claude/jolly-faraday-koc9k0, run started 04:21 UTC)
- Did: novelty/competition gate (Bui 2511.00461 v1/v2 full text + TeX, 2412.20143 full, Barequet–Shalah 1906.11447
  Sec. 4.1/App. A, BRS polyiamonds Sec. 1-2, arXiv API date-sorted searches, web searches); reproduced Bui's three
  bounds exactly; Redelmeier enumeration n ≤ 18 with 19 neighbourhood-type counts; finite check of Bui's lemmas;
  exact-initial-terms variant with rational certificates and an independent sympy checker; negative controls.
- Found: F01 open as of 2026-10-04 (competition HIGH); F02 baselines reproduced (Bui's 17-type system threshold
  ≈ 4.52354); F03 no violation of Bui's inequalities for n ≤ 18; F04 certified λ ≤ 4.4980 (N = 18) and ≤ 4.5096
  (N = 14), conditional on Bui's Lemma 'full'; F05 trend ~0.003 per extra term. Decision GO (ladder 3).
- Commits / CI: none by this agent (orchestrator commits).
- Next: red team F04 (argument + counts), second-algorithm counts for n = 13..18, TM counter for N ≥ 20.
