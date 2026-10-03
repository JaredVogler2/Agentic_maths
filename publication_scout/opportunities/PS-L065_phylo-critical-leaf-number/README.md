# PS-L065 Critical leaf number n_r for r = 6, 7 (convex r-state characters defining binary phylogenetic trees)

**Status:** active · **Track(s):** P · **Ladder level:** 3 · **Label:** `OPEN_CONFIRMED_AS_OF_20261003` · **Portfolio role:** exploratory

## The question
d_r(n) = max over binary phylogenetic trees T with n leaves of the least number of convex characters with at most r
states that define T (T is the only phylogenetic tree on which they are all convex). Semple-Steel: d_r(n) >=
ceil((n-3)/(r-1)). n_r = least N with equality for all n >= N. Known: n_3 = 8, n_4 = 13, n_5 = 16; for r >= 4,
3r+1 <= n_r <= ceil(64(r-1)log2(r+1))+3 and **Conjecture 7.1 (Li & Long, arXiv:2606.06905, Jun 2026): n_r = 3r+1**.
Target: n_6 (conjecturally 19) and n_7 (conjecturally 22).

## Why it matters
It is the exact data requirement for convex (homoplasy-free) multi-state characters to pin down a tree; the
conjecture is posed in print, two preprints in 10 months (Long group) show active interest, and S2 names the base-case
verification for r >= 6 as the bottleneck.

## Why an agent can win here (§5)
Definability of a given tree by given characters is cheap to certify (5-point quartet closure; exact SAT for the
converse); the hard part of the published proofs is exhaustive base-case analysis over tree shapes, which is exactly
what computation does well. The infinite part needs an inductive step (Long-Wang's leaf-deletion induction generalized
from 4 to 5 leaves plus special trees), which is human-style proof work.

## Where things stand
* Openness: confirmed 2026-10-03 (deep_dive.md §2; S1 is the newest source and states the conjecture open).
* Baseline reproduced (F01): n = 7 (r=3), n = 12 (r=4), n = 15 (r=5) non-definable witnesses; all shapes definable for
  r=4, n=13..15 and r=5, n=16..19 (Long-Wang's hand-checked base cases).
* New data (F02): r = 6, every shape with n = 19 and n = 20 is defined by 4 six-state characters (explicit
  certificates; 315 re-checked by an independent implementation).
* Probes (F04): r = 6, n = 23 (tight) 600 sampled/adversarial trees all definable; r = 7, n = 22 and n = 27 samples all
  definable. F03: state-limited obstructions beyond the snowflake exist at n = 3r (r = 4, 5).

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | REPRODUCED_BASELINE | n_3, n_4, n_5 boundaries and Long-Wang base cases reproduced exhaustively |
| F02 | CANDIDATE_CONSTRUCTION | r = 6: all 5098 + 11020 shapes with n = 19, 20 defined by 4 six-state characters |
| F03 | OBSERVED_PATTERN | non-snowflake state-limited obstructions at n = 3r (1 shape r=4, 5 shapes r=5) |
| F04 | OBSERVED_PATTERN | no non-definable tree in samples at r=6 n=23 and r=7 n=22, 27 |

## Next gate
Exhaustive r = 6 check for n = 21, 22, 23 (the tight value n = 23 is the first place a counting obstruction can
appear); then write the inductive step (delete one leaf from each of 5 pairwise far-apart cherries, Long-Wang
Thm 7 style) and handle trees without 5 such cherries.
