# PS-L083 Thomson problem, N = 7: pentagonal bipyramid as the unique Coulomb minimiser

**Status:** killed · **Track(s):** P · **Ladder level:** 1 · **Label:** `PRIOR_ART_COLLISION` · **Portfolio role:**
exploratory (high-ceiling probe, 2026-10-03)

## The question
Prove, with a checkable certificate, that the regular pentagonal bipyramid (PBP) uniquely minimises
E(x) = sum_{i<j} 1/|x_i - x_j| over 7 points on the unit sphere, up to isometry and relabelling (Thomson's problem
for N = 7; scout lead TCPE-13).

## Why it matters
Rigorous answers existed only for N = 2, 3, 4, 5, 6 and 12, plus N = 8 since 2026-09-18 (arXiv:2609.22077). N = 7 is
the smallest case that is not universally optimal and was still open in print.

## Why an agent can win here (§5)
The scout's idea was a mechanical, sharded interval branch and bound (Schwartz's N = 5 method) plus a Hessian local
certificate. The probe shows two things. First, an AI-agent team already did the problem by a better method (Lean +
three-point SDP certificates) one week before this probe. Second, brute B&B is infeasible at N = 7.

## Where things stand
- **F01 `PRIOR_ART_COLLISION`:** public Lean 4 proof, `huwngtran/thomson-n7-lean` (snapshot 2026-09-27; ten Claude
  Sonnet 5.5 agents; unrefereed; "statement not human-certified"). The log and Riesz s = 2 cases are also done in
  Lean (`alejandrozarco/thomson-n7-log`).
- **F02 `VERIFIED_FINITE_RESULT`:** our ball-arithmetic verifier gives the closed form
  E(PBP) = 1/2 + (10 sqrt2 + sqrt(50 - 10 sqrt5) + sqrt(50 + 10 sqrt5))/2 = 14.4529774142213... It reproduces the N = 4-7
  table values and certifies the PBP as a strict local minimum modulo SO(3), with λ_min = 0.0091979. The PBP is a saddle
  for Riesz s > 2 (certified at s = 2.01, 2.5, 3, 4, 6).
- **F03 `INFEASIBLE_WITH_CURRENT_RESOURCES`:** the B&B cost probe closes N = 4 at about 10^6 boxes. N = 7 would need at
  least about 2·10^13 boxes (a floor), so there is no signal.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | `PRIOR_ART_COLLISION` | Public Lean proof of the exact N = 7 Coulomb question (2026-09-27), plus log and s = 2 |
| F02 | `VERIFIED_FINITE_RESULT` | PBP closed-form energy; certified strict local minimum mod SO(3); saddle for s > 2 |
| F03 | `INFEASIBLE_WITH_CURRENT_RESOURCES` | Brute interval B&B: N = 4 ~1e6 boxes, N = 7 >= ~2e13 boxes |

## Next gate
None: killed. Revive only if S4's proof is shown to be wrong or its statement unfaithful.
