# F01 Baseline: published boundaries n_3 = 8, n_4 = 13, n_5 = 16 reproduced by exhaustive computation over tree shapes

Opportunity: PS-L065 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
Over all unrooted binary tree shapes (counts 2, 4, 6, 37, 66, 135, 265, 552, 1132, 2410, 5098 for n = 7, 8, 9, 12, ..., 19;
these agree with OEIS A000672 as recalled, UNVERIFIED_FROM_MEMORY), with m = ceil((n-3)/(r-1)) characters of at most r
states:

| r | n | m | tight m(r-1)=n-3 | shapes | definable | NOT definable |
|---|---|---|---|---|---|---|
| 3 | 7 | 2 | yes | 2 | 1 | 1 (the 3-star-core tree; no admissible partition exists) |
| 3 | 8, 9 | 3 | no / yes | 4, 6 | all | 0 |
| 4 | 12 | 3 | yes | 37 | 35 | 2 (snowflake tree + one non-snowflake tree, see F03) |
| 4 | 13, 14, 15 | 4 | no, no, yes | 66, 135, 265 | all | 0 |
| 5 | 15 | 3 | yes | 265 | 251 | 14 (9 snowflake trees + 5 non-snowflake, see F03) |
| 5 | 16, 17, 18, 19 | 4 | no, no, no, yes | 552, 1132, 2410, 5098 | all | 0 |

This reproduces the boundary witnesses n_3 > 7, n_4 > 12, n_5 > 15 and the base cases n = 16..19 of Long-Wang's
Theorem 7 (which they verified by hand), and n = 13..15 of Bordewich-Semple's n_4 = 13. It does not reproduce the
inductive steps (n beyond the table).

"Definable" = an explicit set of edge-cut characters whose 5-point quartet closure is all of Q(T) (sound certificate,
`verification/SPEC.md` P1). "NOT definable" (tight cases only) = every partition of the internal edges into matchings
of size r-1 fails, each failure certified by an explicit alternative binary tree from the SAT check (P2), which is
rebuilt and re-checked quartet by quartet.

## Evidence
`work/results/r{r}_n{n}.jsonl[.gz]` (one record per shape, with the blocks of the defining set), `work/results/summary.jsonl`,
`work/search.py`, `work/phylo.py`. Reproduce: `cd work && python3 count_shapes.py 19 && python3 search.py 5 15 200 1`
(about 2 minutes).

## Verification
Independent implementation `verification/verify_independent.py` (no shared code; enumerates ALL binary trees with C
convex by leaf insertion, convexity from spans): confirmed all 66 certificates for (r,n) = (4,13), 56 for (5,16) and 102
for (5,19) (every 10th / 50th record); for each, dropping one character is rejected (negative control, required by the
Semple-Steel bound). Exhaustive non-definability of the 12-leaf snowflake tree and of the 12-leaf non-snowflake tree
(r = 4) and of one 15-leaf non-snowflake tree (r = 5) re-derived by the independent verifier (see F03 and
`verification/independent_and_n23.log`). Caveat: both implementations were written by the same agent session
(correlated verification).

## Novelty
Novelty class: rediscovery of known results (n_3, n_4, n_5 thresholds) with a stronger, computer-checked verification
of the finite base cases. The computer check of Long-Wang's hand-verified base cases n = 16..19 is a modest
"stronger or certified verification of a known claim" (S2 is an unrefereed preprint).

## Caveats and open questions
"r-state" is taken as "at most r states" (S1); S2 uses "exactly r". Lower-bound (non-definability) claims are made only
for tight cases.

## Provenance
Agent session 2026-10-03 (Daily Autonomous Discovery Program, PS-L065). No owner direction beyond the program brief.
Private.

## Promotion
Not promoted.
