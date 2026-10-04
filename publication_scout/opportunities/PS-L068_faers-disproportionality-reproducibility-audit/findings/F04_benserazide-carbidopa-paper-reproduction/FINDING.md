# F04 PMID 40115262 (benserazide vs carbidopa motor complications, Front Pharmacol 2025): direction reproduced, magnitudes not; cohort and naming choices dominate

Opportunity: PS-L068 · Date found: 2026-10-04 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
Signal set (Amendment A1.1, Results text): BSZ–Dyskinesia, CD–Dyskinesia, BSZ–On and off phenomenon, CD–On and off
phenomenon, BSZ–Freezing phenomenon (window 2004Q1–2024Q2).
* P1 (pre-registered; benserazide via activesubstance per A1.2, carbidopa via generic_name.exact): threshold agreement
  5/5 (all QUALITATIVELY_REPRODUCED), but a-ratio 0.06–4.86, ROR-ratio 0.90–2.70, CI overlap 2/5. The two carbidopa
  rows agree on ROR (×1.10, ×0.90) only because the exact name "CARBIDOPA" captures 2,632 reports against 45,430 for
  a tokenised match (exploratory P1x: ROR ×2.53 and ×1.87).
* The paper restricts exposure to oral use for Parkinson's disease without dementia/psychosis and does not state the
  background population of its 2x2 or a deduplication rule: these are the "undocumented analytic choices" the full
  study is meant to measure. The paper is not UNDER_SPECIFIED under the pre-registered definition (drug, PT and window
  are stated) but its exposure definition cannot be rebuilt in openFDA.
* P2 on 2023Q3–2024Q2 (exploratory variants): benserazide is never coded primary suspect in that window (0 PS cases;
  204 PS-or-SS cases); carbidopa has 5,852 PS cases (whole-word match), 4,826 with a Parkinson's disease indication.
  Whether the paper's "suspected" means PS only or PS+SS changes the BSZ exposure from 0 to 204 cases in a year.

## Evidence
`work/A3_agreement/p1_agreement.csv` (S3.x), `work/A2_P1_openfda/p1_counts.csv`,
`work/A4_P2_ascii/p2_counts_paper3bsz_2023Q3-2024Q2.csv`, `work/A4_P2_ascii/p2_counts_paper3cd_2023Q3-2024Q2.csv`.

## Verification
Stats cross-checked with scipy. P2 paper-3 counts not yet re-derived by the streaming verifier (only paper-2 and
paper-5 rows were).

## Novelty
No claim about either drug. Novelty class: none yet (pilot).

## Caveats and open questions
No P1 run on the paper-3 sub-window yet, so no pipeline-vs-pipeline numbers for this paper.

## Provenance
claude/jolly-faraday-koc9k0, 2026-10-04.

## Promotion
Not promoted.
