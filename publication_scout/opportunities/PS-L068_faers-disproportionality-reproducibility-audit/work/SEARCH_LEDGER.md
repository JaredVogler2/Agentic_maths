# PS-L068 search ledger

| date | what | range / parameters | outcome | where |
|---|---|---|---|---|
| 2026-10-04 | novelty searches (web + PubMed) | see literature/sources.md | no sampled, multi-paper, multi-pipeline recomputation audit of published FAERS signals found | literature/sources.md, findings/F01 |
| 2026-10-04 | pre-registration v1 + amendment 1 | sha256 in work/PREREGISTRATION.sha256 | frozen 04:29:41Z, amended 04:34:03Z, before any recomputation | work/PREREGISTRATION.md |
| 2026-10-04 | sampling | PubMed query (2025, PMC, FAERS + disproportionality) = 484 PMIDs, seed 20261004 | screened 5, included 3 | work/A1_pilot |
| 2026-10-04 | P1 openFDA full paper windows | 15 signals x {generic exact, wide}; + tokenized carbidopa (exploratory) | 1 REPRODUCED, 14 QUALITATIVELY_REPRODUCED, 0 NOT_REPRODUCED | work/A2_P1_openfda, work/A3_agreement/p1_agreement.csv |
| 2026-10-04 | P2 ASCII sub-windows | 2023Q2-2024Q3 (6 quarters downloaded, /tmp/claude-0/faers, sha256 in work/A4_P2_ascii/zips.sha256) | pre-registered exact prod_ai rule fails for salts/combination products; whole-word match agrees with P1 within a-ratio 0.70-1.14, ROR-ratio 0.89-1.67 | work/A4_P2_ascii, work/A3_agreement/pipeline_compare.csv |
| 2026-10-04 | implied-2x2 inference (exploratory) | 10 signals with a, ROR, PRR, chi2 printed | papers 40773444 and 40008128 appear to use report-PT rows as the unit | work/A3_agreement/paper_implied_tables.csv |
| 2026-10-04 | P2 full window, paper 40008128 (exploratory, Amendment 2) | 2019Q3-2024Q1, 19 quarters, 7,162,248 dedup cases | with IBD restriction ROR x0.58-1.56 of published, CI overlap 5/5; bug in deleted-list parsing found by verifier and fixed | work/A4_P2_ascii, work/A3_agreement/p2_paper5_full_agreement.csv |
| not yet | full-window P2 (2004Q1-2025Q4), P1 for paper-3 sub-window, IC/EBGM recomputation, negative controls | | | |
