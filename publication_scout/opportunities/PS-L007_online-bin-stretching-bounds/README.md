# PS-L007 Online bin stretching: certified bounds on the optimal stretching factor for small m

**Status:** parked · **Track(s):** P · **Ladder level:** 2 · **Label:** `REPRODUCED_BASELINE` · **Portfolio role:** none

## The question
Online Bin Stretching (Azar–Regev): items arrive online and must be packed irrevocably into m bins; the whole input is
promised to fit into m bins of capacity 1; minimise the largest load. Determine the optimal deterministic stretching
factor s*(m) for fixed m ≥ 3 (s*(2) = 4/3), or narrow the gaps. Lower bounds come from adversary game trees found by
minimax search at a fixed granularity.

## Why it matters
A classical semi-online scheduling problem (P_m | online, OPT known | C_max); its small-m values are a showcase of
computer-assisted, certified lower bounds for online problems.

## Why an agent can win here (§5)
It mostly cannot. Certificates are cheap to check, but two groups (Böhm/Lieskovský/Sgall/van Stee; Lhomme/Catusse/
Brauner) hold a decade of optimised search code (a software edge: their 15/11 bounds for m = 6–8 ran on a 16 GB desktop) and
a Coq pipeline, the Grenoble group was active within the last 12 months (PhD thesis defended 2025-12-08, deposited on
HAL 2026-08-31), and the cheapest new cells are already claimed in Böhm's README (41/30 for m = 3; 19/14 for m = 9–12,
unpublished).

## Where things stand
Bounds as of 2026-10-03 (`lead.md`, F02): LB 56/41 | 19/14 | 19/14 | 15/11 | 15/11 | 15/11 | 4/3 for m = 3..8, ≥ 9;
UB 11/8 | 39/28 | 31/22 | 20/14 | 16/11 | 19/13 | 3/2 (139/93 for large m; LATIN 2024 fractions quoted from the Lhomme
thesis). Our own solver reproduces 4/3 and 19/14 (m = 3, 4) with independently checked trees (F01; confirmed by the
red team's separate solver and checker — agent-only, correlated evidence) but is memory-bound at granularity 22 (F03,
a limit of this solver, not of the hardware). Red-team report: `red_team/RED_TEAM_2026-10-03.md`
(SURVIVES_WITH_CORRECTIONS; all corrections applied, PARK unchanged).

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | `REPRODUCED_BASELINE` | 4/3 (m = 2, 3) and 19/14 (m = 3, 4) reproduced; trees VALID under an independent checker |
| F02 | `OPEN_CONFIRMED_AS_OF_20261003` | bounds table; lead stale for m = 3; m = 9–12 stepping stone already claimed (unpublished) |
| F03 | `OBSERVED_PATTERN` | this from-scratch solver hits a memory wall far below the open cells (software gap, not hardware) |

## Next gate
Parked. 2027-04: re-check arXiv and the binstretch README (K1 → KILL if the claimed cells are published). Unpark only
with owner permission to calibrate the public competitor code and evidence that 15/11 for m = 9 fits ~4 h on 2 cores.

## Existing material elsewhere in the repositories
None.
