# PS-L037 Maximum number of Nash equilibria in small non-square bimatrix games

**Status:** active · **Track(s):** P · **Ladder level:** 5 · **Label:** `INDEPENDENTLY_VERIFIED_CANDIDATE` · **Portfolio role:** secondary

## The question
The maximum number of Nash equilibria of a nondegenerate d x n bimatrix game is known for d <= 3, for n x n with
n <= 5 and for 4 x 5 (= 17, arXiv:2609.24878, Sept 2026). Open: 4 x 6, 5 x 6, 6 x 6 (>= 75), 4 x n. S1 Conjecture 16:
for even d, n the dual-cyclic swap construction is optimal.

## Why it matters
Classical question (Quint–Shubik line); each new exact value is a case of a published 2026 conjecture.

## Why an agent can win here (§5)
S1's own 4x5 method, run one size up over public polytope data, in minutes.

## Where things stand
- F03 (`INDEPENDENTLY_VERIFIED_CANDIDATE`, level 5, high-value signal; blind replication agrees (29); statement fidelity confirmed; note draft `manuscript/NOTE_draft.md`; red team 2026-10-04 SURVIVES, `red_team/RED_TEAM_2026-10-04.md`): **M(4,6) = 29**. Upper bound: the
  stable-set bound is <= 30 for every simple 4-polytope with 10 facets (162,004 types; CP-SAT + independent SAT);
  lower bound: explicit nondegenerate game `findings/F03_4x6-maximum-29/game_4x6_29eq.txt`.
- F02: every published count and S1's stable-set statistics reproduced. F04: 3 polytopes reach bound 30.
- Priority risk high: the S1 authors can do this with their pipeline.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | `OPEN_CONFIRMED_AS_OF_20261004` | 4x6 open in [29, 33] before this run; single-group race |
| F02 | `REPRODUCED_BASELINE` | published counts and stable-set statistics reproduced |
| F03 | `INDEPENDENTLY_VERIFIED_CANDIDATE` | nondegenerate 4x6 games have at most 29 Nash equilibria; 29 attained |
| F04 | `OBSERVED_PATTERN` | exactly 3 simple 4-polytopes with 10 facets reach stable-set bound 30 |

## Reproduce
`python3 findings/F03_4x6-maximum-29/verify_game.py` (1 s); `bash findings/F03_4x6-maximum-29/verify_upper_bound.sh`
(~10 min, 2 cores, downloads Firsching's data). Independent red-team recheck: `bash red_team/run_red_team.sh` (~10 min, 2 cores).
