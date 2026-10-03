# F08 Generalised lag schedules H(R; a, b), a + b = n: only consecutive lags at odd n are competitive

Opportunity: PS-L041 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
Generalising the F06 swap schedule to lags (a, b) with a < b, a + b = n (rotation t takes the couples made by t-a and
t-b), a depth-first schedule search (100000-node limit per (n, a)) for every n = 3..16 and every a gave
(`work/A7_helix_family/helix_general.out`):
* the longest schedule for (k, k+1) at n = 2k+1 has R = 2k^2 (as in F06: each lag-k man then has met all n women);
* every built instance (56 of them) has exactly as many stable matchings as H(R; a, b) has ideals
  (`work/A7_helix_family/general_counts.out`), i.e. the swap-schedule construction realised the intended poset in all
  56 cases;
* at even n no lag pair comes close to the published bounds: best n = 8: 128 (vs 268), n = 10: 270 (vs 1000),
  n = 12: 3036 (vs 6472), n = 14: 7570 (vs 20176), n = 16: 62632 (vs 195472);
* at odd n the consecutive lags (k, k+1) are by far the best (e.g. n = 13: 8048 vs 4895 for (5, 8)).
Also: the abstract count of H(2k^2; k, k+1) is 3, 16, 81, 388, 1790, 8048, 35525, 154684, 666498, 2848096 for
k = 1..10 (`work/A6_structure/helix.py`); consecutive ratios decrease (5.33 ... 4.27), i.e. per-order growth about
2.07 at k = 10, below 2.28. And abstract helix/cylinder posets with other lags or denser parameters have far more
ideals (e.g. 84 for R = 8 at n = 5, above M(5) = 16), so the poset alone is not the constraint: realisability at
order n is.

Rotation-poset survey of record instances (`work/A6_structure/poset_structure.out`, `levels.out`): the
instances with 48, 81, 83, 85, 268, 365, 388, 1690, 7123 stable matchings consist of 2-rotations only (the Latin 61
has six 3-rotations); width (n-1)/2 at odd n; R = 18/20/32/50/71 for 81/85/388/1690/7123. The cylinder poset C(k, 2k-1)
(element (i, j) covers (i-1, j), (i-1, j+1), j mod k) has 10, 48, 1000 ideals for k = 2, 3, 5 = the known values at
n = 4, 6, 10 (`work/A6_structure/cylinder.out`), consistent with the cyclic Latin constructions; 222 at n = 8 is below
the power-of-two 268.

## Evidence
Scripts and outputs named above. Search-limited (node limit), so "longest schedule found", not "longest possible",
except for (k, k+1) where R <= 2k^2 follows from the counting argument in F06.

## Verification
Counts by rp.c (two algorithms, validated in F07) and abstract counts by two methods (DP and brute force on small
cases). No claim beyond observation.

## Novelty
None claimed; negative/structural observation.

## Caveats and open questions
Other schedule shapes (three tracks, non-constant lags, defects as in the 85 instance) are untried.

## Provenance
PS-L041 follow-up agent (Claude), 2026-10-03, run claude/jolly-faraday-hmxakl wave 2. Reproduce:
`python3 work/A7_helix_family/helix_general.py 3 16 100000`. AI-core. Private.

## Promotion
Not promoted.
