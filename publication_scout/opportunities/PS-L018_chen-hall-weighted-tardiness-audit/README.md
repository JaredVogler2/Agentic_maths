# PS-L018 Independent computational audit of Chen & Hall (arXiv:2609.28751): strong NP-hardness of 1|r_j,p_j=p|sum w_jT_j and the 3/2 - 1/(2N) phase-grid algorithm

**Status:** killed · **Track(s):** P · **Ladder level:** 2 · **Label:** `REPRODUCED_BASELINE` · **Portfolio role:** none

## The question
Chen & Hall (arXiv:2609.28751v1, 23 Sep 2026, unrefereed) claim that 1|r_j, p_j = p|sum w_jT_j is strongly NP-complete.
The problem has been "minimal open" on the Brucker-Knust list since at least 2006. Their proof is a MAX-CUT reduction in
which, after a normalization theorem, the optimum equals K - (P/2) max_x sum Delta_ab |x_a - x_b| (Proposition 2, (29)).
They also give a phase-grid assignment algorithm with tight ratio 3/2 - 1/(2N) for the shifted objective F + p sum w_j
(Theorem 2, Proposition 3). Does any of this fail on small instances?

## Why it matters
- A flaw would reopen a classical open complexity question and would be worth a published comment.
- Confirmation is useful mainly as a status signal for the owner, and possibly for the authors and referees.

## Why an agent can win here (§5)
The construction is fully explicit and polynomial, so it can be instantiated literally and solved exactly. The algorithm
theorem is checkable by exhaustive enumeration. See `lead.md`.

## Where things stand
- **Reduction.** No discrepancy found.
  - Exact OPT equals the paper's formula for every graph on <= 4 vertices. This is certified: a feasible schedule attains
    the value, and an exact DP proves nothing is cheaper. It also holds for 52 random coefficient arrays.
  - SCIP (solver-reported) agrees for all 34 graphs on 5 vertices and all 156 on 6 vertices.
- **Algorithm.** Theorem 2 and its refinements hold on 14.3M small instances, and the tight family is reproduced.
- **Proof reading.** Our own reading of every step found no gap.
- **Decision.** KILL under pre-registered K1: confirmation has no publication value.

Strongest related prior art: the paper itself (full text); van den Akker et al. 2010 and Gafarov et al. 2020 (abstracts:
open). No independent audit found as of 2026-10-04.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | `OPEN_CONFIRMED_AS_OF_20261004` | Paper exists (v1 only), read in full; no independent audit or citation as of 2026-10-04 |
| F02 | `VERIFIED_FINITE_RESULT` | Prop. 2 / (29) and (31) hold exactly for all 17 graphs on 2-4 vertices (certified) and 52 random Delta arrays |
| F03 | `OBSERVED_PATTERN` | SCIP (solver-reported) optimum = (29) for all 34 graphs on 5 and all 156 graphs on 6 vertices; (31) for 1340 kappa |
| F04 | `VERIFIED_FINITE_RESULT` | Thm 2, its q-refinement and Lemma 6: 0 violations on 14.3M instances; Prop. 3 tight family reproduced for N = 1..9 |
| F05 | `OBSERVED_PATTERN` | Hand re-derivation found no gap; Table 5 magnitude exponents are loose (valid) upper bounds |
| F06 | `OPENNESS_UNCONFIRMED` | Red team: all computations survive; missed an unrefereed 2009 thesis (Bouma) claiming polynomial solvability |

Red team (q88f9i, `red_team/RED_TEAM_2026-10-04.md`): SURVIVES_WITH_CORRECTIONS. The run died before integrating it;
integrated by the salvage run claude/jolly-faraday-yp0iq0 on 2026-10-04 (no new research).

## Next gate
None (killed). Reopen on a preprint v2, an expert-reported gap, an owner request for certified n = 5-6, or if the owner's
reading of the Bouma 2009 thesis (F06, about 30 min) shows its LP is no stronger than the time-indexed LP.

## Existing material elsewhere in the repositories
None.
