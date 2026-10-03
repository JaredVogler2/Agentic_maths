# F06 Violation pattern: no violation at N <= 6 in 1.75e8 exact instances; at N = 7 violation iff p_(4) < p_(5)

Opportunity: PS-L062 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim (observed, not proved)
* N <= 6: no violation of Conjecture 2 (literal reading) in 175,029,009 exact-arithmetic instances (full rational grids
  up to step 0.00001 at N = 2, 0.00025 at N = 3, 0.0005 at N = 4, 0.001 at N = 5, all multisets of k/400 and k/500 and
  two/three-valued step-0.0005 vectors at N = 6, plus 1e6 random rational vectors per N = 3..6).
* N = 7: violation iff p_(4) < p_(5) (order statistics), no exception in 357,539 instances.
* Two-valued vectors with j low and h = N - j high values: violation iff h >= 3 and j > h (N = 7..11 checked on grids),
  which would make N = 7 (= 4 + 3) the smallest violating size. N = 8: violation iff p_(5) < p_(6) (grid M = 100).
* Exact gaps at (3/10, 3/8): N = 8, j = 5: 2079/800000; N = 9, j = 5: 100359/25600000; N = 10, j = 6: 637497/128000000.
* The best adaptive pairwise procedure equals OPT_nested in all 120 large-N instances (extends F03).

## Evidence
`red_team/redteam_minN_2026-10-03/` (gscan.c exact __int128 DP, cross-checked on 113 random instances against
work/nested_dp.py and verification/opt_multiset.py; outputs in out/). Report: REPORT.md there.

## Verification
One new C implementation plus the existing two Python implementations; finite samples only. Correlated-evidence caveat.

## Novelty
As F01. The v1 (2018) of arXiv:1805.01345 claimed Conjecture 2 "empirically verified for N <= 10"; that sentence was
removed in v2/v3 (see `red_team/STATEMENT_FIDELITY_2026-10-03.md`).

## Caveats and open questions
Minimality of N = 7 is not proved; a proof for N <= 6 would need a semialgebraic argument.

## Provenance
Red-team agent, run claude/jolly-faraday-k2ueab, 2026-10-03. Disclosure status: private.

## Promotion
Not promoted.
