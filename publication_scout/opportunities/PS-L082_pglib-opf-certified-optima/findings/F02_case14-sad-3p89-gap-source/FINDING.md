# F02 Source of the case14_ieee__sad 3.89% gap: a weak-B&B residual, not an inconsistency

Opportunity: PS-L082 · Date found: 2026-10-04 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
The figure comes from M. Iranpour, M. R. Narimani, "Scalable Global Optimization for AC-OPF via Quadratic Convex
Relaxation and Branch-and-Bound", arXiv:2505.18435v1 (24 May 2025; only version as of 2026-10-04), Table I row
"case14_ieee__sad 2776.78 | QC gap 23.69 | BB-QC gap 3.89 | 5.51 s | NLev 34 | NChild 38". The paper states no library
version; its AC objectives match the v23.07 BASELINE.md (case14_ieee__sad 2.7768e+03).
It is a method-specific residual (their B&B explored only 38 children), not a conflicting claim about the instance:
* the Shor SDP relaxation alone, certified here in exact rational arithmetic on the v23.07 file, gives
  LB = 2774.2849228 against an interval-verified feasible cost 2776.8398021, i.e. a certified gap of 0.0920% (F03),
  about 42 times smaller than 3.89%;
* Oustry (OJMO 2022) and the PowerModels QC-OBBT method report the same data closed to 0.01% (F01).
The paper's QC root gap (23.69%) also differs from the PGLib BASELINE QC gap (21.48%), which indicates a different QC
implementation, not different data. Status: observed by reading plus computation; no erratum-grade error identified
(the paper does not claim the instance is open).

## Evidence
`../../literature/2505.18435.txt` lines ~1050-1066 (Table I); `../../work/A1_pilot_case14/run_case14_ieee__sad.log`.

## Verification
Table row re-read from the PDF text extraction. The 0.092% figure rests on F03's certificate (exact Fraction arithmetic;
negative controls in `../../work/A1_pilot_case14/negative_controls.log`). Agent-only evidence: correlated.

## Novelty
Novelty class (§10): literature identification (explains a reported number; no new result).

## Caveats and open questions
We did not rerun the authors' code (not located); their termination rule is not stated in the text we read.

## Provenance
Run claude/jolly-faraday-7vsbpx, 2026-10-04. Private. No contact with the authors.

## Promotion
Not promoted.
