# F07 Pre-registered M5 (internal consistency): two of the three included papers' printed statistics are inconsistent with the report-level margins they print

Opportunity: PS-L068 · Date found: 2026-10-04 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
Observed, computed in exact rational arithmetic (`verification/integrator/m5_exact_interval.py`). For a hypothesised
drug total D (= a+b) and total N, the cell c implied by the printed ROR is c = a(N−D)/(ROR·(D−a)+a). Taking the
printed ROR's rounding interval [ROR−0.005, ROR+0.005] gives an exact interval for the predicted PRR, and an
approximate (201-point grid) set of predicted Woolf ROR CIs. A hypothesis is called compatible when the prediction
meets the printed value's rounding interval (±0.005).
* PMID 40773444 (osilodrostat; prints 1,078 ICSRs and 3,744 AEs; N not printed, scanned over 12M, 17M, 22M and 60M):
  - PRR form: D = 1,078 compatible 0/20 (predicted PRR 3–10% below printed, e.g. Nausea 2.89 vs 3.10);
    D = 3,744 compatible 20/20.
  - CI form (literal pre-registered M5): D = 1,078 compatible 0/20; D = 3,744 compatible 16/20 (S2.4 upper CI off
    by about 0.01 at every N scanned).
* PMID 40008128 (upadacitinib in IBD; Table 1 prints N = 7,037,004 reports, 37,822 PS reports, 1,917 IBD reports):
  with N = 7,037,004, D = 1,917 is compatible 0/5 under both forms, and D = 37,822 is compatible 0/5 under both
  forms. S5.2 example: predicted PRR 68.24–68.25 vs printed 69.39.
* PMID 40115262 prints no margins usable for M5 (n/a).
Interpretation (observed, not tested): in both papers the printed contingency statistics do not come from the
report-level fourfold table the paper describes. For 40773444 they fit a table whose drug total is its AE (report–PT
row) count. This is consistent with the implied-table inference in F03 and F05. The PRR/ROR ratio, not the CI width,
is what identifies D.

## Evidence
`verification/integrator/m5_exact_interval.py` and `.out` (50 PRR-form + 50 CI-form hypothesis×signal evaluations,
asserted). Inputs: `work/A1_pilot/extracted_signals.csv`. The paper margins are as quoted in F03 and in RT01 (Table 1
of 40008128).

## Verification
Independent of RT01's `verification/red_team_RT01/rt_implied_unit.py`, which uses mpmath point solutions. That check
reached the same conclusion, and the two agree on every point value they share (e.g. S5.2 68.25, S2.3 2.889). Both
checks were done by agents from the same extracted values. If extraction is wrong, both are wrong. The extraction was
checked by RT01 against the PMC XML for 40115262 only.

## Novelty
Inconsistency between printed margins and statistics is a "statcheck"-style check. RT01 found no such check applied to
pharmacovigilance papers (search level). Jiao et al. 2025 (L20) reports counting-unit heterogeneity from reading
methods sections, without recomputation. Novelty class (§10): correction of a published claim (internal-consistency
level) on 2 papers; not significant alone.

## Caveats and open questions
Different PRR conventions (e.g. a continuity correction, or excluding the drug from the background) could also
create a mismatch. Only the standard formulas in PREREGISTRATION §3 were tested. The PRR form of M5 was introduced by
RT01 after the outcomes were known. It extends the pre-registered CI form, so it is partly exploratory. Nothing here
concerns the safety of either drug.

## Red team
Source: `red_team/RT01_20261004.md` C2, which computed M5 first and flagged its omission. This finding implements
RT01's required correction 2.

## Provenance
claude/jolly-faraday-koc9k0 (integrator), 2026-10-04. From `verification/integrator`, run
`python3 m5_exact_interval.py`. Private.

## Promotion
Not promoted. It is the cheapest next test: M5 needs no FAERS download (see STATUS next gate).
