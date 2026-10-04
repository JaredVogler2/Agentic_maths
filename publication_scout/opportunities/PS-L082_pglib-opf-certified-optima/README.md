# PS-L082 PGLib-OPF v23.07 certified optima (small AC-OPF instances)

Status: **parked** · Ladder 2 · Label `REPRODUCED_BASELINE` · Tracks P, O · created 2026-10-04

**Question.** For small PGLib-OPF v23.07 instances (typ/api/sad), certify the global optimum with an exactly checked
lower bound and an interval-verified AC-feasible incumbent; explain inconsistent published gaps (case14_ieee__sad
3.89%).

**Outcome of the first block (2026-10-04).**
* F01 (`PARTIAL_PRIOR_ART`): Oustry (OJMO 2022) reports all PGLib v21.07 instances below 57 buses closed to 0.01%
  (incl. case14_ieee_sad); Oustry-D'Ambrosio-Liberti-Ruiz (PSCC 2022) already produce rational-certified SDP lower bounds
  (TYP). case14 sad data are identical in v20.07-v23.07.
* F02 (`OBSERVED_PATTERN`): the 3.89% is Table I of Iranpour & Narimani arXiv:2505.18435v1, a residual of a QC-based
  B&B stopped after 38 children; not a genuine inconsistency.
* F03 (`VERIFIED_FINITE_RESULT`, pending red team): exact-rational SDP lower bounds + Krawczyk-verified incumbents for
  case14_ieee (gap 8.1e-7), case14_ieee__api (6.3e-6), case14_ieee__sad (9.2e-4), case5_pjm (5.2e-2), case5_pjm__sad
  (1.2e-5); all consistent with published values.

Decision: **PARK** (see `deep_dive.md`). Code: `work/A1_pilot_case14/`. Sources: `literature/SOURCES.md`.
