# F03 Brute interval branch and bound for N = 7 is out of reach (cost probe, no signal)

Opportunity: PS-L083 · Date found: 2026-10-03 · Label: `INFEASIBLE_WITH_CURRENT_RESOURCES` · Track(s): P

## Claim
Empirical cost estimate (not a theorem). For a Schwartz-style divide-and-conquer proof in normalised spherical
coordinates (dimension 2N - 3), using a pairwise naive bound plus a first-order Taylor bound with a crude Hessian
norm bound, and excluding balls of radius sqrt(4 delta/lambda) around all normalised copies of the minimiser:
- N = 4 (5 dims) closes exactly with 0.71M (delta = 1e-2) to 1.59M (delta = 1e-8) boxes; the count grows only like
  log(1/delta).
- N = 5 (7 dims): exact BFS did not close after 4.3e7 boxes; stratified Knuth estimates 6e9 to 1.4e14 boxes,
  heavy-tailed.
- N = 6 (9 dims): about 5e10 boxes (small-frontier estimate).
- N = 7 (11 dims): about 1.2e13 (delta = 1e-4) and 1.9e13 (delta = 1e-6) boxes from small-frontier estimates. The
  N = 5 comparison shows these estimates undercount by 1-4 orders of magnitude, so read about 2e13 as a floor.
- The certified local box around the PBP is only r = 1.2e-5 (boundary gap 7e-14) with naive interval jets.
- The PBP's soft k = 2 mode (lambda = 0.0092 versus 0.25 for N = 5) drives the cost, which behaves like
  copies x (M/lambda)^(d/2).

## Evidence
`work/A1_branch_and_bound/` (`bnb.py`, `knuth_estimate.py`, JSONL outputs, README table). The estimator was
validated on N = 4 against exact counts: 710,864 vs 708,473 and 1,249,540 vs 1,249,139.

## Verification
The prototype uses float64 without directed rounding. It is a cost probe and certifies nothing. The Knuth estimator
is unbiased but heavy-tailed; the spread of the repetitions is reported.

## Novelty
Not a research claim. It records why the brute route is not worth a campaign. The successful route (three-point SDP
certificates on slabs plus a cap, S3/S4/S6) is already executed publicly.

## Caveats and open questions
Sharper bounds (Schwartz's energy estimates, Taylor models, symmetrisation) would cut the count by orders of
magnitude. They were not tried, because F01 makes the question moot.
What a full campaign would have needed: at about 7e4 boxes/s/core (float) and roughly 10 times slower with rigorous
balls, a floor of about 1e5 to 1e6 CPU-hours, realistically 1e6 to 1e8 if the N = 5 tail behaviour carries over.
GitHub Actions (20 jobs x 2 cores x 6 h = 240 CPU-h per wave) would need more than 400 waves. Milestones would have
been: M1 rigorous N = 5 reproduction; M2 a Taylor-model local certificate with r >= 1e-2; M3 sharded N = 7 runs.

## Provenance
Probe run claude/jolly-faraday-ajtslt, 2026-10-03, one core, about 25 CPU-minutes for A1. Reproduce:
`cd work/A1_branch_and_bound && python3 bnb.py 4 1e-6 1e-9 300 && python3 knuth_estimate.py 7 1e-6 100000 11 3`.

## Promotion
Not promoted.
