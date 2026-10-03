# PS-L030 1,2-TSP subtour-LP gap: the 10/9 conjecture at small n

**Status:** parked · **Track(s):** P · **Ladder level:** 2 · **Label:** `VERIFIED_FINITE_RESULT` · **Portfolio role:** none

## The question
Qian, Schalekamp, Williamson and van Zuylen (arXiv:1107.1630, Conjecture 2) conjecture that the subtour-LP integrality
gap for TSP with all costs in {1,2} is 10/9. They checked n ≤ 12, partly using vertex lists of the subtour polytope
that Cook, Hougardy and Petrich (arXiv:2603.12995) later showed to be incomplete at n = 11, 12. The lead asks two
things: does the n ≤ 12 check survive with the complete lists, and does gap_n ≤ 10/9 hold for n = 13..16?

## Why it matters
A proof would give the first tight subtour-LP gap for a natural non-graphic TSP class. The small-n computation is
only evidence. 10/9 is attained exactly when 9 divides n (Williamson's family), so n = 13..17 lie in a slack regime.

## Why an agent can win here (§5)
Weakly. The complete lists are public (CC BY 4.0), and the computation is a cheap, exact per-vertex search. But the
data owners have a 96-core pipeline, and the only n that would test the conjecture where it is tight (n = 18) is
beyond every existing list.

## Where things stand
* F01 (`VERIFIED_FINITE_RESULT`): over the complete lists, gap_n = 16/15, 16/15, 18/17, 10/9, 11/10, 12/11, 13/12
  for n = 6..12. That is 68,342 classes at n = 12, and none of them reaches 10/9 for n ≥ 10. This is identical to
  QSWV Table 1, so the missing classes change nothing. Checked by two algorithms in C and an independent Python
  checker with LP/OPT witness certificates.
* Strongest prior art: QSWV (5/4 general bound, n ≤ 12 computation), Mnich–Mömke 2018 (7/6 half-integral; tight 10/9
  for subcubic supports with LP = n), CHP 2026 (complete lists to n = 16, metric case only).
* Decision: **PARK** (`deep_dive.md` §5). The comparative-advantage gate fails and there is no minimum publishable unit.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | `VERIFIED_FINITE_RESULT` | gap_n for n ≤ 12 over complete CHP lists equals QSWV's values; max 10/9 only at n = 9 |

## Next gate
Parked. Optional cheap step: `gap12 B 13 10 9` over all 1,050,837 n = 13 classes (about 75 CPU-min). Done when a
SUMMARY line covers every class.

## Existing material elsewhere in the repositories
None.
