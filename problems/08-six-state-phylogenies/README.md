# Six-state phylogenetic trees

[All problems](../README.md) · [Sources](SOURCES.md) · [Parent project PS-L065](../../publication_scout/opportunities/PS-L065_phylo-critical-leaf-number/README.md) · [Reproduce](REPRODUCE.md)

**Evolutionary biology** · Pilot · 27 December 2026

## Research question

Can every unrooted binary tree with n ≥ 19 leaves be uniquely specified by just ⌈(n−3)/5⌉ convex characters using at most six states each? A character groups leaves so the connecting subtrees of different states are disjoint. This is the r = 6 case of [Li and Long's conjecture](https://scispace.com/papers/an-explicit-o-r-log-r-threshold-for-attaining-the-semple-k5i1j6480ft5?utm_source=chatgpt&utm_medium=tool) about how much character information suffices in principle.

## Evidence and limits

[PS-L065](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L065_phylo-critical-leaf-number/STATUS.md) reports certificates through 21 leaves and a partial second check at 21. Our [independent shape count](results/tree_counts.txt) matched those census sizes and counted **52,233** shapes at 22 leaves and **114,796** at 23. Of these, 46,515 and 94,308 respectively have at most eight cherries (pairs of leaves sharing a neighbor). The [12 reduced families](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L065_phylo-critical-leaf-number/findings/F07_bounded-cherry-skeleton-compression/FINDING.md) describe this class.

## Next test

Verify the full 21-leaf certificates, then partition both new sizes by cherry count. The proposed induction removes five leaves, so the 22 and 23 bases still need full coverage. For larger sizes, try a uniform construction on each remaining family. A failed heuristic does not certify an obstruction. Counts alone say nothing about definability.

## Files

- [Run instructions](REPRODUCE.md)
- Code — [tree_counts.py](scripts/tree_counts.py)
- Saved outputs — [tree_counts.txt](results/tree_counts.txt)
