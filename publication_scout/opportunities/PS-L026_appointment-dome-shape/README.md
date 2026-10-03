# PS-L026 Dome shape of optimal inter-appointment times (exponential service)

**Status:** parked · **Track(s):** P · **Ladder level:** 0 · **Label:** `OPENNESS_UNCONFIRMED` · **Portfolio role:** none

## The question
For one server, punctual customers and i.i.d. exponential service times, are the cost-optimal deterministic
inter-appointment times always dome-shaped (non-decreasing, then non-increasing)? The objective is a weighted sum of
expected waiting, idle time and overtime. The literature calls this a "well-known" pattern from numerical studies
(Bauerhenne-Kolisch-Schulz 2024/2026; Hassin-Mendel 2008; Kaandorp-Koole 2007). We found no theorem and no
counterexample.

## Why it matters
Dome-shaped heuristics (Robinson-Chen 2003 and others) are built on this pattern. A counterexample would correct a
folklore assumption; a proof would justify those heuristics.

## Why an agent can win here (§5)
The objective is an explicit finite sum, so a certified optimum (Krawczyk + convexity) costs seconds. That makes a
counterexample cheap to find and to certify if one exists. A proof for all weights and n is not computational.

## Where things stand
* F01: exact objective; the published scv = 1 values of arXiv:2312.02723 are reproduced (with 41 clients).
* F02: 584 certified optima (V1 n <= 15 over 15 omegas, V2 n <= 10 over 48 overtime settings, V1 up to n = 30) are all
  dome-shaped, with smooth and uniform margins. The counterexample hunt is **negative**.
* F03: in heavy-overtime or high-idle-weight regimes the optimum has no final decline (still a weak dome).
* Decision: **PARK** (deep_dive.md Sec. 5). Comparative advantage 2 fails the track-P gate.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | `REPRODUCED_BASELINE` | exact chain objective; arXiv:2312.02723 values reproduced (41 clients) |
| F02 | `VERIFIED_FINITE_RESULT` | 584 certified optima, all dome-shaped; no counterexample |
| F03 | `OBSERVED_PATTERN` | regimes with monotone non-decreasing optimum (no end decline) |

## Next gate
Openness (level 1): read Kuiper et al. 2015 and Wang 1997 in full and run the forward-citation check. Reopen only
on a certified valley in the no-show or phase-type variants, or a published statement of the dome as an open
question.

## Re-run
`bash verification/run_all.sh`
