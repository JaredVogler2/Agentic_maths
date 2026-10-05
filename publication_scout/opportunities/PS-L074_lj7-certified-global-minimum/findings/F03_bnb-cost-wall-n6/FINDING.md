# F03 Pair-interval B&B cost grows ~500x per added atom; N = 7 extrapolates to ~5,000 CPU-hours (negative)

Opportunity: PS-L074 · Date found: 2026-10-04 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
With the A1 bound family the node counts are as follows. The family is:
- exact pair squared-distance ranges with r_12-clipping;
- the recursive subset bound using certified V*_{N-1}, V*_{N-2} lower bounds;
- gauge fixing as in `verification/SPEC.md`;
- an optional mean-value bound.

Node counts at equal eps (target = CCD value - eps):
- eps = 0.5: N = 5 -> 6 grows 455x (1.82e5 -> 8.29e7).
- eps = 0.3: N = 5 -> 6 grows 532x (4.25e5 -> 2.26e8).
- At N = 5, going from eps = 0.3 to 1e-3 multiplies the count by 280x. eps = 3e-4 did not close in 600 s.
- N = 7 at eps = 1 (exploratory, with L1 taken from S1's BARON V*_6): not closed after 1.5e9 nodes (731 CPU-s), so the N = 6 -> 7 factor at eps = 1 is > 198.

Extrapolation (assumption-laden, see deep_dive.md §3): an N = 7 eps = 1e-3 certificate needs ~3e13 nodes, about
5,000 CPU-hours (range ~1e3-6e4). An exact (neighbourhood-closed) certificate has a similar order of cost.

The measurements are observed; the extrapolation is an estimate, not a result.

## Evidence
`work/A1_interval_bnb/runs_N5.txt`, `runs_N6.txt`, `runs_N7_probe.txt` (verbatim logs; deterministic, single core).
Ablations in the same files:
- Subset bound: 9.3x at N = 6, eps = 1.
- Mean-value bound: -28 % at N = 5, eps = 1e-3.
- Leaf-energy histogram at N = 5, eps = 1e-2: 90 % of leaves have a centre energy >= 0.1 above target, so the bulk
  cost is bound looseness away from the minimiser.

## Verification
Node counts are search-side measurements and need no certification. They are consistent with two independent
literature data points:
- S1: BARON + convex envelopes, N = 6 / N = 5 time ratio 588.
- S3 (full text): an independent interval B&B, 1.5-2.0e6 nodes at N = 5 and "N = 6 exhausts memory".

## Novelty
Novelty class (§10): rediscovery (S3 reports the same wall; S1 the same growth factor).

## Caveats and open questions
- One bound family and one branching rule (widest coordinate).
- Coupled relaxations (S1's coordinate-space convex envelope in an LP, distance-geometry cuts) were not tried; they
  are the only plausible route to the >= 100x reduction needed.
- The extrapolation assumes the N -> N+1 factor is roughly constant (S1's 588 for a different method supports the
  order of magnitude only).

## Provenance
claude/jolly-faraday-q88f9i, 2026-10-04. Reproduce one row:
`gcc -O2 -o ljbb work/A1_interval_bnb/ljbb.c -lm && ./ljbb 6 4 -13.012062 -9.113852 -6 4000000000 - 0 0.03` (80 s).

## Promotion
Not promoted.
