# Search ledger PS-L069

| date | query / source | tool | result |
|---|---|---|---|
| 2026-10-03 | "Mankowska Meisel Bierwirth home health care instances github" | WebSearch | no relevant hit |
| 2026-10-03 | "home health care routing scheduling synchronization Mankowska benchmark optimal solutions lower bounds 2025" | WebSearch | found S1 (EJCO 2025, Uniud PDF), S3 (ITOR MN-SA PDF) |
| 2026-10-03 | S1 reference [25] -> git clone github.com/iolab-uniud/hhcrsp | git | instances + 70 solutions + validator (MIT) |
| 2026-10-03 | git clone iolab-uniud/hhcrsp-toolbox, afkummer/hhcrsp-dataset-2021 | git | no BKS/LB table |
| 2026-10-03 | Reula et al. title search; Southampton eprints 502618; Unpaywall; Crossref TDM link; ScienceDirect pdfft; CORE | WebSearch/curl/WebFetch | all blocked (403/401/400/429); abstract only |
| 2026-10-03 | Semantic Scholar: citations of S1 (9) and S4 (3) | API | no newer exact Mankowska work by title |
| 2026-10-03 | air.uniud.it/handle/11390/1321406 | curl | unified formulation ITOR paper (S2), full text downloaded |
| 2026-10-03 | "branch-and-price home health care synchronization Mankowska instances optimal 2025 OR 2026" | WebSearch | nested B&P arXiv:2407.06215 (robust variant, different problem); no Mankowska closure |
| 2026-10-03 | "Mankowska instances B6 OR B9 OR B10 optimal ... 2026" | WebSearch | nothing |
| 2026-10-03 | Pilot A1: CP-SAT compact (AddCircuit) + big-M MILP (HiGHS, SCIP) on set A (10 inst., 120 s cap) | local | all 10 optimal, 3 solvers agree, = IOLab BKS |
| 2026-10-03 | Pilot A1: CP-SAT 2 workers 90 s on B1 | local | UB 428.0967 (= BKS), LB 274.72 (weak) |
| 2026-10-03 | Pilot A1: CP-SAT 2 workers 450 s each on B6, B9, B10 | local | see results_Bopen_cpsat.jsonl |
