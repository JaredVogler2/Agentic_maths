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
