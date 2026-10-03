# Red-team replication of F02 (r = 6, n = 19 and 20): every certificate checked

Date: 2026-10-03. Replicator: an independent red-team subagent. It is the same model family as the discovery agent, so agreement between the two is **correlated evidence**, not independent proof.
Code: `red_team/replication_2026-10-03/`. It does not import from `work/` or `verification/` and shares no code with them. I read only SPEC.md (for the definitions) and the certificate files.

## Verdict
**Reproduced, not refuted.** All 16118 certificates pass a check that uses a different algorithm: 5098 of 5098 for n = 19 and 11020 of 11020 for n = 20. The certificate shapes are exactly the set of all unrooted binary shapes with 19 and 20 leaves.

## What I checked, and how
1. **The tree is rebuilt from the certificate alone.** I did not use their vertex numbering or the pickle file. In each record, the 4 blocks must use n-3 distinct edges. These edges must span n-2 vertices and form a connected tree in which every vertex has degree 1 to 3. Each internal vertex v then gets 3 - deg(v) leaves. Every record met these conditions. So the blocks partition the internal edges, as F02 says.
2. **The characters** are the leaf partitions given by the components of the internal tree minus each block. The largest number of states seen was 6, so every character has at most 6 states, and each certificate has 4 characters.
3. **Convexity on T** is checked straight from the definition: the minimal spanning subtrees of the states must be pairwise vertex-disjoint.
4. **Uniqueness among binary trees** uses a new algorithm, not quartet closure, SAT or leaf insertion. Two facts make it work:
   - **Lemma.** On a binary tree T', every character is convex exactly when every nontrivial split A|B of T' has, for each character, at most one state with leaves on both sides.
     - Proof: a binary tree on 4 leaves displays exactly one quartet. So xx'|yy' fails on T' exactly when some split puts x and y on one side and x' and y' on the other, with x, x' in one state and y, y' in another. That puts two states on both sides of the split.
   - **Search and count.** I listed every admissible bipartition of X by backtracking with pruning (at most 32 per tree). I then counted the binary trees whose splits are all admissible, using a DP over clades rooted at leaf 0.
   - **Result.** In every case the count was exactly 1, and T's n-3 splits were all admissible.
5. **Non-binary trees.** For every internal edge e, contracting e makes C non-convex. This was checked directly from the spanning subtrees. So T is the only phylogenetic X-tree on which C is convex, which is the frozen definition of "defines".
6. **Shapes.** I wrote my own canonical form (tree centre plus AHU encoding).
   - The certificates give 5098 and 11020 distinct shapes.
   - I enumerated all shapes independently by inserting leaves (n = 4..20): 5098 and 11020.
   - I also counted them with a centroid formula built on Wedderburn-Etherington numbers: 5098 and 11020. This matches OEIS A000672.
   - The certificate shape sets are identical to the enumerated sets.

## Negative controls (all behaved as expected)
- **Drop any one character.** All 4 x 16118 = 64472 three-character subsets were rejected: they leave more than one binary tree. Semple-Steel requires this.
- **Delete one random cut edge from one block.** 16118 of 16118 were rejected, as they must be: an edge left undistinguished cannot define the tree.
- **Move one edge to another block (for information only).** 575 of 943 were rejected. This is not expected to fail every time.

## Validating the checker itself
- **Against brute force.** I compared the DP count with brute force over all labelled binary trees for n = 5..8 (up to 10395 trees): 475 cases, 0 mismatches.
  - Caveat: almost every case had count 3 or more. So the agreement mainly tests the count, and only weakly tests the count = 1 boundary.
- **Exhaustive boundary test, r = 3, n = 6 and 7.** This search covers all leaf partitions with at most 3 blocks that are convex on T, so it does not rely on the edge-cut reduction.
  - **n = 7:** one shape is definable by 2 characters and one is not. This agrees with their r3_n7.jsonl.
  - **n = 6:** the 3-cherry snowflake is **not** definable. Their r3_n6.jsonl records it as `UNRESOLVED`. This is a minor gap in their search output and does not affect F02. It is correct in theory: any 2 cut edges meet at the centre, so neither is distinguished.

## Hidden assumptions and how the source is read
- **"At most r states."** The frozen statement quotes Li-Long (arXiv:2606.06905) on this. I confirmed the abstract, the bounds 3r+1 <= n_r and Conjecture n_r = 3r+1 against the arXiv abstract page. I did not re-read the full text for the state-count definition.
  - Under the Long-Wang convention of exactly r states, a character with fewer states could be refined by cutting pendant edges. That keeps convexity and only adds quartets, so the conclusion carries over. I did not run that check.
- **Lower bound.** The characters must number at least ceil((n-3)/(r-1)) = 4, so 4 characters means d_6(19) = d_6(20) = 4 exactly.
- **Labels.** Results for shapes extend to all leaf labellings, because relabelling commutes with everything above.
- **Scope.** F02 covers only n = 19 and 20. It says nothing about n >= 21, so it is not evidence that n_6 = 19 by itself.

## Counts
16118 certificates fully verified, 64472 + 16118 negative controls, 943 informational perturbations, 475 brute-force self-tests, and 4 boundary shapes. Compute was about 2.5 CPU-minutes on one core.

Logs: `replication_2026-10-03/{run_n19,run_n20,shapes,selftest,boundary_r3}.log`.
