# PS-L038 log

Append-only. One dated entry for every run that touched this folder.

## 2026-10-03 (claude/jolly-faraday-tnc5k0)
- Did: created the folder (randomized draw; an earlier claim by run qmrszk expired without work). Read FST
  arXiv:2104.04977v2 in full, Ezra-Garbuz arXiv:2609.15085 via HTML, abstracts of Feige-Norkin, Hummel, Gölz,
  Gupta-Seetharaman, Qin; listed 114 Semantic Scholar citers of FST and the 40 newest arXiv "maximin share" three-agent
  papers. Wrote deep_dive §2 before compute. Wrote exact verifier, reproduced both FST instances, negative controls.
  Ran A1 (C annealing, ~0.2 CPU-h) and A2 (HiGHS lazy-cut MILP, ~0.1 CPU-h); runs spanned into 2026-10-04 UTC.
- Found: F01-F04. No instance below 39/40 or above 44/43.
- Decision: PARK (ladder 0 -> 2).
- Next: K1 calibration of a per-class LP / CP-SAT method at m = 9.
