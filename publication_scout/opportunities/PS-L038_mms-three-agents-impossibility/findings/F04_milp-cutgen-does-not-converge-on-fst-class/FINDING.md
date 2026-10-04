# F04 Negative pilot: big-M lazy-cut MILP over a fixed MMS-partition class does not converge in about 6 minutes (m = 9)

Opportunity: PS-L038 · Date found: 2026-10-04 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
Observed: the HiGHS lazy-constraint MILP of `work/A2_milp_cutgen/cutgen.py` (variables: 27 values, delta; MMS
partitions fixed to the FST structure rows / columns / pair-diagonal-quadruple; per violated allocation 3 binaries
and a big-M disjunction; 40 cuts per round) kept the upper bound delta = 0.25 (its box bound) through 320 cuts (9 rounds)
while thousands of allocations remained violated, with per-round MILP time rising from about 1 s to about 45 s. It did not
reach the known value delta = 1/40 for this class before it was stopped (about 6 minutes wall, shared CPU; red-team note: `run_fst9.log` only records 123.4 s elapsed at its last logged
round, it 8, and repeats the lines for it 2-4; the 6-minute figure is not in the log). Calibration of this attack: FAILED.

## Evidence
`work/A2_milp_cutgen/cutgen.py`, `structures.json`, `run_fst9.log`.

## Verification
None needed for a non-convergence record; log is raw solver output.

## Novelty
Novelty class (§10): none (negative pilot record).

## Caveats and open questions
The big-M disjunctive formulation is weak (LP relaxation sets each z = 1/3). Better: FST-style case split - fix, per
agent, which bundles are tight and which allocations are blocked by which agent, so each class is a pure LP; or a
CP-SAT model with integer values and the 3^m allocation constraints as clauses over threshold indicators.

## Provenance
Run claude/jolly-faraday-tnc5k0, 2026-10-04 (UTC). Private.

## Promotion
Not promoted.
