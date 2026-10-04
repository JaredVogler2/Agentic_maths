# PS-L017 Open complexity of 1|p_j(t) = 1 + alpha_j t|sum C_j (linearly deteriorating jobs, unit basic times)

**Status:** parked · **Track(s):** P · **Ladder level:** 2 · **Label:** `REPRODUCED_BASELINE` · **Portfolio role:** none

## The question
Jobs J0..Jn start at time 0. Job processing times are p_j(t) = 1 + alpha_j t, with a_j = 1 + alpha_j > 1, so that
C_0 = 1 and C_j = 1 + a_j C_{j-1}. The task is to minimise sum C_j. Gawiejnowicz & Kurc (J. Sched. 2020): "the time
complexity of problem (P) is still unknown" (open since Mosheiov 1991). The tractable sub-questions are exact re-checks
of their published examples and table, and new structural properties of optimal V-shaped schedules.

## Why it matters
It is a classical open problem in time-dependent scheduling. A new property would shrink exact search; a complexity
resolution would be a major result.

## Why an agent can win here (§5)
Only on exact re-checks (lever 4) and exhaustive enumeration beyond the published n = 16. The complexity question
itself has no computational lever.

## Where things stand
- **F02.** The baseline is reproduced exactly: all of S1's Examples 1-5, with two implementations that agree on 990
  instances.
- **F03.** One Table 1 cell is statistically implausible.
- **F04.** S1's suggested cyclic-shift descent has non-optimal local optima.
- **F05.** Regular family: certified optima for N <= 27, all with a period-4 pattern.
- **F06 / F08.** The discovery agent's conjectured property P4 (the two largest of a_1..a_n at the ends) is FALSE: the
  red team found a certified counterexample at n = 13 (F08). Lemma L1 (P4 when n <= c_1 + 3) is correct but is a special
  case of Ocetkiewicz 2009 (F09).
- **F07.** Three rank rules are false.
- Strongest related prior art: S1 (full text). Key sources are unread (paywalled); see STATUS.md.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | OPEN_CONFIRMED_AS_OF_20261004 | complexity still stated open (S1 2020, S3 2022); window-sum and 3x3 triangular matrix-ordering forms recorded |
| F02 | REPRODUCED_BASELINE | S1 Examples 1-5 (values, sequences, uniqueness, |V_I|, |V_II|) and Properties/Theorems reproduced exactly |
| F03 | OBSERVED_PATTERN | Table 1 n=12, k=15 average 12.51 inconsistent with the stated sampling (0 of 10^6 resamples) |
| F04 | VERIFIED_FINITE_RESULT | cyclic-shift descent (S1 Sec. 7) has non-optimal local optima, e.g. +1.66 % in Example 1 |
| F05 | VERIFIED_FINITE_RESULT | regular family a = (N+1..2): optima certified for N = 5..27, period-4 rank pattern, unique up to mirror |
| F06 | FALSIFIED | P4 (second- and third-largest coefficients at positions 1 and n) is false; L1 proves it only if n <= c_1 + 3 |
| F07 | FALSIFIED | rules "period-4 always", "no 3 consecutive ranks on one branch", "level pairs = rank pairs" are false |

| F08 | VERIFIED_FINITE_RESULT | certified counterexample to P4: n = 13, rates 1 + j/10^4 (j = 1..8) and 4 + j/100 (j = 1..5), a_0 = 5 |
| F09 | PARTIAL_PRIOR_ART | Lemma L1 is a special case of Ocetkiewicz (2009) eq. (6) / dominance rule; strengthened to all rates >= golden ratio |

Red team (q88f9i, `red_team/RED_TEAM_2026-10-04.md`): SURVIVES_WITH_CORRECTIONS for F01-F05, F06 refuted. The run died
before integrating it; the salvage run claude/jolly-faraday-yp0iq0 integrated it on 2026-10-04 (no new research).

## Next gate
Kill criterion K2 fired (P4 falsified). Its exception requires F05's period-4 pattern to be novel and provable. The owner
reads GKP DAM 2006 and the Gawiejnowicz monographs for the a = (N+1..2) optimum pattern: if present, KILL; if absent,
one bounded run to prove the pattern, and no proof means KILL.

## Existing material elsewhere in the repositories
None.
