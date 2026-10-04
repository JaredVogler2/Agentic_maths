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
- **F06.** New conjectured property P4 (the two largest of a_1..a_n at the ends). It is proved when n <= c_1 + 3.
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
| F06 | CONJECTURE | P4: second- and third-largest coefficients occupy positions 1 and n; proved if n <= c_1 + 3 (Lemma L1) |
| F07 | FALSIFIED | rules "period-4 always", "no 3 consecutive ranks on one branch", "level pairs = rank pairs" are false |

## Next gate
The owner reads Ocetkiewicz 2013 and GKP 2006 for P4 and the regular pattern (K1). If absent, one bounded run attempts a
general proof of P4 (K3); otherwise KILL.

## Existing material elsewhere in the repositories
None.
