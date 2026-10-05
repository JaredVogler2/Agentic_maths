# PS-L012 Online-list makespan on m = 4..7 identical machines: small-m competitive ratios

**Status:** parked · **Track(s):** P · **Ladder level:** 2 · **Label:** `REPRODUCED_BASELINE` · **Portfolio role:** none

## The question
For deterministic online-list P||Cmax (jobs arrive one by one, irrevocable assignment to m identical machines,
minimise makespan), determine or narrow rho*(m) for small m. Exact only for m ≤ 3 (2 − 1/m).

## Where things stand (2026-10-04)
| m | LB | UB |
|---|---|---|
| 4 | sqrt3 ≈ 1.7321 (Rudin–Chandrasekaran 2003) | 1.7333 (CvVW 1994) |
| 5 | 1.7462 (CvVW 1994) | 1.7708 |
| 6 | 1.7730 (CvVW 1994) | 1.8000 |
| 7 | 1.7910 (CvVW 1994) | 1.8229 |

(Sgall 1998 Table 1, full text; the "2013" numbers of the lead are these 1994 values.) Openness: no later improvement
found (F01). Pilot: an exact discretised adversary search with an independent checker reproduces 3/2, 5/3 and the
Faigle–Kern–Turán structure (1.70 for m = 4, 5) (F02), but in its restricted form it cannot reach 1.7069 (m = 4) or
1.72 (m = 5) before a 5–6 GB memory wall (F03), far from the 1994 bounds.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | `OPEN_CONFIRMED_AS_OF_20261004` | m = 5..7 bounds are the 1994 CvVW values, still current |
| F02 | `REPRODUCED_BASELINE` | certified trees for 3/2, 5/3, 1.70 (m = 4, 5); independent checker VALID |
| F03 | `OBSERVED_PATTERN` | restricted discretised search walls out below 1.707 (m = 4) / 1.72 (m = 5) |

## Decision and next gate
PARK (`deep_dive.md` §5): openness passes, but the pilot's falsifiable step failed and comparative advantage is 2.
Owner tasks in `STATUS.md`; unpark only to try K2 (engineered solver reproducing 1.7310 / 1.7462 in ≤ 25 min).

## Reproduce
`bash work/A1_minimax/run_all.sh`

## Existing material elsewhere in the repositories
None. Related: `../PS-L007_online-bin-stretching-bounds/` (same method, same scaling wall).
