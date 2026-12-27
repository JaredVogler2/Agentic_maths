# PS-L065 Critical leaf number n_r for r = 6, 7 (convex r-state characters defining binary phylogenetic trees)

> **Update · 27 December 2026.** The [Problem 08 manuscript](../../../problems/08-six-state-phylogenies/MANUSCRIPT.md) now proposes the exact threshold for every r ≥ 4 by an argument independent of the finite census. See the [dated log and checks](../../../problems/08-six-state-phylogenies/README.md). External proof and priority review are pending. The material below preserves the earlier project state.

**Status:** active · **Track(s):** P · **Ladder level:** 3 · **Label:** `PROOF_DRAFT` · **Portfolio role:** none (returns to randomized pool)

## The question
d_r(n) = max over binary phylogenetic trees T with n leaves of the least number of convex characters with at most r
states that define T (T is the only phylogenetic tree on which they are all convex). Semple-Steel:
d_r(n) >= ceil((n-3)/(r-1)). n_r is the least N with equality for all n >= N. Li & Long,
arXiv:2606.06905 (Jun 2026), prove 3r+1 <= n_r <= ceil(64(r-1)log2(r+1))+3 and pose Conjecture 7.1:
**n_r = 3r+1**. Target here: n_6 = 19 and, secondarily, n_7 = 22.

## Why it matters
This is an exact threshold for how much homoplasy-free multi-state information is needed to determine a tree. The
conjecture is posed in print, the Long group has two recent preprints on the line, and Long-Wang explicitly identify
r >= 6 base-case verification and structural induction as bottlenecks.

## Why an agent can win here
Definability for a proposed character set is certificate-friendly; the finite base window is an exhaustive shape
problem; and the infinite part can be reduced to structural statements about the internal tree skeleton.

## Where things stand
* Openness: checked again 2026-10-03. The newest located source remains Li-Long arXiv:2606.06905 and still states
  n_r = 3r+1 as a conjecture. A same-day search found no later arXiv settlement of n_6.
* F01 baseline: n_3=8, n_4=13, n_5=16 boundaries and published small-state base cases reproduced.
* F02: r=6, every shape with n=19 and n=20 is defined by four at-most-6-state characters.
* **F05 recovered/integrated this run:** r=6, every one of the **23,846** n=21 shapes has a four-character
  certificate. A separate implementation rechecked 120 certificates and rejected 120 drop-one-character controls.
* F04 probes: no failure in 600 sampled/adversarial n=23 r=6 trees; r=7 n=22/n=27 samples also positive.
* **F06 proof draft:** for n>=7 the graph joining pairs of cherries separated by fewer than three interior edges is a
  matching. Hence c cherries contain at least ceil(c/2) pairwise 3-separated cherries. More generally, a tree with
  at least 2r-3 cherries has r-1 separated cherries and admits the Long-Wang leaf-deletion induction step whenever the
  n-(r-1) case is known. For r=6, every tree with at least **nine cherries** reduces from n to n-5.
* **F07 structural compression:** after deleting taxon leaves and suppressing degree-2 internal vertices, every tree with c<=8 cherries belongs to one of only **12 reduced skeleton topologies**; the remaining freedom is a positive-integer path-length vector with at most 13 coordinates. Thus the r=6 induction route has two precise remaining pieces: n=22,23 and a symbolic construction over these 12 topology families.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | REPRODUCED_BASELINE | n_3, n_4, n_5 boundaries and Long-Wang base cases reproduced |
| F02 | CANDIDATE_CONSTRUCTION | r=6: all 5,098 + 11,020 shapes with n=19,20 have four-character certificates |
| F03 | OBSERVED_PATTERN | non-snowflake state-limited obstructions at n=3r (r=4,5) |
| F04 | OBSERVED_PATTERN | no non-definable tree in r=6 n=23 / r=7 n=22,27 samples |
| F05 | CANDIDATE_CONSTRUCTION | r=6 n=21: all 23,846 shapes have four-character certificates |
| F06 | PROOF_DRAFT | cherry packing + established induction architecture reduce r=6 to the <=8-cherry class; method itself has r=4/r=5 prior art |\n| F07 | PROOF_DRAFT | <=8-cherry trees compress to 12 reduced skeleton topologies with <=13 integer path-length parameters |

## Next gate
Use two attack classes rather than drifting down a table:
1. **compute lane:** checkpointed exhaustive r=6 n=22 and n=23, with independent census/certificate checks;
2. **theory lane:** the compression is now done (F07): attack the 12 reduced skeleton topologies with symbolic path lengths and test a uniform five-cut-edge construction, recording exact parameter inequalities/exceptions.\n\nPromotion past ladder 3 requires an adversarial proof audit of the r=6 reduction and a second algorithmic/census check of the finite base artifacts. Bordewich-Semple 2015 has now been read in full; the induction method is not treated as standalone novelty.
