# PS-L072 PESPlib periodic timetabling: certified dual (lower) bounds

**Status:** parked · **Track(s):** P, O · **Ladder level:** 2 · **Label:** `REPRODUCED_BASELINE` · **Portfolio role:** none

## The question
Raise the best known lower (dual) bound of any open PESPlib instance (BL1-BL4 bus, R1L1-R4L4 railway, R1L1v/R4L4v),
with an independently checkable certificate (lead record PS-L072 / TCPE-02).

## Why it matters
PESPlib is the standard benchmark for periodic timetabling; no instance has been solved in over a decade, and
primal-dual gaps are still about 30-50% (29.9% R1L1 to 49.8% R4L4; red team 2026-10-03c). Better dual bounds tell planners how far heuristic timetables are from optimal.

## Why an agent can win here (§5)
Mostly it cannot (comparative advantage 1/5): the dual side is owned by the ZIB group, which already optimises over
the whole split closure in 4 h per instance. An agent's edge is in tedium: exact checkers and certificates, which
the page lacks ("Lower bounds are not verified"). See `lead.md`.

## Where things stand
- F01 (`OPEN_CONFIRMED_AS_OF_20261003`): open; the page's LB column is stale (BL1 3,668,148 vs 4,252,778 in
  Lindner & Masing arXiv:2306.02746).
- F02 (`REPRODUCED_BASELINE`): six best published solutions (BL1-BL4, R1L1) verified exactly (objectives by two checkers; feasibility of the BL files, after completing omitted
  zero-weight activities, by our own checkers only, since the official verifier flags them); the BL
  files omit zero-weight activities, so the official verifier flags them while printing the right objective.
- F03 (`OBSERVED_PATTERN`, negative): Lagrangian decomposition over one cycle basis gives only ~70k on BL1.
- F04 (`OBSERVED_PATTERN`, negative): exactly certified cycle-inequality LP bounds (BL1 3,636,152 in 18 min) stay
  below every best literature bound (BL1 85.5%, R1L1 69.7%).

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | `OPEN_CONFIRMED_AS_OF_20261003` | dual bounds open; PESPlib LB column stale |
| F02 | `REPRODUCED_BASELINE` | best published solutions verified; BL files omit zero-weight activities |
| F03 | `OBSERVED_PATTERN` | one-basis Lagrangian bound weak (negative) |
| F04 | `OBSERVED_PATTERN` | certified cycle-cut LP bounds below published bounds (negative) |

## Decision
PARK (deep_dive.md §5): reaching the published bounds requires hours of split-closure separation per instance, and
beating them needs more than rank-1 split cuts; comparative advantage 1 < 3. Track-O artifacts are ready
(`verification/`).

## Next gate
Unpark only (a) on owner request for a track-O note to the PESPlib maintainers (public action, needs approval), or
(b) for track P with K1: a 2-core <= 4 h certified run must reach 4,252,778 on BL1, else KILL.

## Existing material elsewhere in the repositories
None.
