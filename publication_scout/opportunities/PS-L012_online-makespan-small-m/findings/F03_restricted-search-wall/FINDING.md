# F03 Restricted discretised search does not approach the published bounds before its memory wall

Opportunity: PS-L012 · Date found: 2026-10-04 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
In the restricted game (adversary sizes in {1..G}, non-decreasing, at most N jobs) explored by `game.cpp`, the
algorithm survives (adversary cannot force the ratio) at: m = 4, ratio 99/58 ≈ 1.7069 for (G, N) ∈ {(16,9), (24,9),
(16,10), (12,11), (12,13), (14,12)} and 1.705 at (20,9); m = 5, ratio 1.72 at (12,11) and 1.746 at (12,13), (16,12).
Larger instances ((29,9) for m = 4; (16,13) for m = 5) exhausted 5–6 GB. So this search does not even reach
Faigle's 1.7071 for m = 4, let alone CvVW's 1.7310 (m = 4) or 1.7462 (m = 5). This says nothing about the
unrestricted game: it is a statement about the restricted game only (exact in that game, not independently
re-verified: a "survives" outcome has no certificate here).

## Evidence
`work/A1_minimax/runs.out` (raw outputs, states, times), `work/SEARCH_LEDGER.md`.

## Verification
**Red-team correction 2026-10-04 (red_team/RED_TEAM_2026-10-04.md):** deep_dive.md §3, LOG.md and the run summary say the search does not
reach 1.72 for m = 5 with N <= 13, but the committed runs tested 43/25 = 1.72 only at (G,N) = (12,11); at N = 13 only
873/500 was run. Survival at a higher ratio does not imply survival at a lower one. The red team ran
`./game 5 12 13 43 25 1` → ALGORITHM_SURVIVES (red_team/rt_extra_game_runs.out), so the statement now holds. The red team's own
Python minimax (red_team/rt_minimax.py) reproduces (4,16,9,99/58) and (5,12,11,43/25) ALGORITHM_SURVIVES and 7 smaller
rows. Label unchanged (`OBSERVED_PATTERN`).

None beyond the solver itself (a survival claim would need an algorithm-strategy certificate); recorded as
`OBSERVED_PATTERN` to document the scaling wall and dead approach.

## Novelty
Novelty class (§10): not applicable (negative pilot result about a method; not a mathematical claim about rho*).

## Caveats and open questions
Monotone sizes and coarse integer grids are severe restrictions: published small-m adversaries use irrational
ratios and (for sqrt3) unbounded layers. Engineering a competitive solver (canonical hashing, bounded memory tables,
non-monotone and scaled grids, OPT-lower-bound pruning) is the precondition for any attempt on m = 5, 6.

## Provenance
Run claude/jolly-faraday-yp0iq0, 2026-10-04, ~0.15 CPU-hours. Reproduce a row, e.g.
`cd work/A1_minimax && g++ -O2 -o game game.cpp && ./game 5 12 13 873 500 1`. Disclosure status: private.

## Promotion
Not promoted.
