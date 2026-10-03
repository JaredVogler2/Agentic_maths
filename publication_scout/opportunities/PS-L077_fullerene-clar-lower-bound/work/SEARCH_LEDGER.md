# PS-L077 search ledger

| date | attack | region explored | method | outcome | files |
|---|---|---|---|---|---|
| 2026-10-03 | A0 generation | all fullerenes v = 20..120 (buckygen 1.1, `-d`) | buckygen compiled from caagt.ugent.be zip | isomer counts match published counts (v ≤ 84, Fowler et al. Table 1; A007894 values recalled, UNVERIFIED_FROM_MEMORY beyond that) | `work/buckygen/` |
| 2026-10-03 | A1 CP-SAT | every isomer v = 20..70 (30 410 graphs), exact C(G) | Hansen–Zheng exact-cover model, `num_workers=1` | per-v histograms equal Witek–Podeszwa 2024 Table 1 (n = 52..70); minima equal Fowler et al. Table 1; violations at v = 44, 62, 68 | `work/A1_cpsat/out/` |
| 2026-10-03 | B brute force | every isomer v = 20..56 (2 753 graphs) | all disjoint hexagon subsets, networkx faces + Edmonds | agrees with A1 on every graph | `verification/crosscheck_small_56.out` |
| 2026-10-03 | A2 C engine, exact | every isomer v = 20..64 (11 620 graphs) | DFS over resonant sets + incremental blossom | agrees with A1 on every graph | `work/A2_cengine/crosscheck_vs_cpsat.out` |
| 2026-10-03 | A2 C engine, capped sweep | every isomer v = 20..112 | min(C, ⌈(v−20)/10⌉+1) exactly, list all with C ≤ ⌈(v−20)/10⌉ | violators v ≤ 80 only (8 graphs); none for 82 ≤ v ≤ 112 | `work/A2_cengine/out/`, `work/results/` |
| 2026-10-03 | witness pass | every isomer v = 20..112 (4 892 495 graphs) | clarbound `-w`, independent Python checker | every graph has a checked Clar cover with ≥ ⌈(v−20)/10⌉ hexagons | `work/A2_cengine/wcheck/` |
| 2026-10-03 | dead end | Python spiral ranking of all isomers (too slow for v ≥ 70) | replaced by `work/A3_spiral/spiralc.c` | — | — |

Not explored yet: v ≥ 114 (stopped for the time budget; v = 114 was started and killed, with no output kept); IPR-only sweep beyond v = 120;
the family 80:31924 (Ih) → 100:285913 (equality without a cyclic 5-cut) → 120:? ; a proof of C ≥ (v−20)/10 for
v ≥ 82.
