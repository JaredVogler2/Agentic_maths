# A six-color construction for at most eight cherries

[Progress log](README.md#progress-log) · [Local certificates and verifier](scripts/six.py) · [Verifier output](results/six.txt) · [Quartet reconstruction](SEPARATED.md#3-reconstruct-by-adjoining-one-vertex-at-a-time)

**Proof draft, 2026-12-27.** Let T be an unrooted binary phylogenetic tree with n ≥ 29 labelled leaves and at most eight cherries. Put m = ⌈(n−3)/5⌉, so m ≥ 6. Then T can be defined by m convex characters each having at most six states. The local certificates use six colors. The completed coloring uses m. No priority claim is made.

## 1. The local condition

Delete the taxon leaves temporarily. In this internal tree the c cherry parents have degree one. An internal vertex with no leaf neighbor is **bare**, of degree three. All remaining vertices have degree two. The degree sum gives c−2 ≤ 6 bare vertices. Mark every internal edge incident to a bare vertex. A connected component of the bare vertices, called a cluster here, has h vertices, h−1 edges within it and h+2 edges leading to nonbare neighbors. Its 2h+1 marked edges have distinct outer endpoints on the h+2 outgoing edges, since two edges to one outside vertex would create a cycle.

At each bare vertex v consider its three directed paths, one per neighbor, terminating at the first nonbare vertex. Whenever a path enters a bare neighbor, a table specifies which of the two forward edges to take next. The choice depends only on the directed edge just traversed. Hence a path after its first step always agrees with one of the next two paths. Require the following.

1. The three incident colors at v are different. Each of its three paths avoids the colors of the other two incident edges.
2. For **each nonbare neighbor** x of v, the paths in the two directions other than x have disjoint color sets.

The second requirement applies only to entry from a nonbare vertex. Asking for all three color sets to be pairwise disjoint at every bare vertex would be stronger than needed.

## 2. Local certificates

For h = 1 or 2 assign all 2h+1 edges distinct colors and choose either forward direction at each directed bare edge. The paths starting in different directions meet only at their origin, so both conditions hold. The remaining nine shapes have these certificates.

| h | Bare edges | Colors | Forward vertices |
|---|---|---|---|
| 3 | 01 12 | 0124435 | 2 3 6 0 |
| 4 | 01 12 23 | 401533425 | 2 4 3 6 8 1 |
| 4 | 01 02 03 | 023134542 | 4 2 6 1 8 1 |
| 5 | 01 12 23 34 | 32024553141 | 2 5 3 7 9 8 10 2 |
| 5 | 01 02 03 34 | 02341345250 | 5 2 7 1 4 1 10 9 |
| 6 | 01 12 23 34 45 | 3405352221140 | 2 6 3 0 10 9 5 2 12 11 |
| 6 | 01 02 03 34 45 | 0351024143425 | 6 2 8 1 4 1 11 10 12 3 |
| 6 | 01 02 03 34 25 | 0234413325051 | 6 2 5 1 4 1 10 9 12 8 |
| 6 | 01 02 03 34 35 | 0523512344501 | 6 2 8 1 4 1 10 0 12 4 |

Number the bare vertices 0 through h−1. Start the edge list with the indicated bare edges. Then, in increasing bare vertex order, append edges to fresh nonbare vertices numbered from h upward until each bare vertex has degree three. The color digits follow this full edge order. The forward list gives, for each bare edge ab in the original order, the vertex after a → b and then the vertex after b → a.

Run `python3 scripts/six.py` from this directory with assertions enabled. The checker exhausts labelled edge sets of size h−1, retaining connected graphs with maximum degree at most three. The nine templates under all relabellings cover exactly 3, 16, 120 and 1,170 labelled trees for h = 3, 4, 5 and 6 respectively. It follows every path, checks both conditions, and counts edge colors. These are tests on the small clusters, independent of lengths of paths outside them.

## 3. Global color loads

Two clusters can have conflicting edge colors only where their marked edges meet at the same nonbare vertex. Such a vertex has internal degree two. The graph of those conflicts is a forest since contracting each cluster and suppressing the intervening vertices in a tree cannot create a cycle or a parallel pair. Process each connected part from a root outward, so each cluster has at most one already colored neighboring cluster. Begin with a largest cluster as the first root.

- If the largest h ≥ 3, use its template first. All six colors occur at most three times. Any other cluster has h ≤ 2, except when there are precisely two clusters of order three. In that exceptional case each template uses one color twice and the other five once. Permute the second palette so the repeated colors differ, and so the single possible adjacency does not clash. There are at least four choices for the second repeated color even if it occurs on the conflicting edge. If that edge is singly colored, its image can instead be chosen from at least four of the remaining five. The loads then have maximum three.
- Use only the **same six colors** for all marked edges, even when m exceeds six. For each order-one or order-two cluster take the 3 or 5 distinct least-loaded colors among those six. A permutation avoids the one possible parent conflict. The six loads initially differ by at most one, whether we start with no edges or one template. Adding one to each of the k smallest entries preserves this property. If the smaller entries suffice, only some or all of those rise. Otherwise all the smaller entries rise to the larger value before some larger ones rise too. The exceptional two-template case ends with loads 2, 2, 2, 2, 3, 3 and no remaining cluster.

Every marked edge touches a bare vertex, so their total number is at most 3(c−2) ≤ 18. Hence each of the six balanced loads is at most three. The other m−6 colors start at zero. The verifier also checks all admissible orders of the small clusters and initial template load patterns.

## 4. Completing the edge coloring

Each remaining edge E has two nonbare endpoints and thus at most two neighboring internal edges. Color it properly from any class of size below five. If all allowed classes are full, the m−2 or more allowed classes each have at least two unmarked edges, since marked loads never exceed three. There are at least eight candidate unmarked edges in these classes. Some color a has fewer than five edges, since the number already colored is less than n−3 ≤ 5m. It must be forbidden at E. Each a-edge can touch at most two unmarked edges, one at each nonbare endpoint. At least one of these incidences is with E itself. Thus at most 2·4−1 = 7 candidates touch an a-edge. Recolor an untouched candidate to a and give E its freed color. This preserves every marked edge and the capacity of five. Repeat until complete.

## 5. Representatives and uniqueness

Use a fixed pendant taxon at every nonbare internal vertex. In a direction ending at a taxon take that taxon. In a direction ending at a nonbare internal vertex take its fixed taxon. For a bare-to-bare direction follow the encoded path to the first nonbare vertex and take its fixed taxon. Finally, if x is nonbare and v is bare, for x → v there is at most one other internal edge e at x. Choose the onward path at v that avoids the color of e, possible by condition 2. If e is absent choose either onward path.

These choices agree with a forward representative in every internal direction. For an internal edge ux, the two other representatives at x are reached without using the color of ux. For bare x this is condition 1. For nonbare x the only longer path uses condition 2 with e = ux, and its first edge avoids the color by properness. The same reasoning holds at u. Recoloring unmarked edges happened **before** making the choices from nonbare vertices.

Cutting a color gives at most six components. Each internal vertex retains degree at least two, so all components contain taxa and define a convex character. The two representatives on each side of ux now lie in one state and the two sides in distinct states, forcing the separating quartet. [The reconstruction argument](SEPARATED.md#3-reconstruct-by-adjoining-one-vertex-at-a-time) then proves uniqueness among leaf-labelled phylogenetic trees, suppressing degree-two vertices.

## Scope and remaining checks

This construction handles trees with at most eight cherries and at least 29 leaves. See the [combined proof draft](ARGUMENT.md) for the complementary lifting step and the finite check at 19–28 leaves. The local verifier tests the templates and load profiles. The lifting, the global coloring argument and the quartet reconstruction require separate review.
