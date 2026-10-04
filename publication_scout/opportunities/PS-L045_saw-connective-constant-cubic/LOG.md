# PS-L045 log

Append-only. One dated entry for every run that touched this folder.

## 2026-10-03 (claude/jolly-faraday-tnc5k0)
- Did: created the folder (randomized draw, never worked). Novelty gate: PT 2000 and Couronné 2022 read in full,
  Kim–Pinna 2025 relevant passages, arXiv API listing, web searches; Semantic Scholar/OpenAlex blocked (rate limits).
  Wrote the PT memory-k automaton with hyperoctahedral quotient (C++), integer Collatz–Wielandt certificates
  (upper and lower), a definition-level checker with negative controls, an independent Python window automaton, and a
  second C++ implementation (age-set states).
- Found: F01 openness; F02 PT Table 2 reproduced 16/16; F03 certified mu(Z^3) <= 79388253/2^24 = 4.7319086194
  (k = 16, 12,994,574 states, 117 s) below the published 4.7387 — §9.6 signal; F04 PT's 9-digit 2D value 2.679192495
  is below the certified mu(2,22) >= 2.6791925998; F05 k = 18 infeasible here (~2e8 states).
- Compute: about 0.4 CPU-hours, at most 2 cores. Large binaries (about 1 GB) moved outside the repo, SHA-256 in
  `verification/manifest_bin.sha256`.
- Second implementation (age-set C++) at k = 16 agrees exactly (states, nonzeros, bracket) and independently
  certifies rho <= 4.7319086790; it is algorithmically equivalent, so it is a code-level check only.
- Decision: GO (signal).
- Next: red team + algorithm-level independent re-derivation of F03; read Madras–Slade / Guttmann (2009); k = 18.

## 2026-10-04 (red team 2026-10-03c, independent agent)
- Did: fresh C++ builder (`red_team/rt_2026-10-03c/rt_build.cpp`; first-appearance canonicalisation, own hash, own
  exact i128 certificate) and a definition-level brute-force counter (`rt_brute.c`); re-read PT 2000 (PDF); literature
  search via web search + Crossref/OpenAlex.
- Found: the F03 certificate and superset argument survive (12,994,574 orbits, 53,163,324 nonzeros, P = 79388253
  reproduced; brute force = automaton for d=3 k<=10 n<=13 and d=2 k=8,12 n<=22). BUT prior art: MacDonald, Joseph,
  Hunter, Moseley, Jan, Guttmann, J. Phys. A 33 (2000) 5973 state a rigorous mu(Z^3) < 4.7114 (abstract), below
  4.7319. F01 openness refuted; F03 not an improvement. K1 met.
- Corrections: label CANDIDATE_CONSTRUCTION -> PRIOR_ART_COLLISION, status active -> parked, level 3 -> 2, role
  secondary -> none, F01 and F03 relabelled PRIOR_ART_COLLISION, signal withdrawn (STATUS.md, README.md,
  opportunity.json, F01/F03 FINDING.md, deep_dive.md §6, literature/sources.md S9).
- Report: `red_team/REDTEAM_2026-10-03c_cubic-k16.md`. Compute: about 0.3 CPU-hours, 2 cores.
- Decision: PARK (PRIOR_ART_COLLISION).
