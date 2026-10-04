# F03 PMID 40773444 (osilodrostat, PLoS One 2025): signals qualitatively reproduced; printed statistics imply a report–PT-row analysis unit

Opportunity: PS-L068 · Date found: 2026-10-04 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
Pre-registered signal set: the first 5 rows of the paper's Table 3 (Off label use, Fatigue, Nausea, Adrenal
insufficiency, Decreased appetite; window 2004Q1–2024Q3; primary suspect; FDA CASEID/FDA_DT/PRIMARYID dedup).
* P1 (openFDA, report level, any role, receivedate 2004-01-01..2024-09-30, generic_name.exact OSILODROSTAT;
  1,188 drug reports vs the paper's 1,078 ICSRs): a-ratio 1.07–1.19, ROR-ratio 1.23–1.31, CI overlap 5/5, threshold
  agreement 5/5. Classes: 1 REPRODUCED (Nausea: a 159 vs 148, ROR 3.91 vs 3.19), 4 QUALITATIVELY_REPRODUCED.
* Exploratory (not pre-registered): solving the paper's own a, ROR, ROR-CI, PRR and chi-square for the implied 2x2
  gives an implied drug total a+b of 3,415–3,970 for the five rows (fit residual ≤ 0.17%), which matches the paper's
  "3744 AEs" and not its 1,078 reports. The paper therefore appears to count report–PT rows, not reports, in the
  contingency table; this choice is not stated in the methods. The systematic ROR excess of P1 (×1.23–1.31) is in the
  direction expected from that choice (osilodrostat reports carry 3.47 PTs each on the paper's counts), but the size
  of the effect over the full window has not been measured (P2 was run on 2023Q4–2024Q3 only, where the row/case unit
  change moved ROR by ×0.93–0.97; see F06).
* Pre-registered P2 on the sub-window failed for this drug because of the salt name (F02).

## Evidence
`work/A1_pilot/extracted_signals.csv` (S2.1–S2.5), `work/A3_agreement/p1_agreement.csv`,
`work/A3_agreement/paper_implied_tables.csv`, `work/A3_agreement/infer_paper_tables.py`.

## Verification
ROR/CI cross-checked with scipy for all 32 P1 rows (`verification/verify_stats_scipy.out`). The implied-table fit is
numerical (least squares on printed, rounded values); the drug total is well identified through the CI width, the
event total and N are weakly identified and not used.

## Novelty
Not a claim about the drug. Novelty class: would count as "stronger verification of a known claim" only inside the
full audit.

## Caveats and open questions
P1 differs from the paper in role (any vs PS), dedup (openFDA latest version vs FDA rule), and date field; IC and
EBGM parts of the paper's signal criterion were not recomputed (Amendment A1.4).

## Provenance
claude/jolly-faraday-koc9k0, 2026-10-04. `python3 work/A2_P1_openfda/p1_openfda.py primary,wide` then
`python3 work/A3_agreement/agreement.py ../A2_P1_openfda/p1_counts.csv p1_agreement.csv` (from work/A3_agreement).

## Promotion
Not promoted.
