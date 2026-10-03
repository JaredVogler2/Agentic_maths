# Red-team replication: checker soundness (SPEC.md F1-F4), PS-L065

Date: 2026-10-03. Replicator: independent red-team subagent (same model family as the discovery agent, so agreement
is **correlated evidence**, not independent confirmation by a different reasoner).
Code: `replication_2026-10-03/soundness_F2F4/brute.py`, output `.../soundness_F2F4/brute_output.txt`.
No code was imported from or copied out of `work/` or `verification/`. Only `verification/SPEC.md` and `deep_dive.md`
section 1 (the definitions) were read. Compute: about 15 s of CPU on one core.

## Claim under attack
For binary T and C convex on T: C defines T iff T is the only binary tree displaying Q(C) (F4). In the tight case
m(r-1) = n-3, the defining characters can WLOG be taken as chi_B, where the B_i are internal-edge matchings of size r-1
that partition E0(T) (F2 and F3). F1 says every convex character equals chi_F for some edge set F with |F| = k-1.

## 1. Proof audit (by hand, assuming the claim is false)
* **F1.** True. Contract the k disjoint spans, root at one span, and cut the parent edge of each other span. That
  gives k-1 edges, and each component contains exactly one span. Every leaf lies in some span, because a singleton's
  span is the leaf itself.
* **F2.** True. A singleton class contributes no quartets, so merging it into another class only adds quartets. T
  still displays them because the merged character is convex. So the set of trees with C convex can only shrink, and
  T stays in it.
* **F3.** True. Suppose e = uv is distinguished by chi. Then u lies in span(A) and v in span(B) with A != B, so u and v
  are in different components of T-F, which forces e in F. This holds for *every* F that represents chi. A vertex
  shared by two edges of F has degree <= 1 in its component and is not a leaf of X, so it is not in any span.
  Combined with Semple-Steel (every internal edge must be distinguished), sum |B_i| <= m(r-1) = n-3 = |E0| forces the
  B_i to be pairwise disjoint matchings of size exactly r-1. Under the "exactly r states" convention (Long-Wang) the
  reduction is the same: chi_B for a matching B of r-1 internal edges has exactly r non-empty classes.
* **F4.** True. aa'|bb' is displayed iff the paths a-a' and b-b' are disjoint, and this holds in non-binary trees too.
  A non-binary alternative T' refines to a binary T'' that still has C convex. If T'' = T, then T' = T/e for some
  undistinguished e, and the three resolutions of T/e would all be binary alternatives. The argument has no gap.
* P1 (5-point closure) and the UNSAT direction of P2 are sound as described. Both only shrink the set of binary
  trees that display Q(C).

## 2. Independent computation (different algorithm)
* All phylogenetic X-trees, **including non-binary ones**, are enumerated as compatible split systems (all subsets of
  binary split sets). Counts: n = 5/6/7/8 give 26/236/2752/39208 trees, with 15/105/945/10395 binary trees and
  1/2/2/4 binary shapes. These match the known sequences.
* Convexity uses the split criterion: spans are disjoint iff some edge (pendant included) separates the two classes.
  It was cross-checked against explicit-graph Steiner spans on all trees with all <=3-block partitions: 1066 pairs at
  n = 5 and 28792 at n = 6, with 0 mismatches.
* Characters are **all set partitions with <= r blocks** that are convex on T. There is no edge-cut parametrisation, so
  F1 is not assumed.
* "Defines" is decided straight from the definition: the set of ALL trees on which C is convex must be exactly {T}.
* For every m-subset C, the tests are:
  * F4: whether definability agrees with uniqueness among binary trees.
  * F3: whether the distinguished-edge sets of a defining C cover E0. In the tight case, whether they are matchings of
    size r-1 that partition E0.
  * F2: whether every convex singleton merge keeps definability, and whether such a merge always exists.
  * Reduction: whether "some defining set exists" equals "some partition of E0 into matchings, used as chi_B, defines
    T".
  * Bound: whether every character distinguishes at most k-1 edges.

| (n,r,m) | tight | subsets checked | defining | shapes definable | violations (F4/F3/F2/reduction/bound) |
|---|---|---|---|---|---|
| 5,2,2 | y | 28 | 1 | 1/1 | 0/0/0/0/0 |
| 6,2,3 | y | 240 | 2 | 2/2 | 0 |
| 7,2,4 | y | 990 | 2 | 2/2 | 0 |
| 8,2,5 | y | 8008 | 4 | 4/4 | 0 |
| 5,3,1 | y | 23 | 0 | 0/1 | 0 |
| 6,4,1 | y | 146 | 0 | 0/2 | 0 |
| 7,3,2 | y | 3192 | 1 | 1/2 | 0 |
| 8,6,1 | y | 2324 | 0 | 0/4 | 0 |
| 6,3,1 / 7,3,1 (below the Semple-Steel bound, negative controls) | n | 76 / 114 | 0 / 0 | 0 | 0 |
| 6,3,2 | n | 1406 | 5 | 1/2 | 0 (4 F2 merges) |
| 7,4,2 | n | 19740 | 9 | 1/2 | 0 (12 F2 merges) |
| 8,3,2 | n | 12640 | 0 | 0/4 | 0 |
| 8,4,2 | n | 119560 | 5 | 1/4 | 0 (4 F2 merges) |
| 8,3,3 | n | 328640 | 123 | 4/4 | 0 (96 F2 merges) |

In total, **497,127 character subsets** were checked across 15 (n,r,m) cases, with **zero** violations of F2, F3, F4,
the matching reduction, or the distinguishing bound. The boundary checks agree with the literature:
* n_3 = 8. At n = 7, the 3-cherry shape is not definable by two 3-state characters and the caterpillar is. At n = 8,
  all 4 shapes are definable by three 3-state characters.
* No set below the Semple-Steel bound defines any tree.

## 3. Limitations and hidden assumptions
* The exhaustive check covers only n <= 8, because enumerating all non-binary trees at n = 9 costs too much. It
  confirms the reduction on small cases. Correctness for n = 12-23 rests on the proof audit in section 1, which found
  no gap.
* Fewer than 100 F2 merges occur, and none in the tight cases, because tight defining sets never contain pendant
  cuts. F2 therefore matters only in the non-tight cases and is lightly tested.
* This audits the *reduction* only. It does not re-run the discovery agent's search code, SAT encoding or
  certificates. An implementation bug there (for example in the tree rebuild inside `tree_from_quartets`) is outside
  this check.
* "At most r" (Li-Long) and "exactly r" (Long-Wang) give the same reduction in the tight case. In the non-tight case
  "at most r" is the weaker requirement, and the code uses it, consistent with S1.

## Verdict
Not refuted; reproduced (proof audit plus 497,127 exhaustively checked subsets for n <= 8, 0 violations). The caveat
is correlated evidence, because the replicator is from the same model family.
