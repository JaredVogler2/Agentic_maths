# Six-state characters when branching vertices are separated

[Progress log](README.md#progress-log) · [Deterministic construction](scripts/separated.py) · [Finite checks](results/separated.txt)

**Intermediate proof draft, 27 December 2026.** See the [current argument](ARGUMENT.md) for the later construction and finite checks. This is a sufficient condition for a subclass. Priority has not been established. The argument uses the usual definition of a convex character by vertex-disjoint spans, with unrooted leaf-labelled trees and degree-two vertices suppressed.

Call an internal vertex **bare** if none of its three neighbors is a leaf. Suppose no edge joins two bare vertices. For a binary tree with n ≥ 19 leaves, put m = ⌈(n−3)/5⌉. Then m characters, each with at most six states, suffice to define the tree. In the [reduced skeleton description](../../publication_scout/opportunities/PS-L065_phylo-critical-leaf-number/findings/F07_bounded-cherry-skeleton-compression/FINDING.md), it suffices that every path between neighboring branch points has length at least two. Pendant paths have no further restriction.

## 1. Balance a proper coloring

The n−3 internal edges form a tree of maximum degree at most three. Color its edges properly with m colors by rooting it and assigning distinct child colors other than the parent color. This works because m ≥ 3.

If two classes differ in size by at least two, their union is a disjoint collection of alternating paths and isolated vertices. Some path has one more edge of the larger color. Swap the colors along that whole path. This preserves properness and strictly decreases the sum of squared class sizes. Repeat to obtain sizes differing by at most one, each at most five.

For each color delete its edges. The sets of taxon leaves in the resulting components form one character. Each internal vertex retains degree at least two because the removed edges are a matching. Thus every component contains leaves, the spans are disjoint, and there are at most six states.

## 2. Choose consistent representatives

For each direction x → y from an internal vertex x, choose a taxon R(x,y).

1. If y is a leaf, take y.
2. If y is internal with at least one leaf neighbor, take a fixed such leaf, chosen once for y.
3. If y is bare, x has a leaf neighbor by hypothesis. Besides xy, x has at most one internal edge e. Choose one of the other neighbors z of y so that yz avoids the color of e, if e exists. This is possible because those two colors are distinct. Take the fixed leaf at z, which exists because y and z cannot both be bare.

In each internal direction the representative agrees with one of the next two forward representatives. For an internal edge ux of color c, both paths from x in the two other directions to their representatives avoid color c. The first step avoids c by properness if internal. A second internal step occurs only in case 3, where e is precisely ux. The same holds at u.

Consequently the character for c puts the two representatives at x in one state and the two at u in another. Any tree compatible with that character must display the quartet separating these pairs, since the two paths joining the respective pairs must be vertex-disjoint.

## 3. Reconstruct by adjoining one vertex at a time

Take any nonempty connected set S of internal vertices and mark the representative of each edge pointing out of S. These taxa are distinct because the outside components are disjoint. Their restriction in the original tree is S with one pendant leaf for each outgoing edge. A representative pointing through S also reaches a marked taxon, by following its consistent forward choices until exiting S.

Begin with a single vertex and its unique three-leaf tree. Add a neighboring internal vertex y across an outgoing edge xy. The old representative R(x,y) is one of the two new outward representatives at y, so exactly one taxon is added. The two representatives in the other directions at x are already marked, and their joining path passes through x. The forced quartet for xy puts the new taxon together with R(x,y), away from that path. In the old restriction R(x,y) is pendant at x. The only compatible insertion subdivides its pendant edge. This uniquely determines each enlarged binary restriction. At the end all leaves are present.

A compatible nonbinary tree could be refined to a compatible binary tree, since resolving vertices cannot create an intersection between previously disjoint spans. This refinement would be the unique binary tree just reconstructed. But contracting any internal edge destroys its forced quartet. Hence no distinct unresolved tree is compatible either.

## Check and limitation

The [test](scripts/separated.py) implements deterministic proper coloring and alternating-path balancing. It passes the induced leaf characters to the full binary insertion checker, independently of the quartet argument. All 16,744 eligible shapes at 19 through 23 leaves passed. The proof concerns every size in the stated class. Finite tests are a regression check. When two bare vertices meet, the choice in step 2 may fail, so this argument cannot close the entire conjecture.

## Extension to trees with at most eight cherries and at least 64 leaves

Here is a further proof draft that allows adjacent bare vertices. Put c equal to the number of cherries. Removing the taxon leaves leaves a tree whose c degree-one vertices are the cherry parents, and whose degree-three vertices are precisely the bare vertices. The degree sum gives c−2 bare vertices, hence at most six. For n ≥ 64, m ≥ 13.

**Mark the edges incident to a bare vertex.** There are at most 18. A connected component of h bare vertices has h−1 internal and h+2 outward edges, hence 2h+1 ≤ 13 marked edges in all. Give each component's marked edges distinct colors within that component. This can be done properly with at most two marked edges per color globally, as follows.

- Two components have a coloring constraint between them only if they meet the same nonbare vertex, which has internal degree at most two. The graph of these constraints is a forest, since contracting the bare components and suppressing the intervening degree-two vertices in a tree creates no cycle.
- Process that forest in parent-before-child order. Assign successive blocks of 2h+1 colors from one cyclic list of the m colors, continuing the cursor between blocks. No color repeats within a block and the 18-edge limit permits at most two occurrences per color. Permute each block to avoid a color clash at the single possible previously colored boundary. There are at least three colors in every nonempty block.

**Complete the coloring.** Assign unmarked edges one at a time with class capacity five. Both endpoints of an unmarked edge have internal degree at most two, so at least m−2 colors are allowed by adjacency. If all those classes are full, they contain at least 5(m−2)−18 ≥ 37 unmarked edges. Some color a is below capacity because fewer than n−3 ≤ 5m edges have been assigned. At most eight unmarked edges touch any of its at most four edges, since each nonbare endpoint has at most one other internal edge. Recolor one of the 37 or more candidates not touching color a to a, freeing its old allowed color for the new edge. No marked color changes. Every class now has at most five edges.

**Extend the representatives.** When x and y are bare, choose a fixed onward direction from y distinct from the incoming one and follow it recursively until a vertex with a pendant leaf is reached. These choices terminate because the tree has no cycles. The entire internal path is marked in one component. If x is bare, every path leaving it in another direction avoids the center edge's color by distinctness within that component. If x is nonbare and y bare, the two possible onward paths from y are disjoint after y, and their internal edges are marked in that same component. At most one path can contain the color of x's other internal edge, so choose the other. Directions ending at nonbare vertices still use their fixed pendant leaf. This preserves consistency and the forced quartet property. The reconstruction in section 3 applies unchanged.

**Conditional reduction.** Assuming the [earlier five-cherry lifting argument](../../publication_scout/opportunities/PS-L065_phylo-critical-leaf-number/findings/F06_general-cherry-induction-reduction/FINDING.md) is sound, a smallest counterexample with n ≥ 64 cannot have nine or more cherries because it would reduce to n−5. The extension excludes eight or fewer. Together with the base cases, this would confine a smallest counterexample to 24–63 leaves. This implication depends on review of the lifting hypotheses and the new construction. It is not a completed proof of the general threshold. The computed checks above apply to the separated subclass only.
