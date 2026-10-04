# F06 openFDA (P1) vs FAERS ASCII with FDA deduplication (P2) on identical 4-quarter windows: close for single-ingredient drugs, far apart for levodopa combinations

Opportunity: PS-L068 · Date found: 2026-10-04 · Label: `OBSERVED_PATTERN` · Track(s): P, O

## Claim
On the Amendment-1.3 sub-windows (paper 40773444: 2023Q4–2024Q3; 40008128: 2023Q2–2024Q1; 40115262: 2023Q3–2024Q2),
with reference P2_contains (case level, FDA dedup over the window, deleted cases removed, primary suspect, whole-word
ingredient match on prod_ai with drugname fallback):
* Single-ingredient drugs (osilodrostat, upadacitinib; 10 signals): P1 with `receiptdate` gives a-ratio 0.77–1.04 and
  ROR-ratio 0.89–1.17; with the pre-registered `receivedate` a-ratio 0.70–1.14 and ROR-ratio 0.89–1.67 (the 1.67 is
  S5.1, a = 8 vs 7). Threshold agreement 10/10.
* Changing only the contingency unit from cases to report–PT rows (P2_rows) multiplies ROR by 0.93–0.97
  (osilodrostat) and 1.16 (upadacitinib, all 5 PTs); dropping deduplication (P2_nodedup) changes a by ×1.00–1.18 and
  ROR by ×0.80–1.03.
* Restricting upadacitinib exposure to IBD-indicated use (P2_indication) multiplies ROR by 1.9–5.1 relative to all
  upadacitinib use (background unchanged) — larger than any other single choice measured for this drug.
* Levodopa combinations (5 signals): P1 and P2 diverge strongly. Benserazide is never coded primary suspect in
  2023Q3–2024Q2 (0 PS, 204 PS-or-SS cases), whereas openFDA's activesubstance match (any role) returns 1,036 reports
  (receiptdate) with a-ratio 13.1–29.6 and ROR-ratio 3.2–9.5 versus PS-or-SS P2 (receivedate: 11.3–26.4 and 3.1–9.7). For carbidopa the pre-registered
  `generic_name.exact:"CARBIDOPA"` returns 235 reports versus 5,852 PS cases in P2 (a-ratio 0.000–0.006); even the
  tokenised openFDA match (3,834 reports) gives ROR-ratio 0.07–0.46.
Interpretation (observed, not tested): for these drugs the dominant sources of divergence are drug identification
(salt and combination naming, openFDA harmonisation coverage), role coding and cohort restriction, not deduplication.

## Evidence
`work/A3_agreement/pipeline_compare.csv` (154 rows), inputs `work/A4_P2_ascii/p2_counts_*.csv`,
`work/A2_P1_openfda/p1_subwindow_counts.csv`, `work/A2_P1_openfda/p1_subwindow_paper3_counts.csv`; raw zips hashed
in `work/A4_P2_ascii/zips.sha256` (kept outside the repo).

## Verification
`verification/verify_p2_streaming.py`: pure-Python streaming re-implementation (dict-based dedup, no DuckDB) agrees
on all 48 integers checked (N, drug total, event total, a for 12 signal×variant rows on two drugs); a perturbed
expectation is detected (negative control). `verification/verify_stats_scipy.py`: ROR and CI equal scipy's
odds_ratio(kind="sample") on 32 rows. Caveat: both P2 implementations share the same reading of the FDA rules
(DELETE files list CASEIDs; tie-break by largest PRIMARYID), so they are not independent on that point.

## Novelty
That openFDA is not deduplicated and differs from curated extracts is documented by openFDA itself and tool authors
(OpenVigil caveats). The quantitative per-choice decomposition on published signals is the audit's intended
contribution; on 3 drugs it is only an observation.

## Caveats and open questions
Sub-window deduplication cannot see later versions outside the window; P1 date semantics (first vs latest receipt)
differ from FAERS quarter membership (version receipt); openFDA snapshot last_updated 2026-07-30.

## Provenance
claude/jolly-faraday-koc9k0, 2026-10-04. From work/A3_agreement: `python3 pipeline_compare.py`.

## Red team
Source: `red_team/RT01_20261004.md` (verdict SURVIVES_WITH_CORRECTIONS); integrator response `red_team/INTEGRATOR_RESPONSE_20261004.md`.
* RT01 confirmed the indication-restriction multiplier exactly (1.95, 3.20, 4.45, 4.64, 5.07) and re-derived all P2
  counts behind this finding with independent awk code (55/55 integers), sharing the same reading of the FDA dedup
  rules (independent in code, not in specification).
* Prior art for the topic: "Investigating the accuracy of the openFDA API using FAERS" (L21, snippet only,
  authors/year UNVERIFIED) and openFDA/OpenVigil caveats. Any novelty statement for F06 waits until L21 is read.

## Promotion
Not promoted.
