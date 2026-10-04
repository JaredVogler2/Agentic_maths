# F08 Pilot outcome (restated after red team): 15/15 threshold agreement is uninformative; 1/15 strict (fortuitous); 7/15 not evaluable as comparisons of like with like

Opportunity: PS-L068 · Date found: 2026-10-04 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
Pilot of 3 papers and 15 signals. The paper-vs-pipeline headline comparison uses P1 (openFDA), as pre-registered.
* Raw pre-registered classes: 1 REPRODUCED, 14 QUALITATIVELY_REPRODUCED, 0 NOT_REPRODUCED.
* Restated by what was actually compared:
  - 15/15 threshold agreement (M4): uninformative, because the first-5-rows rule picks strong signals (F02).
  - 1/15 within the strict tolerance (S2.3): fortuitous, because P1 counts reports with any role while the paper
    counts report–PT rows (F03, F07); r_ROR = 1.226 against a 1.25 bound.
  - 2/15 not evaluable, exposure mismatch (S3.2, S3.4): P1 matched single-ingredient carbidopa (2,632 reports) rather
    than carbidopa/levodopa (41,173) (F04).
  - 5/15 with the paper's IBD cohort not applied, by design (S5.x, A1.5) (F05). With the cohort applied in the
    exploratory P2 run: CI overlap 5/5, ROR ×0.58–1.42, strict 0/5.
  - The remaining 7 signals (S2.1, S2.2, S2.4, S2.5, S3.1, S3.3, S3.5) are like-for-like up to role, unit or cohort
    differences. For the 4 osilodrostat signals, a-ratio ×1.09–1.19 and ROR-ratio
    ×1.28–1.31 (CI overlap 4/4). For the 3 benserazide signals, a-ratio ×2.40–4.86 and ROR-ratio ×2.61–2.70 (CI
    overlap 0/3).
* Deviations from the lead statement: the frame is 2025 only, and the headline uses openFDA rather than the quarterly
  files (F02, C4).
There is no reproduced baseline, so ladder level 2 is not reached.

## Evidence
`work/A3_agreement/p1_agreement.csv`, `work/A3_agreement/p2_paper5_full_agreement.csv`, findings F02–F07.

## Verification
RT01 recomputed all 32 P1 statistic rows in awk (0 mismatches) and reproduced the class counts.

## Novelty
None. This is a pilot outcome record. Novelty class: none.

## Caveats and open questions
n = 3 papers, so no inference is possible. The NOT_EVALUABLE / EXPOSURE_MISMATCH class does not exist in
PREREGISTRATION v1 and must be pre-registered in v2.

## Red team
Source: `red_team/RT01_20261004.md` C3 (headline overstated) and C4. The wording follows RT01's recommendation.

## Provenance
claude/jolly-faraday-koc9k0 (integrator), 2026-10-04. Private.

## Promotion
Not promoted.
