# PS-L078 search ledger

| date | attack | region explored | method | outcome | files |
|---|---|---|---|---|---|
| 2026-10-03 | A0 literature | circulant twisted states + ILP over connection sets | read S4 (Yoneda et al. 2021) | PRIOR ART: exactly this ILP was done; circulants cap at 0.6838. Not re-run. | literature/SOURCES.md |
| 2026-10-03 | A1 template model | step-graphon templates: m classes, masses p, densities W in [0,1], clique classes, phases phi | inner convex problem (LP + LMI, CVXPY/Clarabel) for fixed (p, phi); outer Nelder-Mead multi-start | see rows below | work/A1_template/ |
| 2026-10-03 | A1 bug | first runs of `outer2.py` | soft penalty mu + 20 g allowed trading negative gap for degree (values 0.746 were bogus); also full-space LMI never strictly feasible | runs discarded, kept in `work/A1_template/old_buggy/` for the record | work/A1_template/old_buggy/ |
| 2026-10-03 | A1 calibration | m=6, free masses, random starts, µ0 = 0.69, 15 restarts (300 s) | margin formulation (max class gap at fixed degree target), Nelder-Mead | FAILED calibration: best margin 4e−8 vs S7's 1.9e−5 at the same target; optima drift to the degenerate four-cluster ridge (phases ≈ kπ/2) | work/A1_template/runs3_m6_fm1_mu0.69_s21_rand.jsonl |
| 2026-10-03 | A1 search | µ0 = 0.6916; m = 6, 8, 10 (S7-seeded), m = 8, 10, 12 (four-cluster seeded), m = 8 (random); 300 s each | same | no margin ≥ 1e−6; best −6.5e−7 (m = 8 random) | work/A1_template/summary_runs3.json |
| 2026-10-03 | dead end note | soft penalty objective µ + κ·g | - | do not use: trades negative gap for degree | work/A1_template/old_buggy/ |
