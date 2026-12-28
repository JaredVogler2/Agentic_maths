# State-limited characters for phylogenetic trees

[All problems](../README.md) · [Progress log](#progress-log) · [Sources](SOURCES.md) · [Parent project PS-L065](../../publication_scout/opportunities/PS-L065_phylo-critical-leaf-number/README.md) · [Reproduce](REPRODUCE.md)

**Evolutionary biology** · Journal preparation · 28 December 2026

## Research question

Is 3r+1 the exact threshold for every binary tree to attain the minimum number of convex characters with at most r states each, for r ≥ 4?

Can every unrooted binary tree with n ≥ 19 leaves be uniquely specified by just ⌈(n−3)/5⌉ convex characters using at most six states each? A character groups leaves so the connecting subtrees of different states are disjoint. This is the r = 6 case of [Li and Long's conjecture](https://scispace.com/papers/an-explicit-o-r-log-r-threshold-for-attaining-the-semple-k5i1j6480ft5?utm_source=chatgpt&utm_medium=tool) about how much character information suffices in principle.

**Current result.** The [LaTeX manuscript](phylogenetics.tex) proposes **nᵣ = 3r+1 for all r ≥ 4**. If confirmed, this settles Li and Long's Conjecture 7.1, including n₆ = 19 and n₇ = 22. The stronger construction lets the user specify any number of characters from four through n−3. Their state counts differ by at most one. It describes a known tree with ideal characters. It provides no guarantee for inference from measured data.

[Download the nine-page draft](phylogenetics.pdf) · [Build and review the paper](SUBMISSION.md) · [Run the construction](EQUITABLE_TESTS.md) · [Check competitors](FOUR_FITCH.md) · [Earlier bound](LINEAR_BOUND.md) · [Review record](../records/README.md)

## Next test

Seek an external proof review of Lemma 3 and the separated-cherry reduction. Compare the path construction with earlier four-character proofs and check for newer versions of the conjecture.

## Progress log

### 2026-12-28 · Journal preparation and exact competitor counts

The [revised paper](phylogenetics.pdf) and [submission packet instructions](SUBMISSION.md) target the SIAM Journal on Discrete Mathematics. The packet includes a cover letter, portal text, a computational supplement and prior drafts. We corrected the Semple–Steel DOI and recorded the role of AI in the research. Human authorship, proof review, priority and policy checks remain open. No submission has been made.

A [new calculation](CLADE_CHECK.md) counts compatible binary trees directly from their leaf partitions. Every one of 1,926 systems across all free shapes on 7–14 leaves had exactly one realization. So did both 18-leaf examples and an odd reduction on 22 leaves. Deleting any character in the figure examples increased the count to between 27 and 1,197. An additional internal proof review found no substantive gap. The finite tests do not establish the general result.

### 2026-12-28 · Equitable construction, worst-case count and linked quartets

The [new manuscript](phylogenetics.tex) develops the [27 December proof](MANUSCRIPT.md) with a separate lemma on lifting cherries, two figures and a direct argument for the known snowflake obstruction that uses only the nine central edges. Together with the equitable construction this gives the proposed worst-case minimum **max{4, ⌈(n−3)/(r−1)⌉}** for all n ≥ 12 and r ≥ 2. The [review record](SUBMISSION.md) covers nonbinary competitors, the odd remainder, figure checks, PDF compilation and pending human review.

Proposition 5 gives a negative answer to [Li and Long v1, Problem 7.2](https://arxiv.org/abs/2606.06905v1) under their requirement that every adjacent pair of internal edges have linked quartets. Joining the roots of two complete height-h binary trees forces the central quartet to have at least 4(h−1) conflicts. A [separate note](QUARTET_CLOSURE.md) gives a linear bound under an explicit five-taxon closure rule. Its application to Problem 7.3 depends on confirming the intended rule. Neither new argument relies on the earlier computational census. Human proof review, attribution and priority checks remain open.

### 2026-12-27 · Four characters and the proposed exact threshold

The earlier proof left the entire interval 3r+1 through 4r−1 open in general. The [new proof](MANUSCRIPT.md) gives each of the two branches at a fork a color from a different family. Inside each family, colors cycle along paths. One disjoint pair of branch sets at a fork starts the argument that every competing tree must have all the original splits. An odd number of characters sometimes requires first removing one leaf from each of several separated cherries.

For example, the [18-leaf tree](examples/equitable_18_r5.json) that exceeds the old rule's capacity now has a description with [5, 4, 5 and 5 states](results/equitable_18_r5.json). Lowering the cap to four gives [five characters with four states each](results/equitable_18_r4.json). The first uses the path construction directly and the second uses the cherry reduction.

The [split check](EQUITABLE_TESTS.md) recovered 563,309 internal splits across 27,231 trials. A [separate parsimony calculation](FOUR_FITCH.md) found a unique binary topology for each of 1,392 small colorings. Internal proof review checked the distinction between a path in the source tree and membership in a competitor's split, and how to rule out unresolved competitors. The evidence remains subject to external verification and [priority review](SOURCES.md). Earlier entries below record the conclusions at their respective stages.

### 2026-12-27 · Sharing one color across both sides

The [revised manuscript](LINEAR_BOUND.md) lowers the candidate upper bound from 5r−1 to 4r. The [five-character proof](FIVE_SHARED.md) assigns four ordinary colors to two sides of the tree and uses a fifth to balance the counts. If the original sides are too unequal, it changes sides on one subtree. Separate proof review examined the exceptional upward search and the component selection inequalities.

The [3,458 generated tests](results/five_shared.json) include both types of side change. All [10,905](results/five_rooted_3.json) and [676,157](results/five_rooted_4.json) shapes at 18 and 23 leaves with a designated root cherry passed their load and intersection checks. These counts concern rooted shapes. A family in Section 6 shows why the two-pair rule alone cannot settle four characters. External review, priority and the general exact conjecture remain open.

### 2026-12-27 · A general linear bound and a first manuscript

The [draft](LINEAR_BOUND.md) gives the minimum character count whenever six or more characters are required. A shorter argument already suffices for eight or more. The [three-pair lemma](THREE_PAIRS.md) handles the boundary of six and seven. The general interval still open in this approach is 3r+1 through 5r−2 leaves. The lower bound is due to Li and Long.

A [second construction for odd counts](ODD.md) and [verification log](PALETTE_TESTS.md) record 11,770 generated instances, 301 comparisons of character systems against exhaustive sets of small labelled competitors, and a separate recursion for the load lemma. A negative control located a root choice that forces adjacent unit vertices together. Rerooting fixes the obstruction. See [prior art](SOURCES.md) for the comparison and unresolved overlaps. These are internal reviews of a theorem draft.

### 2026-12-27 · Extending the proof to seven states

The [seven-state proof draft](SEVEN.md) combines a lower obstruction at 21 leaves, [independent counts](SEVEN_COUNTS.md) for 22–33 and [structural induction](SEVEN_TAIL.md) from 34. Both insertion and partial splits verified a witness for every required shape. The [run log](results/seven.txt) records 25 inconclusive assignments that were replaced and 89 accepted witnesses requiring all state pairs. A second internal review checked the exceptional path and capacity argument. Both threshold results await expert review and confirmation of novelty.

### 2026-12-27 · Independent verification and a smaller proof

**The proposed threshold of 19 survived the audit.** The [lower-bound argument](LOWER.md) constructs an 18-leaf tree that any three admissible characters fail to identify uniquely. A separate [direct span check](results/snowflake.txt) produced a different compatible tree for all 480 eligible colorings. This recovers a known lower bound.

The previous two verifiers shared the same search method. The [new check](CLOSURE.md) derives mandatory tree splits without searching competing trees. It verified all **11,542,983** original witnesses, with an independent labelled count at each size and matching file digests. Just one 23-leaf witness needed additional state pairs. All 20 internal splits then followed without modifying the witness. [Output](results/closure.txt).

A [five-color construction](FIVE.md) now covers 24–28 leaves by reduction and local templates. This would cut the required finite cases by **98.2%**, to the 206,993 shapes at 19–23 leaves. The full check remains available even if this simplification needs revision. We checked the capacity argument and simultaneous attachments in the [larger-tree draft](ARGUMENT.md) and found no counterexample. This is an internal proof audit. External review and priority remain open.

### 2026-12-27 · Full finite check and general proof draft

**We have a candidate argument for every n ≥ 19.** The [proof draft and reproduction commands](ARGUMENT.md) combine a complete finite check through 28 leaves with two constructions for larger trees. If the argument holds and the lower bound in the [source audit](../../publication_scout/opportunities/PS-L065_phylo-critical-leaf-number/STATUS.md) applies as stated, the six-state threshold in [Li and Long's conjecture](https://arxiv.org/abs/2606.06905) is exactly 19. Expert review and a priority check are outstanding.

- **19–28 leaves.** [Two checks](results/verified_window.txt) found a defining set for every one of **11,542,983** unlabelled shapes. The new 24–28 range accounts for 11,335,990 of them. The [generator](scripts/census.cpp) and [second verifier](scripts/second.cpp) agree with the [centroid count](results/count_window.txt) and the [independent dissymmetry count](results/dissymmetry.txt). Both uniqueness checks use the same split criterion. [File digests](results/census.sha256) make it possible to compare regenerated witnesses without storing large files here.
- **At least 29 leaves, up to eight cherries.** The [six-color construction](SIX.md) handles adjacent branching points for any intervening path lengths. The [local checker](scripts/six.py) covers all 1,309 labelled branching trees of orders three through six and 57 load profiles. [Results](results/six.txt). A [preliminary seven-color check](scripts/clusters.py) with stronger path restrictions is retained for comparison ([output](results/clusters.txt)).
- **At least 29 leaves, nine or more cherries.** Remove one leaf from each of five well-separated pairs. [The lifting proof](ARGUMENT.md#3-nine-or-more-cherries-from-29-leaves-onward) shows how one extra character forces all five pairs back into position. Each application reduces the proof to a tree with five fewer leaves.

The older entries below record intermediate questions at the time of each check. The latest draft supersedes the earlier 24–63 search range.

### 2026-12-27 · Conditional reduction for trees with few cherries

The [extended argument](SEPARATED.md#extension-to-trees-with-at-most-eight-cherries-and-at-least-64-leaves) assigns distinct colors around each connected group of internal vertices lacking leaf neighbors. It treats trees with at most eight cherries from 64 leaves onward, including adjacent branching points. If the construction and previous lifting argument both survive review, **the smallest counterexample would have to lie between 24 and 63 leaves**. The extension is a proof draft. The tests below do not verify its full scope.

### 2026-12-27 · A construction for all sizes in a restricted family

The [proof draft](SEPARATED.md) covers every n ≥ 19 when no two internal vertices without leaf neighbors are adjacent. Balance a proper edge coloring, remove each color to obtain one convex character, then reconstruct the tree by adding a single leaf at each step using forced four-leaf relationships. This handles arbitrarily long paths in the reduced skeletons under the stated separation condition. At this stage adjacent branching points still needed a construction.

The [deterministic construction](scripts/separated.py) passed the insertion verifier on all **16,744** matching shapes in the 19–23 census. [Counts by size](results/separated.txt). Run `python3 scripts/separated.py "$d/insert"` after compiling the verifier below. This is computational corroboration, pending external review.

### 2026-12-27 · Two finite cases completed and the 21-leaf archive rechecked

We generated four characters with at most six states each for **every 22- and 23-leaf shape**. A second implementation parsed the witnesses, canonicalized the unlabelled trees independently and counted compatible binary realizations. The [counts](results/second.txt) agree with the [earlier recurrence](results/tree_counts.txt). Relabelling the leaves transports each solution to every labelling of its shape.

| Leaves | Distinct shapes | Unique realizations | Scope |
|---|---:|---:|---|
| 21 | 23,846 | 23,846 | All archived certificates rechecked |
| 22 | 52,233 | 52,233 | New constructions and second check |
| 23 | 114,796 | 114,796 | New constructions and second check |

This fills the two missing base sizes for the [proposed five-leaf induction](../../publication_scout/opportunities/PS-L065_phylo-critical-leaf-number/findings/F06_general-cherry-induction-reduction/FINDING.md). At this stage the induction needed review, and the families with few separated cherries needed constructions. The two new programs share a mathematical criterion, so agreement cannot rule out a common proof error.

#### Why the checks work

1. Enumerate each tree by its leaf-weighted centroid, as in [the counting pilot](REPRODUCE.md). Partition its internal edges into four matchings, each of size at most five. Cutting one matching gives at most six components and a convex character on the leaves.
2. For any cut edge, each endpoint belongs to its component's leaf span. The other two directions each reach a leaf because no vertex has two edges of the same color. Contracting the cut edge would make the two spans intersect. Thus every internal edge is distinguished.
3. Start from the unique three-leaf tree. Insert each next leaf by subdividing every possible edge. Every labelled binary tree has exactly one predecessor by pruning the last leaf. A nonconvex restriction cannot become convex by adding leaves. On a binary tree, two different state spans meet precisely when some edge splits both states. At a shared internal vertex each span uses at least two of three branches, forcing a common edge.
4. Stop counting at two. One realization means the source tree is unique, since the source is itself compatible. Any compatible nonbinary tree has a compatible binary refinement, so it would have to be a contraction of the unique tree. Step 2 rules this out.

The [archive check](scripts/check_trees.py) reconstructed each 21-leaf shape from its internal cuts, compared its canonical code to the archive and rejected all 239 controls formed by dropping one character. [Output](results/check.txt). The [generator](scripts/extend.py) uses seeded, balanced greedy coloring with restarts and the [first verifier](scripts/insert.cpp). Its [chunk digests](results/extend.txt) allow deterministic replay. The [second verifier](scripts/second.cpp) uses a different split representation and independent tree parser. Both were run on the full generated files.

#### Reproduce

From this folder with Python 3.12 and GCC 14, run with assertions enabled. Witness files are regenerated in a temporary directory. Each line encodes a tree and its internal-edge colors, in preorder.

```bash
set -eu
d=$(mktemp -d)
g++ -O3 -std=c++17 scripts/insert.cpp -o "$d/insert"
g++ -O3 -std=c++20 -fopenmp scripts/second.cpp -o "$d/second"
curl -fsSL https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/ca2b92daa4a9ff3d9bdbba2df05d7848d629eee0/publication_scout/opportunities/PS-L065_phylo-critical-leaf-number/work/results/r6_n21.jsonl.gz -o "$d/21.gz"
python3 scripts/check_trees.py "$d/21.gz" "$d/insert" > "$d/check.txt"
diff -u results/check.txt "$d/check.txt"
python3 scripts/extend.py "$d/insert" "$d" > "$d/extend.txt"
diff -u results/extend.txt "$d/extend.txt"
for n in 22 23
do
  "$d/second" "$n" "$d/witness$n.txt"
done > "$d/second.txt"
diff -u results/second.txt "$d/second.txt"
```

### 2026-12-27 · Initial pilot

[PS-L065](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L065_phylo-critical-leaf-number/STATUS.md) reports certificates through 21 leaves and a partial second check at 21. Our [independent shape count](results/tree_counts.txt) matched those census sizes and counted **52,233** shapes at 22 leaves and **114,796** at 23. Of these, 46,515 and 94,308 respectively have at most eight cherries (pairs of leaves sharing a neighbor). The [12 reduced families](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L065_phylo-critical-leaf-number/findings/F07_bounded-cherry-skeleton-compression/FINDING.md) describe this class.

#### Original pilot files

- [Run instructions](REPRODUCE.md)
- Code — [tree_counts.py](scripts/tree_counts.py)
- Saved outputs — [tree_counts.txt](results/tree_counts.txt)
