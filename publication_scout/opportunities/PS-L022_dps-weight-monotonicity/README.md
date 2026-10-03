# PS-L022 Kim-Kim monotonicity conjecture for M/M/1 discriminatory processor sharing

**Status:** active · **Track(s):** P · **Ladder level:** 3 · **Label:** `PROOF_DRAFT` (openness of the 2022 statement:
`OPENNESS_UNCONFIRMED`) · **Portfolio role:** none

## The question
M/M/1 queue, M classes, exponential work with rates mu_1 >= ... >= mu_M, rho < 1, DPS weights g. Kim-Kim (IEEE
Commun. Lett. 2006, as reported by Osipova 2008 and Verloop-Ayesta-Borst 2010) conjecture: for non-increasing weight
vectors alpha, beta with alpha_{i+1}/alpha_i <= beta_{i+1}/beta_i for all i, the mean number in system (equivalently
the arrival-weighted mean sojourn time) satisfies E[N](alpha) <= E[N](beta). Osipova (2008, Theorem 1) proves it
under the extra restriction mu_{j+1}/mu_j <= 1 - rho; M = 2 is a theorem (VAB 2010 Prop. 6.1). B. Kim (Queueing
Syst. 100, 2022) poses the monotonicity question again; that note could not be read. Frozen statement, ambiguities
and the openness audit: `deep_dive.md`.

## Why it matters
A clean structural statement about a classical scheduling discipline, posed in print several times (2006, 2008,
2010, 2022). A proof for small M (or all M) would settle a listed open question in applied probability.

## Why an agent can win here (§5)
The FMI (1980) mean-value system makes E[N] and its weight derivatives exact rational functions, so every claim on a
finite domain is decidable exactly and cheaply, and fixed-M positivity can be certified by computer algebra.

## Where things stand
* Proof draft for M = 3 (F03, `PROOF.md`), with every step checked in exact arithmetic on 599 instances, and a
  computer-assisted coefficient-positivity certificate for M = 4 (F04). Both are agent-written and not yet
  red-teamed; both rest on the same reduction (FMI system, box argument, adjoint formula, ordering lemma).
* Exact grids (F05) and float searches up to M = 5 (and M = 6 for the reduced form, F06) show no violation.
* Osipova's proof route cannot extend (F02).
* Repair run 2026-10-03: an independent re-implementation (`verification/recheck_2026-10-03.py`, output `.out`)
  reproduced the central numerical claims of F01, F02, F05 exactly, the F03 polynomial identity, and exact
  non-negative derivatives on 490 random instances for M = 3, 4, 5. Same model family as the original agent:
  correlated evidence.
* Novelty provisional: S1 (Kim 2022) and S4 (Kim-Kim-Kim 2013) are unread (blocked).

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | `REPRODUCED_BASELINE` | exact FMI solver validated (CTMC); published figures and the M = 2 theorem reproduced |
| F02 | `VERIFIED_FINITE_RESULT` | Osipova's monotone-y route fails for M = 3 while the conjecture holds there |
| F03 | `PROOF_DRAFT` | the conjecture holds for M = 3 (draft proof) |
| F04 | `PROOF_DRAFT` | computer-assisted certificate for M = 4 (and M = 3) |
| F05 | `VERIFIED_FINITE_RESULT` | no violation on exact grids M = 3, 4 and in float searches |
| F06 | `OBSERVED_PATTERN` | general-M reduction (Conjecture R); proved M = 3, 4, float evidence to M = 6 |

## Next gate
Owner fetches S1 and S4 (10 minutes, institutional login) for openness and statement fidelity; a separate red-team
session on F03/F04 and the shared reduction. Done when F03/F04 survive (level 4) or are falsified, or S1/S4 settle
the M = 3 case.

## Existing material elsewhere in the repositories
None.
