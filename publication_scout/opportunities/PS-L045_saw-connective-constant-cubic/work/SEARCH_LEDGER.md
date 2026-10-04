# PS-L045 search ledger

| date | attack | region / parameters | outcome | where |
|---|---|---|---|---|
| 2026-10-03 | A1 PT memory-k automaton (Manhattan suffix trimming + hyperoctahedral quotient) | d=2, k=4..22 | mu(2,k) reproduced; certs; mu(2,22) in [2.6791925998, 2.6791927814] | work/A1_pt_automaton/RESULTS_SUMMARY.txt |
| 2026-10-03 | A1 | d=3, k=4..16 | k=16: 12,994,574 states; mu(3,16) in [4.7319084992, 4.7319086194] (exact certs) | same |
| 2026-10-03 | A1 | d=3, k=18 | NOT RUN: extrapolated ~1.7e8 states, ~13 GB with this implementation; machine shared (15 GB) | F05 |
| 2026-10-03 | V2 independent window automaton (Python) | (3,4),(3,6),(2,8),(2,10) | agrees (counts and rho) | verification/independent_window.out |
| 2026-10-03 | V3 age-set automaton (C++, separate code; per-vertex relevance) | (2,8),(2,12),(3,8),(3,12),(3,14),(3,16) [k=16: 1083 s, 3.6 GB] | identical state and nonzero counts (relevance set is always a suffix, so algorithmically equivalent); rho agrees | verification/indep_ageset.out |

Not tried: Couronné's "small bridges" simplification (applies in Z^3 per S2) and multiple-children choice; Alm's
method; disk-backed or compressed state store for k=18; tighter k=16 with extra-length states (S2 §4.3-4.4 analogues).
