# F05 PMID 40008128 (upadacitinib in IBD, Front Pharmacol 2025): unrestricted pipelines miss by ×0.08–0.47 in ROR; adding the paper's IBD-indication restriction brings ROR to ×0.58–1.56 with 5/5 CI overlap

Opportunity: PS-L068 · Date found: 2026-10-04 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
Pre-registered signal set: first 5 rows of the paper's Table 4 (Semen discolouration a=5 ROR 363.83; Product residue
present 52, 70.12; High density lipoprotein increased 4, 55; Acne cystic 10, 31.35; Lipids increased 4, 29.37;
window 2019Q3–2024Q1; ASCII files; PS; dedup by CASEID latest; exposure = upadacitinib reports for IBD).
* P1 (pre-registered, unrestricted any-role openFDA): a-ratio 2.0–10.75, ROR-ratio 0.10–0.45, CI overlap 1/5;
  all 5 QUALITATIVELY_REPRODUCED (threshold agreement only).
* P2 full window (EXPLORATORY, Amendment 2; 19 quarters, 8,397,427 DEMO rows, 7,162,248 cases kept after FDA dedup
  and 95,177 deleted CASEIDs; 116 s on 2 threads):
  - all upadacitinib PS use (P2): a-ratio 1.6–10.5, ROR-ratio 0.076–0.47, CI overlap 1/5;
  - adding the paper's IBD-indication restriction (P2_indication: INDI pt ∈ {colitis ulcerative, crohn's disease,
    inflammatory bowel disease} on the upadacitinib DRUG row; 2,982 cases vs the paper's 1,917 reports):
    a-ratio 1.0–2.4, ROR-ratio 0.58–1.42, CI overlap 5/5; with report–PT rows as unit (P2_indication_rows, which F03's
    inference suggests is the paper's unit): ROR-ratio 0.65–1.56, CI overlap 5/5. Still 0/5 strict REPRODUCED.
* The paper's own implied 2x2 (exploratory inference) has a drug total of ≈ 3,900–5,100 rows and a background of
  ≈ 16–20 million rows, consistent with row-level counting of IBD-restricted exposure against all other rows.
Remaining gap (observed): our IBD exposure is 1.56× the paper's report count and "Product residue present" has 124 vs
52 cases. Candidate causes, none tested: indication matching (the paper used Medex_UIMA drug normalisation and does not
state its indication terms), dedup scope, quarter-file version differences (files re-downloaded today).

## Evidence
`work/A4_P2_ascii/p2_counts_paper5_full_2019Q3-2024Q1.csv`, `p2_meta_paper5_full_2019Q3-2024Q1.json`,
`work/A3_agreement/p2_paper5_full_agreement.csv`, `work/A3_agreement/p1_agreement.csv`,
`work/A3_agreement/paper_implied_tables.csv`.

## Verification
The full-window counts for P2 and P2_indication (40 integers) were re-derived by an independent pure-Python
streaming implementation (`verification/verify_p2_full_indication.py`). Its first run found a real bug in P2: the
2020Q1 deleted-case list has 26 tab-suffixed CASEIDs that DuckDB's trim() did not strip, so one deleted case was kept
(N 7,162,249 instead of 7,162,248). P2 was fixed (all whitespace stripped), all P2 runs and downstream tables were
regenerated, and the verifiers were re-run (see the .out files). The fix changed only N for this window; no a, drug or
event total changed. Stats cross-checked with scipy on the P1 rows.

## Novelty
No claim about upadacitinib. The observation that the published RORs are reproducible only after applying an
indication restriction that the 2x2 description in the paper does not make explicit is a reproducibility observation
on one paper.

## Caveats and open questions
Exploratory (not pre-registered for full-window P2). IC/EBGM parts of the paper's criteria not recomputed.

## Provenance
claude/jolly-faraday-koc9k0, 2026-10-04. From work/A4_P2_ascii: `python3 p2_ascii.py paper5_full_2019Q3-2024Q1
2019Q3,...,2024Q1 UPADACITINIB S5.1,S5.2,S5.3,S5.4,S5.5 "colitis ulcerative|crohn's disease|inflammatory bowel disease"`
(raw files from fis.fda.gov, hashes in zips.sha256).

## Red team
Source: `red_team/RT01_20261004.md` (verdict SURVIVES_WITH_CORRECTIONS); integrator response `red_team/INTEGRATOR_RESPONSE_20261004.md`.
* C2 (pre-registered M5, computed in F07): the paper's own Table 1 margins (N = 7,037,004 reports; 37,822 PS
  upadacitinib reports; 1,917 IBD reports) do not reproduce its printed statistics: with D = 1,917 or D = 37,822 the
  PRR implied by the printed ROR is incompatible with the printed PRR for 5/5 rows each (exact interval check; e.g.
  S5.2 predicted 68.24–68.25 vs printed 69.39). The printed statistics therefore do not come from the paper's own
  fourfold table, consistent with row-level counting.
* Calibration against the paper's own margins: P2 N 7,162,248 vs 7,037,004 (×1.018); P2 PS upadacitinib 40,648
  vs 37,822 (×1.075); P2 IBD 2,982 vs 1,917 (×1.56). Window and deduplication explain at most ≈×1.08, so the
  remaining exposure gap sits mainly in indication matching, not in dedup scope (listed above as an untested
  candidate; now unlikely to be the main driver).
* C3: under P1 the five S5.x signals were run without the paper's IBD cohort by pre-registered design (A1.5); the
  P1 ROR gap ×0.08–0.47 is a design difference, not evidence about the paper.

## Promotion
Not promoted.
