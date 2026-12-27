# Why the threshold cannot be below 19

[Problem](README.md) · [Upper bound draft](ARGUMENT.md) · [Direct check](scripts/snowflake.py) · [Output](results/snowflake.txt)

**Independent lower-bound derivation, 27 December 2026.** This recovers the known lower bound attributed to [Li and Long](https://arxiv.org/abs/2606.06905) in the [project source audit](../../publication_scout/opportunities/PS-L065_phylo-critical-leaf-number/STATUS.md). It uses a snowflake obstruction and makes no claim of novelty. We follow the convexity and uniqueness conventions of the [upper bound draft](ARGUMENT.md).

## The 18-leaf example

Take a central vertex joined to three arm vertices. Attach two rooted branches to each arm. Each branch consists of a root with one taxon neighbor and one cherry parent bearing two more taxa. All 18 taxa have distinct labels. The resulting binary tree has 15 internal edges. The target count at this size is ⌈(18−3)/5⌉ = 3. We show that **no three characters with at most six states each can define this tree**.

## Why three characters would force a proper coloring

A character distinguishes an internal edge if its endpoints belong to the spans of different states. Every internal edge needs to be distinguished. Otherwise contracting it leaves all state spans disjoint for each character. Even if only binary competitors are allowed, resolving the contracted vertex differently preserves convexity. A new intersection after refinement would project to an intersection before it.

For a convex character with s states, contract each of its s vertex-disjoint spans to one vertex. The edges between the s resulting state vertices form a forest, hence at most s−1 edges. These are precisely its distinguished edges. Equality forces the state vertices to form a connected subtree. There can then be no vertices outside this subtree, since any attached branch would terminate in a leaf and every taxon is already in a state span. Therefore, in the equality case the components obtained by cutting all distinguished edges give exactly the original character.

Three characters can distinguish at most 3·5 = 15 edges in total. To reach 15, each must attain equality with six states, and every edge must be distinguished exactly once. Color each internal edge by its distinguishing character. A vertex in a state span uses at least two incident edges within that span if it is internal, since the span is minimal and its terminals are taxa. Hence two incident edges cannot have the same color. This forces a proper coloring, with five edges in each color.

## Rearranging the six branches

Name the three colors 0, 1 and 2. Name each arm by the color i of its central edge. Its two branch attachments have the other two colors. Write `B[i,j]` for the entire branch attached to arm i by an edge of color j, where i ≠ j.

Build a second tree with the same three central edges. For each unordered pair {i,j}, group `B[i,j]` and `B[j,i]` together at the arm whose name is the third color. Keep each branch's internal coloring and the color of its own attachment. For example, the new arm 0 carries `B[1,2]` and `B[2,1]`, while the old arm 0 carried `B[0,1]` and `B[0,2]`. The split separating the six taxa of the old arm 0 from the other twelve is absent in the new tree. Thus the labelled trees differ.

Fix any one color c and let i,j be the other colors. Delete every edge of color c. The cuts inside the six branches are unchanged. For each branch, consider the piece containing its root. The only question is which of these six pieces are connected through the arms or center.

| Root pieces | Original tree | Rearranged tree |
|---|---|---|
| `B[i,c]` and `B[j,c]` | Each isolated by its attachment cut | Each isolated by its attachment cut |
| `B[c,i]` and `B[c,j]` | Together on arm c | Together through the center |
| `B[i,j]` and `B[j,i]` | Together through the center | Together on arm c |

In both trees, the cut central edge of arm c separates the two paired groups. Thus each of the three leaf partitions is identical in the two trees. All three characters are convex on both. This contradicts uniqueness for every possible coloring.

Consequently n₆ ≥ 19. The proof uses no enumeration. The same argument works with any six rooted binary branches having at least two leaves each and 3r leaves altogether for r ≥ 4, since then 3(r−1) internal edges must be distinguished by three characters. The n = 18 example suffices here.

## Independent finite check

Run `python3 scripts/snowflake.py` from this folder. The script enumerates all 3! choices at the center, 2³ orders at the arms and 2⁶ remaining twig choices. Of the 3,072 proper colorings, 480 have five edges of each color. **All 480** admit the rearrangement. For every such coloring it checks the tree degrees and labelled splits, recomputes the three partitions on both trees and prunes leaves outside each state to verify vertex-disjoint spans directly. This test uses neither the upper bound's insertion method nor its split-based convexity test. The count of 480 concerns colorings, and different colorings may yield the same rearranged tree.
