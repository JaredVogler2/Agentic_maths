# F02 Four workers: certified attracting cycles of many periods, coexistence, and dependence on speed values

Opportunity: PS-L025 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim (computationally certified, exact arithmetic)
For n = 4 (speeds listed upstream to downstream), each of the following speed vectors has an **attracting
periodic orbit** of the reset map with the stated minimal period (exact rational cycle; every step has a unique
argmin, so the map is affine on a neighbourhood of each cycle point; the exact product Jacobian J satisfies
||J^m||_inf < 1 for the stated m; hence the basin has positive measure):

| speeds v | rank order (1 = slowest) | period | m |
|---|---|---|---|
| (4,2,1,3) | 4213 | 65 | 3 |
| (2,4,1,3) | 2413 | 5 | 2 |
| (3/2,5/2,1,2) | 2413 | 9 | 1 |
| (11/10,13/10,1,6/5) | 2413 | 184 | 1 |
| (4,3,1,2) | 4312 | 5 | 2 |
| (5/2,2,1,3/2) | 4312 | 39 | 1 |
| (2,5/2,1,3/2) | 3412 | 14 | 1 |
| (9,27,1,3) | 3412 | 8 | 3 |
| (8,1,2,4) | 4123 | 6 | 2 |
| (4,1,2,3) | 4123 | 2 | 3 |
| (1,5/2,3/2,2) | 1423 | 23 | 6 |
| (27,3,1,9) | 4213 | 9 and 8 (two coexisting attractors) | 4 |

Consequences (each a counterexample to a natural extrapolation of the 3-worker picture):
(a) "for n = 4 every orbit is eventually periodic with period dividing 2 (or dividing n)" is false (periods 5, 9, 39, 65, 184, ...);
(b) "the attractor depends only on the order pattern of the speeds" is false (order 2413 gives periods 5, 9, 184;
    order 4312 gives 5 and 39; order 4123 gives 2 and 6);
(c) multistability occurs (8- and 9-cycles both attracting at v = (27,3,1,9)).
Note: (b) and (c) were already known for n = 3 in Region k (BBE99 Sec. 5); the n = 4 statements are expected
extensions, not surprises.

## Evidence
work/A1_exact_reset_map/certify4.py -> certified_cycles4.json, certify4.out; survey of all 24 orders for 5
speed multisets in sweep4.py/sweep4.out/sweep4.json (30 random starts each; float period detection then exact
certification).

## Verification
verification/verify_all.py V4 re-checks all 13 certified cycles with the independent event-driven simulator:
exact closure, minimal period, Jacobian from exact difference quotients at two step sizes (one-sided directions
into the simplex; must agree), ||J^m||_inf < 1 exactly; negative control (perturbed start does not close).
Local affinity itself rests on the strict-argmin check in certify4.py (search side); the verifier's two-step-size
agreement is a consistency check, not an independent proof of it. Single-agent work: correlated evidence.

## Red-team replication (2026-10-03)
red_team/replication/rt_checks.py R2 (independent simulator, exact Schur-Cohn test of the exact product-Jacobian
characteristic polynomial, not the inf-norm): all 13 claimed cycles certified attracting; the 14th JSON entry
(tied argmin) is correctly not claimed. See red_team/REDTEAM_2026-10-03.md. Same model family: correlated evidence.

## Novelty
Searched (2026-10-03): arXiv listing of all "bucket brigade" papers, web searches (see literature/SOURCES.md).
No published n = 4 cycle data found. BBE99 Sec. 7 says counterexamples to convergence for n > 3 "are easily found"
but gives none. Novelty class: new result (finite, small significance on its own).

## Caveats and open questions
Only 30 starts per (speeds, order); basins not measured. The sweep's speed multisets {1,2,3,4} and
{1,3/2,2,5/2} are arithmetic progressions, so several orders lie on the flip hyperplane v1+v3 = v2+v4 (F04) and
are non-generic. Red-team correction (2026-10-03): three certified examples lie on that hyperplane: (4,2,1,3),
(4,3,1,2) and (5/2,2,1,3/2). (The earlier text said the examples avoid it "except where noted", but none were
noted.) This does not affect their certification, which concerns the cycle, not the fixed point.

## Provenance
Run claude/jolly-faraday-7qhvlh, 2026-10-03. Reproduce: `python3 work/A1_exact_reset_map/certify4.py` then
`python3 verification/verify_all.py`.

## Promotion
Not promoted (would be a table in a paper, not a paper).
