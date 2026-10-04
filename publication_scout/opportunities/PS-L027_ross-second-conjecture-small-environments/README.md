# PS-L027 Ross's second queueing conjecture: how small can a counterexample environment be?

**Status:** active · **Track(s):** P · **Ladder level:** 3 · **Label:** `CANDIDATE_COUNTEREXAMPLE` · **Portfolio role:** none

## The question
Leskelä (Queueing Systems 100 (2022) 213–215, Problem 1) asks whether, for a stable single-server queue with Cox
arrivals of rate λ(ct), c1 ≤ c2 always implies w(c1) ≥ w(c2) (w = mean stationary workload). Shmalo
(arXiv:2609.25084, Sept 2026) disproved it with 64- and 128-state Markov environments and does not claim minimality.
Here: what is the smallest number of environment states for a counterexample, and do small environments obey the
ordering?

## Why it matters
It locates the boundary between the classical positive results (Ross 1978, Chang–Chao–Pinedo 1991, Bäuerle–Rolski
1998) and the new counterexamples, and tells modellers how much non-reversible structure an environment needs before
speeding it up can hurt.

## Why an agent can win here (§5)
Counterexamples are finite objects certified by one exact/ball computation; lower bounds reduce to finite-dimensional
covariance inequalities that symbolic and interval methods can settle (`lead.md`).

## Where things stand
- 2-state case: already settled in the literature (F02, literature identification).
- **Certified 24-state counterexample** (directed 24-cycle with uniform refresh 1/10000, deterministic or
  U[0.995, 1.005] service; light traffic ε ≤ 2⁻²²), plus a fully rational 28-state Erlang-200 version; independent
  quadrature and definition-level CTMC checks (F04). Caveats:
  - It is a parameter instance of Shmalo's own family, read off his Lemma 3.1.
  - It relies on his Thm 2.1 for the finite-traffic step.
  - It is fragile: it needs almost deterministic service. The 28-state Erlang-200 version is robust.
  - Red team RT01 withdrew the high-value-signal flag.
- **3-state environments never reverse at second order** for any service law (proof draft with a 439-box arb
  certificate, F07; service-law reduction F06). Red team RT01 re-certified it with a different interval
  formulation (25,461 boxes). RT01 is the same model family as the discovery agent.
- Searches found no second-order reversal for n ∈ {4, 6, 19, …, 23} (general generators) or n = 20–23 (non-uniform
  cycles), nor in a two-mode 4-state covariance family (F05, exploration only; n = 5, 7–18 not searched).
- 3-state finite-traffic probe: no reversal in 1104 cases (F08, float evidence only).

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | OPEN_CONFIRMED_AS_OF_20261004 | no counterexample with < 64 states and no lower bound beyond known classes found; competitor is an AI pipeline |
| F02 | PRIOR_ART_COLLISION | every 2-state environment satisfies the ordering at all traffic (CCP 1991; Bäuerle–Rolski 1998, via Leskelä) |
| F03 | REPRODUCED_BASELINE | Shmalo's 64-state constants and coefficient gap reproduced (exact + 1.5e-15 agreement) |
| F04 | CANDIDATE_COUNTEREXAMPLE | certified 24-state counterexample (Δ = 1.0121e-5), 28-state Erlang-200 rational version |
| F05 | OBSERVED_PATTERN | cyclic family threshold m = 24 (d* = 0.133482, re-confirmed after RT01); no reversal found for n ≤ 23 |
| F06 | PROOF_DRAFT | at second order the service law is WLOG deterministic |
| F07 | PROOF_DRAFT | 3-state environments: second-order coefficient nonincreasing for every service law |
| F08 | OBSERVED_PATTERN | 1104 random 3-state cases at peak loads 0.3–0.9: w(c) nonincreasing (float, Erlang-10) |

## Red team
RT01 (`red_team/RT01_20261004.md`) returned SURVIVES_WITH_CORRECTIONS. The corrections are applied, and the
RT01 d* value is rejected with reasons in `red_team/RT01_integrator_response.md`.

## Next gate
RT01 is done. Next, try n = 4 at second order (multi-mode Bochner analysis) and a
certified moderate-traffic search for n = 3..6. Done-criterion: a proof for n = 4 or a certified reversal with n ≤ 23.

## Existing material elsewhere in the repositories
None.
