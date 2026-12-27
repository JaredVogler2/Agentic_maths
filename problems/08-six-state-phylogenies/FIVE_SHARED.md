# Five colors using one shared color

[Manuscript](LINEAR_BOUND.md) · [Research log](README.md) · Proof draft, 27 December 2026

**Claim.** Let k ≥ 3 and 4k < n−3 ≤ 5k. Every binary phylogenetic tree on n leaves admits five defining characters with at most k+1 states each. This is a construction for the five-character range. The general four-character range remains open.

## 1. Tree and colors

Use the internal tree rooted at a cherry parent as in Section 2 of the [manuscript](LINEAR_BOUND.md). Each internal vertex has weight equal to its number of internal children. The positive-weight vertices form a tree. A heavy vertex has weight 2 and degree at most 3, and a light vertex has weight 1 and degree at most 2. The root is light and has degree one. We may assume that the total weight is 5k. If short by j, extend any nonroot cherry by j steps, each time replacing a leaf of the current cherry by a new cherry. Each step adds a positive light vertex to the end of a path. At the end we retain only the colors on the original internal edges. The recovery argument below uses the conditions on the retained coloring itself.

Assign each positive vertex a side A or B. Each side has its own ordinary colors, 1 and 2 for A, 3 and 4 for B. A set S of positive vertices, called the support, must be independent. Give one outgoing internal edge at each support vertex color 5. All other outgoing internal edges receive ordinary colors of their source side. We require the following.

- Every ordinary edge between positive vertices goes to the opposite side. An edge colored 5 may go to either side.
- The outgoing colors at a vertex are distinct. When two heavy siblings both lie in S, their ordinary colors are different.
- In the padded tree the sizes of the support on the two sides satisfy

      |S ∩ A| = w(A)−2k,       |S ∩ B| = w(B)−2k.

Here w is total weight. We will have at most one edge between positive vertices on the same side. Its source must belong to S, and that edge is prescribed color 5.

Given sides and support, assign the prescribed edge and choose any one outgoing edge at each other support vertex for 5. There are k edges of color 5 and 2k ordinary edges per side. On each side assign the two ordinary colors once each at every unsupported heavy vertex. For each pair of supported heavy siblings assign their ordinary edges different colors. These siblings have the same side since their parent is unsupported. Sibling pairs are disjoint, so every allocation just made has removed equal numbers of the two ordinary colors from that side. Split the remaining even number of single ordinary edges equally. Thus each color is used k times.

Removing the padding retains independence, the side rule and the sibling rule. In fact every original positive vertex retains all its outgoing internal edges. Edges whose child ceases to be positive no longer require a side at that child. Each retained color count is at most k.

## 2. Recovery despite the shared color

The coloring is proper on the internal edges. For an ordinary incoming edge, the child has the opposite ordinary colors, and for an incoming 5 the child cannot be in S. As in Lemma 2 of the manuscript, cutting each color gives a convex character with at most k+1 states.

We check the three intersections used in that lemma. Consider consecutive internal edges e = g→v and f = v→w and forbid their two colors during a search for a taxon. If the colors are ordinary, they come from opposite sides. No outgoing pair can contain both. Starting at any vertex we can reach a taxon going down without using either color, taking a pendant taxon whenever possible.

For the other case let the forbidden colors be 5 and x, with x ordinary on side X and Y the opposite side. A *blocked* vertex is a supported heavy vertex on X whose ordinary color is x. These are precisely the vertices whose two outgoing edges are forbidden. From any other vertex a downward search can reach a taxon as follows.

- At a vertex with a pendant taxon take it.
- At an unblocked heavy vertex of X take an allowed ordinary color. Its child, if positive, is on Y.
- At a supported heavy vertex of Y take its ordinary edge. Its child cannot be supported.
- At an unsupported heavy vertex of Y both ordinary edges are available. At most one child can be blocked, by the different ordinary colors of supported heavy siblings.

This gives a choice at each step that avoids blocked vertices. A vertex of weight zero can always supply a taxon.

It remains to verify the starts of the three searches. They must reach a taxon on the upper side of e, one below e outside f, and one below f, with paths to the indicated endpoints avoiding both cuts. We write these three intersections as in the manuscript. The state names Aₑ, Bₑ here denote the upper and lower states at a cut, independently of the side labels A and B.

**Both colors ordinary.** Take the other child direction at g and at v, or a pendant taxon there, and start below f at w. The two sibling edges, when internal, avoid both forbidden colors by distinctness and the opposite sides of g and v. Use the unrestricted downward search.

**Color of e is x and color of f is 5.** Vertex g is on X and unsupported because v is supported. At g the other child edge, if needed, is ordinary and reaches Y or a vertex of weight zero. In particular this child cannot be an X blocker, even though g is unsupported. At v the other child edge, if needed, is ordinary on Y. Both children of v are unsupported if positive, including w. All three starts work.

**Color of e is 5 and color of f is x.** Vertex g is supported and v is unsupported on X. At v the other child edge, if needed, uses the other ordinary color of X. Both this edge and f reach Y or a zero-weight vertex. At g take a pendant taxon if present. Otherwise the other edge is ordinary. If its color differs from x, take it. Its child cannot be supported.

There is one extra possibility. If the other edge at g has color x, then g itself is blocked. For the upper intersection go up to its parent p instead. This parent exists since g is heavy. It is unsupported on Y, so p→g is allowed. At p take a pendant taxon if present. Otherwise take the other child edge of p, also ordinary on Y. Its child cannot be blocked since g is a blocked sibling. Continue downward as above. The entire path from g is on the upper side of e and avoids both colors.

The three taxa thus lie in Aₑ ∩ A_f, Bₑ ∩ A_f and Bₑ ∩ B_f, respectively. The rest of the nesting proof of Lemma 2 applies unchanged. In particular every single-color search at a sibling edge works by properness. The chosen splits therefore force the original tree.

## 3. Choose sides with at most one change

Start with the bipartition A, B of the positive tree of weight 5k, heavier side first. We aim for final weights

    w(A) = 3k−b,      w(B) = 2k+b,

so the support needs k−b vertices on A and b on B.

**No change.** If w(B) ≥ 2k initially, keep the bipartition. Then 0 ≤ b ≤ k/2.

**One change.** Otherwise the initial weights are 3k+Δ and 2k−Δ with integer Δ ≥ 1. Counting edges by degrees on B gives |A| ≤ w(B)+1, improved to |A| ≤ w(B) if the root is in B, since the root has degree one and weight one. If the root is in A then 2|A| ≥ w(A)+1. Either way

    3Δ ≤ k+1.                                                   (1)

Give each descendant subtree the signed weight equal to its A weight minus its B weight. A subtree here includes its top vertex. The whole tree has signed weight k+2Δ. Take a subtree minimal by inclusion among those with signed weight at least Δ+1. Every child subtree of its top has signed weight at most Δ. Its top u is not the root. Otherwise the signed weight of the whole tree would be at most Δ+1 since the root is light with one child. Write p for the parent of u. If the selected signed weight is d, then

    Δ+1 ≤ d ≤ 2Δ+2,       b = d−Δ ∈ [1, Δ+2].

Exchange the sides of every vertex in the selected subtree. The new weights have the required form. Exactly one link, p→u, now joins equal sides. Prescribe color 5 there. Thus p must be supported and u excluded. All further side references use the new sides. Write

    P = |A| = k+s,    Q = |B|,     s ≥ ⌈(k−b)/2⌉,    Q ≥ k+⌈b/2⌉.    (2)

**When p and u are now both on A.** In the original tree u was on B, and cannot be light, since then it would have at most one positive child and d ≤ Δ−1. Thus d ≤ 2Δ−2 by adding at most Δ per positive child and subtracting u's weight. Hence b ≤ Δ−2 and (1) gives k ≥ 3b+5. Inside the changed subtree there are at least d/2 ≥ b vertices now in B, since their old weight was at least d. Choose b such vertices in connected order, regarding two B vertices as linked when they share an A neighbor in that subtree. This auxiliary graph is connected by the tree property. The first selected vertex has at most three neighbors and each further one adds at most two. Thus at most 2b+1 vertices of A are forbidden. None of them is p since only u meets p across the subtree boundary. By (2), s ≥ b+3. Even after also excluding u at least k−b vertices of A remain, including p. Take k−b of them including p. This gives the support.

**When p and u are now both on B.** Put i = deg(p)−1 and j = deg(u)−1, each from 0 through 2. Here j is the number of positive children of u. Since d ≤ 2+jΔ, if b ≥ 3 we have j = 2. If Δ = 1 then b = 1. Indeed, every B child of the original A vertex u had signed weight at most zero, since its own positive child subtrees each had weight at most one by minimality. Thus d ≤ 2. If Δ ≥ 2, then k ≥ 3Δ−1 ≥ 5 and b ≤ Δ+2 ≤ k−1. In particular b ≤ k−1 in either case.

## 4. Find the support in the remaining cases

We handle both the unchanged bipartition and the case where p and u are both on B after the exchange. In the latter case start by putting p in the support and excluding u. Remove both from the tree for the selection of further B vertices. In the unchanged case remove nothing. This leaves a bipartite forest with all P vertices of A and R eligible vertices of B. Write C for the number of components, including isolated A vertices, β for the number of B vertices still needed and t for the allowed excess of their neighbor count over β.

| Case | R | C | β | t |
|---|---:|---:|---:|---:|
| Unchanged | Q | 1 | b | s |
| Changed, p and u in B | Q−2 | i+j | b−1 | s+1−i |

In the second row each edge from the deleted pair to the rest gives a distinct component because the original graph was a tree. The two deleted B vertices had no B neighbors apart from one another. Hence degrees of eligible B vertices are unchanged. Also t ≥ 0, since s ≥ 1 in the second row.

It suffices to pick β eligible vertices with at most β+t neighbors. In the unchanged case this forbids at most b+s vertices of A. In the changed case include also the at most i neighbors of p on A, again giving at most b+s. From the remaining A vertices take any k−b. These are independent since no A vertices are adjacent in these two cases. The only possible B–B edge has u excluded.

Let F, D, T count eligible B vertices of degrees one, two and three respectively. There are no isolated eligible vertices. Counting edges and vertices gives

    T = F+P−R−C,       D = 2R−P−2F+C.

If F ≥ β take β leaves. Otherwise take all F leaves and put r = β−F. There are enough other vertices since R ≥ β by (2). We have

    D−2r+t ≥ 0.                                                  (3)

Indeed 2Q ≥ 2k+b, so the left side is at least k−b+1 in the unchanged case and k−b−1+j in the changed case.

If r ≤ t choose r further vertices of degree two where possible, then degree three as needed. They have at most 2r+max(0,r−D) neighbors, at most r+t by (3). Together with the leaves this meets the target.

Now let r > t, so (3) ensures D ≥ r. Delete the T degree-three vertices of B. They are pairwise nonadjacent, so the resulting forest has M = 2T+C components. Each degree-two B vertex can be suppressed to an edge between its A neighbors. Removing B leaves does not disconnect A vertices. This gives a forest on A with D edges in M components. We claim

    tD ≥ rM.                                                     (4)

If so, at most t components suffice to supply r edges. Take the components with the most edges first, using the fact that the mean in the largest t is at least the overall mean when t ≤ M. In each used component take edges in connected order until r edges in all have been selected. They touch at most r+t vertices of A. The corresponding degree-two vertices together with the F leaves complete the selection.

### Verification of (4)

In the changed case r > t is impossible when b ≤ 2. For b = 1 we have β = 0. For b = 2 we have Δ ≥ 2, hence k ≥ 5 and s ≥ 2, giving t ≥ 1 ≥ β. Thus in the changed case now under consideration j = 2.

Substituting the table and (2) into the formulas for D and M gives

    D ≥ k+β−t−2F,       M ≤ 2F+2t−β+z,

where z = −1 in the unchanged case and z = i−1 in the changed case. Since r = β−F,

    tD−rM ≥ t(k−β−t) + (β−F)(β−2F−z).                           (5)

We show both summands are nonnegative. We have F ≤ β−t−1. In the unchanged case k ≥ 2β and 2t ≥ β by (2), so this follows immediately since t < r ≤ β.

In the changed case M ≥ C = i+2. The upper bound on M and F ≤ β−t−1 yield

    i+2 ≤ M ≤ β+i−3.

Thus β ≥ 5 and b ≥ 6. Since Δ ≥ b−2, (1) gives k ≥ 3b−7. This implies k ≥ 2β and also 2⌈(k−b)/2⌉ ≥ b. For the latter inequality, when b = 6 use k ≥ 11, and when b ≥ 7 use k ≥ 2b. It follows that

    β−2F−z ≥ 2t−β+2−z ≥ 2⌈(k−b)/2⌉−b ≥ 0,

using i ≤ 2 in the middle step. The first summand in (5) is again nonnegative because t < r ≤ β. This proves (4), completing the support choice and the proof.

**Scope.** This is a mathematical proof draft for internal review. In particular the shared-color navigation, side exchange and selection inequalities require independent scrutiny. No independent external review or claim of priority is implied.

## Reproduction check

The [deterministic test](scripts/five_shared.cjs) constructs the support, assigns colors, removes padding, and checks properness, loads and all three required intersections directly in the cut characters. A bit represents a vertex incident to one or more taxa since all taxa there are always in the same component. The examples use chains, breadth-first trees, seeded branching and skewed trees with two new A vertices for every new B vertex. Different runs can revisit the same unlabelled shape. The output counts the cases using a same-side link on either side, the cases using the component selection, and the occurrences requiring the search above a blocked vertex. These tests do not enumerate competing trees.

From this problem directory, with Node.js 18 or newer, compare against the [recorded output](results/five_shared.json).

```bash
set -eo pipefail
node scripts/five_shared.cjs | diff -u results/five_shared.json -
```

An additional exhaustive test fixes the root cherry and enumerates unordered rooted binary shapes on the other taxa by splitting the internal-vertex count between the two descendants. Equal-size subtrees are taken in nondecreasing order. This tests all 10,905 rooted shapes at n = 18 (k = 3) and 676,157 at n = 23 (k = 4). Different choices of root can give the same unrooted shape. The seeded choices within the construction yield one coloring per rooted shape. This checks the three intersections for the generated coloring, without enumerating alternative colorings or competing phylogenetic trees.

```bash
set -eo pipefail
for k in 3 4
do
  node scripts/five_shared.cjs --rooted "$k" | diff -u "results/five_rooted_$k.json" -
done
```
