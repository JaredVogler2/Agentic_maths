# F02 Published equilibrium counts and stable-set statistics reproduced exactly

Opportunity: PS-L037 · Date found: 2026-10-04 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
(a) Exact enumeration (two implementations) gives the published Nash-equilibrium counts: 3x3 and 4x4 coordination
games 7 and 15; the explicit 3x6 game (7) of S1: 13; dual-cyclic + swap-labelled games (S1 Thm 8/12, built here from
the moment curve with t = 1..N): 4x4: 15, 4x5: 17, 4x6: 29, 4x7: 31, 4x8: 47, 6x6: 75 (S1: 16, 18, -, 32, -, 76
including the artificial equilibrium; 4x6 and 4x8 agree with S1 (16): n^2/2+2n). All games are nondegenerate
(exact check). Both implementations return identical equilibrium sets in all 9 games.
(b) Stable-set bound statistics of S1/S2: over the 37 simple 4-polytopes with 8 facets the maximum bound is 16,
attained by exactly 3 types (S1 §4.1: cube, C4(8)^Δ, N8^Δ; N8*^Δ has 14); over the 1142 types with 9 facets the
maximum is 20, attained by exactly 39 types — exactly S1's numbers in the proof of Thm 9.

## Evidence
`work/A1_exact_enumerator/` (nash.py, cyclic_games.py, run_validation.py, validation_small.out,
validation_large.out); `work/A2_stable_set_4x6/` (ssb_8facets_summary.out, ssb_9facets_summary.out).
Reproduce: `cd work/A1_exact_enumerator && python3 run_validation.py 4x4 4x5 4x6 && python3 run_validation.py 6x6 4x7 4x8`
(about 5 s); stable-set: see work/SEARCH_LEDGER.md.

## Verification
Implementation 1: support enumeration from the Nash definition (equal-size supports, exact Fractions, best-response
check against all pure strategies). Implementation 2: vertex enumeration of the best-response polytopes over all
d-subsets of constraints and complementary-label matching. Nondegeneracy: every (d+1)-subset of P-constraints and
(n+1)-subset of Q-constraints checked exactly (no undecided cases). Same author (agent): correlated.

## Novelty
Novelty class (§10): stronger or certified verification of known claims (reproduction).

## Caveats and open questions
Payoff entries of the cyclic games are moderate rationals (6x6: |numerators| <= 7249, denominators <= 84).

## Provenance
claude/jolly-faraday-ydip6g, 2026-10-04. Private.

## Promotion
Not promoted.
