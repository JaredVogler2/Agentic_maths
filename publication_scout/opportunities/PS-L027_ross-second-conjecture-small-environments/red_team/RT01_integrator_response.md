# RT01: integrator response (2026-10-04)

Run claude/jolly-faraday-koc9k0, integrator pass, 2026-10-04 (UTC). This file responds to `red_team/RT01_20261004.md`
item by item.

| RT01 item | decision | action |
|---|---|---|
| Remark 3.4 misquotation in F04 | **accepted** | I re-checked the local full-text copy of arXiv:2609.25084v1 on 2026-10-04. It reads: "No minimality of 64 states is asserted. Larger cycles also give explicit examples; the endpoint identity makes a separate large-state construction unnecessary." F04 now quotes this exactly. |
| F04 novelty minimal (Lemma 3.1 gives the m-family; m = 24 reduces to the check tan(π/24) < d*) | **accepted** | Added to F04's Novelty section. |
| High-value-signal flag inconsistent with §9.6 (significance 3) | **accepted** | Flag withdrawn in F04 and STATUS.md. |
| F04 fragility (Erlang-1000 Δ < 0; Erlang-4000 needs ε ~ 1e-4; deterministic case only for ε ~ 1e-6) | **accepted** | Caveat added to F04. |
| tan(π/23) = 0.137447, not 0.13685 | **accepted** | Corrected in F04 and F05. |
| d* = 0.1334670, not 0.13348 | **rejected: the RT01 value is wrong, and the original value 0.133482 stands** | See below. |
| CTMC speeds (32.82, 35.94) differ from the certificate speeds; light-traffic Δ there is 8.6507e-5 | **accepted** | F04 and deep_dive.md now compare against 8.6507e-5. |
| Shmalo v1 dated 2026-09-19 | **accepted** | Re-checked the arXiv abstract page: "Submitted on 19 Sep 2026". Corrected in F01 and deep_dive.md. |
| F01: the question is unaddressed in print, not posed; list the search gaps | **accepted** | Added to F01. |
| F07: add "red-team re-certified (RT01, same model family)" | **accepted** | Added to F07. The label stays PROOF_DRAFT. |
| Ladder 3 justified mainly by F07 | **accepted** | STATUS.md level history updated. |

## Why the RT01 d* correction is rejected

The threshold d* is the value of d below which the single mode K(t) = e^{−dt}cos t gives a light-traffic reversal.

**What RT01's script does.** `verification/rt01_dstar.py` locates max_c D(c) with a grid of step 1/20 on (0, 60],
then calls `mp.findroot` on a numerical derivative.

**Why that misses the maximum.** Near the threshold the positive part of D(c) is a very narrow spike at c ≈ 7.683.
- The curvature there is D″ = cK′(c) ≈ 2.7, so the region where D > 0 is only about 0.015 wide.
- The 1/20 grid steps over this spike, so the grid maximum is negative.
- The findroot refinement evidently fails to recover the spike as well.
- As a result, RT01 reports d* too low.

**Direct evaluation.** I evaluated the same closed form in mpmath at 30 digits, at the points c = 7.65, 7.683 and 7.70:

| d | D(7.65) | D(7.683) | D(7.70) |
|---|---|---|---|
| 0.13347 | −1.12e-3 | **+3.39e-4** | −8.9e-5 |
| 0.13348 | −1.40e-3 | **+5.81e-5** | −3.70e-4 |
| 0.1335 | −1.96e-3 | −5.03e-4 | −9.31e-4 |

At d = 0.13348 the spike value is positive, so a reversal exists there. RT01's d* = 0.1334670 would say there is none.

**Independent re-check.** `verification/int01_dstar_closedform.py` (output in `.out`) runs the bisection again:
- c-grid of 600,000 points on [0.5, 300], with a bounded local refinement;
- the closed form is cross-checked against quadrature at 3 points;
- 42 evaluations of max D.

It gives d* ∈ [0.1334820856, 0.1334820856], which agrees with the discovery value 0.133482 (F05, SEARCH_LEDGER).

**Consequences.** The conclusion is unchanged under either value:

  tan(π/24) = 0.1316525 < d* < tan(π/23) = 0.1374468,

so the cycle family still works exactly for m ≥ 24. F05 keeps d* ≈ 0.133482. The discrepancy is recorded so that later
readers do not "fix" it back.

No bug was found in any discovery check, so no discovery check was re-run. The only new computation is the d* re-check
above.
