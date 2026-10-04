# Integrator response to RT01 (PS-L068), 2026-10-04

Integrator: run claude/jolly-faraday-koc9k0, after RT01. No git commands were used. Only this opportunity folder was
written to.

| RT01 item | accepted? | action | before → after |
|---|---|---|---|
| Numbers (awk P2 55/55, stats 32/32, openFDA 9/9, sample redraw) | n/a (confirmation) | Recorded in STATUS, README and F06. | none |
| C1, screening error, 40115262 | Accepted, verified. The integrator fetched PMC11922873 XML (efetch, 2026-10-04): Table 4 has N, ROR (95% CI), IC and EBGM per PT for BSZ and CD, with values identical to S3.1–S3.5. | Corrected `work/A1_pilot/screening_log.csv` in place, with a note. Updated F02 and F04. | Signal source changed from "Results text (A1.1)" to "Table 4". No numeric change. |
| C2, M5 not computed | Accepted. | Re-ran it independently: `verification/integrator/m5_exact_interval.py`, written separately from RT01's code. It uses exact Fraction interval propagation of the ROR rounding for PRR, plus the literal pre-registered CI form. 100 evaluations, asserted. New finding F07. Red-team notes added to F03 and F05. F05 now gives the calibration ratios ×1.018, ×1.075 and ×1.56. | M5 was "n/a / not run" before. Now: osilodrostat D = 1,078 is compatible 0/20 (PRR form) and 0/20 (CI form), D = 3,744 is compatible 20/20 (PRR) and 16/20 (CI; S2.4's upper CI is off by about 0.01). Upadacitinib with D = 1,917 or 37,822 at N = 7,037,004 is compatible 0/5 under both forms. This agrees with RT01. One addition: under the CI form even D = 3,744 does not fit S2.4, so the AE-unit fit is good but not perfect. |
| C3, headline overstated | Accepted. | New finding F08. The headline is restated in README, deep_dive, SEARCH_LEDGER and opportunity.json. S3.2 and S3.4 are reclassified NOT_EVALUABLE (exposure mismatch). | "1 REPRODUCED / 14 QUAL / 0 NOT" became "15/15 threshold agreement (uninformative); 1/15 strict (fortuitous); 2/15 not evaluable; 5/15 cohort not applied by design". |
| C4, deviations from the lead statement | Accepted. | Disclosed in STATUS and F02. The v2 requirements now include the 2023–2026 frame and P2 as the primary pipeline. | none numeric |
| C5, stale caveats and significance evidence | Accepted. | F04 caveats fixed. The deep_dive significance evidence is corrected to like-for-like ranges (×1.28–1.31; ×0.58–1.42). SEARCH_LEDGER "not yet" row fixed. | The score stays 3. |
| Literature (Jiao 2025, openFDA-accuracy paper, Zenodo preprint, letter) | Accepted. | Added as `literature/sources.md` L20–L23. Cited in F01, F03 and F06. The integrator did not re-read them; their inspection levels are as RT01 reported. | none |
| Labels and ladder | Accepted. | F01 is kept with the qualifier. A downgrade is pre-committed if step 11 is not done next run. Ladder stays 1. | unchanged |

No RT01 refutation was rejected. RT01 found no software bug, so no pipeline re-run was needed. Its only computational
correction (M5) was carried out and verified as above.
