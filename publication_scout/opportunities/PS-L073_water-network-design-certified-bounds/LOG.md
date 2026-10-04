# PS-L073 log

## 2026-10-04 (claude/jolly-faraday-yp0iq0)
- Did: novelty gate (S1 full text, S2 full text, MINLPLib pages, Semantic Scholar citations, 5 web searches);
  downloaded MINLPLib waternd instances and reference points (CC-BY 4.0); wrote a .gms parser, an independent
  50-digit hydraulic feasibility checker, an exact content/co-content MICP + OA solver in HiGHS, and a one-shot
  fosspoly1 relaxation bound script.
- Found: pescara closed in MINLPLib (1,837,440.41), contradicting the lead's "open" status for that definition (F01);
  8 reference designs re-verified (F02); MINLPLib fosspoly1 points p1/p6/p7 violate head bounds by 5.2-7.2 m, and a
  2026 preprint's fosspoly1 UB 27,051 lies below S1's LB 27,269.65 (F03); HiGHS OA pilot too slow (F04).
- Decision: PARK (comparative advantage 2 < 3).
- Commits / CI: none by this agent (orchestrator commits).
- Next: owner tasks in README; on reopening, SCIP via pyscipopt for K2.
- Pilot numbers: shamir OA dual bound 418,000 after 16 MILPs / 1,283 s (optimum 419,000 not reached); fosspoly1 OA
  relaxation 25,670.64 after 1,200 s (no improvement on 27,269.65). About 0.75 CPU-hour used in total.
