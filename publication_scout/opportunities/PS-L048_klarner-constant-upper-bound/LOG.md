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

## 2026-10-04 (claude/jolly-faraday-koc9k0, 04:21 UTC run — red-team integration)
- Did: integrated RT01 (`red_team/RT01_20261004.md`, verdict SURVIVES_WITH_CORRECTIONS). Fixed C1 in
  `verification/check_cert.py` (removed `sympy.nsimplify`; exact Rational -> Fraction with assertion; old version
  `check_cert_v1_preC1.py.txt`, old outputs `*_preC1.out`). Re-ran: discovery N = 18 and N = 14 (4.5100) outputs
  byte-identical before/after (376/0, 300/0); N = 14 (4.5096) 300/0; RT01 alternative N = 18 cert CRASH before ->
  PASS after; RT01 N = 20 cert PASS 414/0. Negative controls extended 9 -> 11 (slack-scale), 11/11 rejected for
  N = 14 and N = 18. Integrator count check: N = 20 cert counts = discovery counts (306/306) and splitting
  identities n <= 20 (100/100). C2 timing corrected (F05, deep_dive, ledger). Added F06 (λ ≤ 4.4922, N = 20,
  PROOF_DRAFT). Red-team notes added to F01-F05. No label downgrades.
- Decision: GO (ladder 3, secondary). Commits: none by this agent.
- Next: line-by-line read of Bui's Lemma 'full' appendix; second-algorithm counts n = 19, 20; N ≥ 22.

## 2026-10-04 finish run
Added a publication-facing note draft and a dependency-audit packet that isolates Bui's Lemma 'full' as the load-bearing hand-proof dependency. No ladder promotion: independent n=19,20 enumeration and proof audit remain required. The 4.4922 claim is explicitly kept conditional.
