# F05 Regular family a = (N+1, ..., 2): certified optima for N = 5..27, all with the period-4 rank pattern

Opportunity: PS-L017 · Date found: 2026-10-04 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
For the regular instances a = (N+1, N, ..., 2) and every N = 5..27, the optimum is unique up to the mirror image.
List the remaining elements c_1 > c_2 > ... in descending order and put c_1 on the right branch. The optimum then places
them by the period-4 pattern R L L R R L L R R ...: c_1 last, c_2 and c_3 first, c_4 and c_5 next-to-last, and so on.

In schedule form: (N+1, N−1, N−2, N−5, N−6, ..., 2, ..., N−4, N−3, N), up to the mirror. For N = 16 this is
(17, 15, 14, 11, 10, 7, 6, 3, 2, 4, 5, 8, 9, 12, 13, 16), the second sequence of S1 Example 3; its mirror is the first.

The exact optimal values are tabulated in `work/A2_structure/regular_table.md`. For example, N = 27 gives
11,762,954,037,504,500,398,857,374,546.

This is computationally certified (exhaustive over all 2^(N−2) V-shapes, which suffices by Property 3) for N <= 27.
The pattern is conjectured for all N.

## Evidence
- `work/A2_structure/regular_flip.txt` and `regular_noflip.txt` (C, int128 with overflow guard).
- `regular_table.py` → `regular_table.md`, with an independent Python re-derivation for N <= 23 (19 rows agree).

## Verification
Two implementations agree for N <= 23. N = 24..27 rest on C only; the overflow guard passed (bit bound < 125.5).
Agent-only check.

## Novelty
Novelty class (§10): stronger or certified verification of a known claim for N = 9, 15, 16 (S1 Examples 1-3). For the
other N we cannot classify it: the pattern may be known. The candidates are Gawiejnowicz-Kurc-Pankowska DAM 2006
(signatures; "regular" sequences) and Gawiejnowicz's 2008/2020 books, none of which was read. So: no novelty claimed.

## Caveats and open questions
A proof of the pattern for all N would need the structure of the regular family. Its value depends on the unread
sources.

## Provenance
claude/jolly-faraday-q88f9i, 2026-10-04. Reproduce: `cd work/A2_structure && python3 regular_table.py 23`.

## Promotion
Not promoted.
