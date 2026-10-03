# PS-L047 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-03 (claude/jolly-faraday-hmxakl, wave 2)
- Did: created the folder. Ran the novelty gate: read He 2026 (arXiv:2607.28810v2) in full, FP 2005 §§3, 6, 8,
  Csikvári arXiv v2 §§1, 4, and the FKLM 2008 intro, and searched arXiv and the web for work from 2023–2026
  (`literature/SOURCES.md`, `deep_dive.md` §2). Wrote `torus_rho.c`, which gives certified Perron-root intervals for
  FP's torus dimer transfer matrices (matrix-free product, directed rounding, Collatz–Wielandt bounds), plus the arb
  bound assembler `fp_bound.py` and the independent checker `verification/check_transfer.py` with 3 negative
  controls. Computed every torus with ≤ 25 sites plus (2,13), (3,9) and (4,7), using about 30 minutes of 2-core compute ((4,7) alone took 994 s and 4.2 GB).
- Found: per-site normalisation is the same in He, Csikvári, FP and FKLM. Best rigorous bounds are 0.441075 and
  0.452130. He's footnote 1 reports an unverified GPT-based improvement of the lower bound to 0.442851. F01: FP
  Table 4 reproduced (12 values), including the lower bound 0.3794013885. F02: the best certified FP lower bound is
  0.3808176864, a negative result. F03: on a heuristic estimate, reaching 0.441075 needs slab thickness 7–9 (≥ 2^49
  states). Decision: PARK, with A1 killed.
- Commits / CI: none (the orchestrator commits; no git in this run).
- Next: parked. Check for Csikvári/He preprints in 2027-04. If none has appeared, start an A2 pilot (Csikvári gap plus
  certified monomer-dimer pressure).

## 2026-10-03 ~18:35 UTC (claude/jolly-faraday-hmxakl, orchestrator)
- The scheduled red-team agent failed (platform session limit), so this folder has had no red team. The level stays at 2,
  supported by the reproduction F01. Because F02 is a negative result and the folder is parked, no promotion depends on
  a red team; a later run that reopens the lead runs one first.
