# PS-L005 Open shop: is C* ≤ (3/2)β* for O4‖Cmax? (Woeginger open problem 10, case m = 4)

**Status:** parked · **Track(s):** P · **Ladder level:** 2 · **Label:** `REPRODUCED_BASELINE` · **Portfolio role:** none

## The question
Woeginger (STACS 2018, p. 4:8): "Open problem 10. Prove that any instance of Om‖Cmax satisfies Cmax* ≤ 3β*/2",
β* = max(max machine load, max job length). Proved for m = 3 with the tight 4/3 (Sevastianov–Tchernykh 1998,
> 200 h computer enumeration); open for m ≥ 4. Lower-bound family W(m) has ratio (⌈m/2⌉ + m − 1)/m → 3/2;
at m = 4 the best known lower bound on sup C*/β* is 4/3 (W(3) with an idle machine).

## Why it matters
It is the cleanest open worst-case question about the classical open shop, and a route to approximation ratios
below 2 for O‖Cmax (Woeginger 2018 §5).

## Why an agent can win here (§5)
Only on the lower-bound side: an O4 instance with ratio above 4/3 would be certified in milliseconds. The proof side
needs a finite reduction for real-valued data that this pilot does not have. See `lead.md`.

## Where things stand
* F01 `OPEN_CONFIRMED_AS_OF_20261004`: open for m = 4; best known m = 4 lower bound 4/3.
* F02 `REPRODUCED_BASELINE`: W(m) values exact for m = 2..7.
* F03 `VERIFIED_FINITE_RESULT` (red team 2026-10-04): exhaustive M(4, B) = max C* over integer instances with β* = B: M(4, B) = ⌊4B/3⌋ for B = 1..7 (no integer O4 instance with β* ≤ 7 exceeds 4/3; same values as m = 3).
* F04 `OBSERVED_PATTERN`: local search (β* ≤ 8, n ≤ 7) finds nothing above 4/3.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | `OPEN_CONFIRMED_AS_OF_20261004` | open problem 10 open for m = 4; best known O4 lower bound on sup C*/β* is 4/3 |
| F02 | `REPRODUCED_BASELINE` | Woeginger's W(m): β* = m, C* = ⌈m/2⌉ + m − 1 for m = 2..7, two exact oracles + checker |
| F03 | `VERIFIED_FINITE_RESULT` | M(4, B) = max C* over integer O4 instances with β* = B equals ⌊4B/3⌋ for B = 1..7 (reductions R1–R3 + exhaustive enumeration, checked schedules) |
| F04 | `OBSERVED_PATTERN` | negative local search over O4 integer instances, β* ≤ 8, n ≤ 7: best 4/3 |

## Next gate
Parked. Unpark if the owner obtains Sevastianov–Tchernykh 1998 and a finite reduction for m = 4 can be written, or
if a C port of A2 (B = 8, 9) or a structured search finds a certified O4 instance with C*/β* > 4/3.
