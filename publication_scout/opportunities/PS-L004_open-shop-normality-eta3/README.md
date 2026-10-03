# PS-L004 Open-shop normality threshold eta(3)

**Status:** active · **Track(s):** P · **Ladder level:** 2 · **Label:** `REPRODUCED_BASELINE` · **Portfolio role:** secondary

(Interim page written on resume, 2026-10-02 23:05 UTC; rewritten at the end of the run.)

## The question
For O3||Cmax, eta(3) = inf{x : every instance with Lmax >= x * omax is normal (OPT = max(Lmax, dmax))}.
Known: 4 <= eta(3) <= 7 (Sevastianov 1998 as reported by Sevastyanov 2019). Full frozen statement: `STATUS.md`.

## Where things stand
Exhaustive classification of 9 finite integer classes is computed (`work/A1_exhaustive/results/`); its independent
verification is in progress. See `STATUS.md` and `LOG.md`.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F07 | `PROOF_DRAFT` | merge lemma: abnormality is inherited by job merges |

## Next gate
Independent verification of the A1 classification (verification/SPEC.md and checkers).
