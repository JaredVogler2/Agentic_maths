# F02 FST 9-item instances reproduced exactly (goods 39/40, chores 44/43)

Opportunity: PS-L038 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
Computationally certified by exhaustive enumeration: for the FST goods instance (arXiv:2104.04977v2 §2), every agent
has MMS 40 and the best allocation gives min_i v_i(A_i)/MMS_i = 39/40 exactly; for the FST chores instance (§6) every
agent has MMS 43 and the best allocation gives max_i c_i(A_i)/MMS_i = 44/43 exactly.

## Evidence
`verification/instances_fst.json`, `verification/mms_exact.py` -> `verification/fst_repro.out`;
`reproduction/REPRODUCTION.md`.

## Verification
Two implementations (Python `itertools.product` + Fraction; C recursive evaluator with integer cross-multiplication in
`work/A1_soft_annealing/mms_sa.c`) agree. Each check enumerates 19,683 allocations (asserted). Negative controls:
14 run, 14 rejected (`verification/negative_controls.out`); red-team correction 2026-10-04: only the 12 mutation
controls are substantive; the 2 "wrong claim must be rejected" controls assert a tautology (claim + 1/den != r when
r == claim) and never exercise the verifier's MISMATCH path. Red-team independent numpy re-implementation
(`red_team/rt_2026-10-03c/rt_verify.py`, values re-transcribed from the FST PDF) reproduces both values. Correlated: both written by the same agent session.

## Novelty
Novelty class (§10): stronger or certified verification of a known claim (minor; FST give a hand proof for goods and
omit the chores details: "Further details of the proof are omitted").

## Caveats and open questions
FST's Theorem 3 (no larger gap at m = 9) and the 9-chore optimality were not reproduced.

## Provenance
Run claude/jolly-faraday-tnc5k0, 2026-10-03. Reproduce: `cd verification && python3 mms_exact.py instances_fst.json`.
Private.

## Promotion
Not promoted.
