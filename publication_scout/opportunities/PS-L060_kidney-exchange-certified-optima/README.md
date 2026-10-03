# PS-L060 Kidney exchange: certified optima for the open instances of the Barkel et al. 4,320-instance benchmark

**Status:** parked · **Track(s):** P, O · **Ladder level:** 2 · **Label:** `REPRODUCED_BASELINE` · **Portfolio role:** none

## The question
Barkel, Colley, Delorme, Manlove and Pettersson (EJOR 331, 2026; arXiv:2504.04091) ran 49 exact methods for 1 hour
each on 4,320 synthetic kidney-exchange instances and note that "some instances remain unsolved". Which instances
have no proven optimum, and can some be closed with a checker-verified solution plus a certified bound?

## Why it matters
Beneficiaries: kidney exchange programme operators and their OR teams (UK, Netherlands, Canada, European networks)
and the OR benchmark community, through better-characterised benchmarks for matching software; ultimately patients
waiting for living-donor kidneys. Methods and bounds on synthetic data only; no allocation recommendations (§3.2).

## Why an agent can win here (§5)
Open benchmark instances with cheap verification (lever 5). Weakened here: the open regime defeats all published
exact methods, our solver is open-source on one core, and the per-instance open list is not public (`lead.md`).

## Where things stand
* F01: from the public results app, 296-371 of the 2,160 weighted instances lack a proven optimum (none of the
  unweighted); all have |R| >= 500; 25 groups were solved by no method.
* F02: independent HiGHS PIEF/CF model reproduces S1's published group means on 50 solved instances; checker,
  negative controls and a CP-SAT second computation agree; 42/50 optima certified by exact LP duals.
* F03: pilot on the smallest open-candidate group (500 pairs, K = 4, L = 8, weighted): an LP dive plus reduced-cost
  fixing lets HiGHS report an optimum in about 10 minutes, but optimality is only solver-claimed (certified interval
  [24,000, 24,025] on instance 0) and we cannot tell which instance of the group S1 left open.
* Strongest related prior art: Petris et al. (IJOC 2025) branch-price-and-cut, not in S1's study, which itself fails
  on weighted 400-1000-pair instances from the same generator family.
* Red team (2026-10-03, `red_team/REDTEAM_2026-10-03.md`): F01, F02 and F03 were all replicated with independent
  code. The F01 cells match all 80 weighted S1 Table 10 margins. One F02 sub-claim was corrected: the published data
  pin the (50, 0.05, 3, 3, w) sum to 4297 or 4298, not exactly 4297. No labels were downgraded.
* Decision: **PARK** (track-P gate: comparative advantage 2 < 3). Re-open conditions in `deep_dive.md` §5.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 open-instance-census | `OPEN_CONFIRMED_AS_OF_20261003` | 296-371 weighted instances unsolved by every method; 0 unweighted |
| F02 reproduced-published-optima | `REPRODUCED_BASELINE` | 50 instances, S1 group means reproduced; 42 LP-certified |
| F03 pilot-open-group-500 | `EXPERIMENTAL_SIGNAL` | HiGHS-claimed optima on 500-pair weighted instances, certified gaps only |

## Next gate
Only if re-opened: per-instance unsolved list from S1 (owner decision to ask the authors), or an exact MIP solver
with proof logs; done when one S1-unsolved instance is closed with a certified bound.

## Existing material elsewhere in the repositories
None. Instances and the paper are kept outside the repo (/tmp); checksums in `work/A0_benchmark_data/downloads.sha256`.
