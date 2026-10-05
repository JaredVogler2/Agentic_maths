# PS-L066 publication harvest — 2026-10-05

Status: independently replicated computational result; main-text design-class audit complete.

| item | contribution | role |
|---|---|---|
| H1 | Exact/certified optimization for 108 of 112 published K=4/5 benchmark points in the stated unconstrained design class | **methods/result headline** |
| H2 | 35 published PSO benchmark designs are strictly dominated by certified feasible designs | **benchmark correction headline** |
| H3 | 5 of 8 published five-stage minimax rows are internally dominated by the paper's own four-stage solutions plus an allowed vacuous look | strongest simple diagnostic |
| S1 | Exact K=3 grid and reproduction of Simon/Chen baselines | validation |
| S2 | Exact branch-and-bound / pruning architecture making K>=4 certification tractable | methods contribution |
| S3 | four remaining K=5 unresolved rows | future completion, not a dependency of H2/H3 |

## Recommended paper unit

One computational-statistics methods/reanalysis paper:
1. define the exact K-stage design problem;
2. give the certificate-producing search and exact arithmetic verification;
3. validate against K=2/3 literature;
4. report certified K=4/5 benchmark optima;
5. identify dominated PSO rows;
6. highlight F04 as a search-free internal consistency check.

Do not split individual corrected rows into separate papers.

## Scope discipline

This is a design-computation result, not a clinical recommendation. The manuscript should say that the JCGS K=4/5 tables are heuristic PSO best-found designs; the new contribution is global certification/improvement in the stated mathematical class.
