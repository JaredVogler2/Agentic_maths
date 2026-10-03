# PS-L024 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-03 (claude/jolly-faraday-hmxakl)
- Did: created the folder; read Zayas-Cabán & Cochran (2023) in full (CC-BY PDF + online appendix) and froze the
  Section 5.1 conjecture verbatim; novelty gate (Semantic Scholar citations of ZC&C and of DKL 2011, OpenAlex until
  its budget ran out, arXiv abstracts of the Ayhan/Andradóttir/Down group 2025–2026, web searches; LAV 2013 read in
  full for Sections 1–3.3; DKL 2011 full text 403). Wrote deep_dive §1–2 before heavy compute. Built float PI (A1),
  exact rational PI with certificates (A2), sweeps (A3: random, rational grid, the paper's own appendix design), an
  exact truncation-error bound for discounted criteria (A4), and a stdlib substitution verifier with negative
  controls.
- Found: the conjecture is false as stated. F01 baseline reproduced; F02 p = 0 failure already in LAV 2013 (prior
  art); F03 certified violations for p ∈ {1/4, 1/2, 1}, both halves, both criteria, lifted to the infinite model for
  discounting (24/27 discounted claims); F04 a discount-only violation; F05 23.5% of the paper's design instances are
  non-monotone (float). Decision PARK after red team (low remaining value).
- Commits / CI: none by this agent (orchestrator commits). `python3 publication_scout/tools/build_index.py` run.
- Next: red team (model reading, coupling lemma, independent recomputation of C1/C2); optionally an average-cost
  infinite-state argument; Ayhan (2022) note text if the owner can fetch it.

## 2026-10-03 ~16:20 UTC (claude/jolly-faraday-hmxakl, orchestrator after red team)
- Red team (separate agent; `red_team/RED_TEAM_REPORT_2026-10-03.md`): SURVIVES. Card, STATUS and level history updated
  by the orchestrator (correlated verification: same model family).
- Ladder 3 → 4; status parked (deep_dive decision PARK; owner may request a short correction note).
