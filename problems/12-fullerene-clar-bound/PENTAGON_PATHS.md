# An exact cost for making the alternating hexagons bipartite

[Problem](README.md) · [Earlier sufficient test](FLIPS.md) · [Family application](ALL_FLIPS.md) · [Checker](scripts/pentagon_paths.cjs) · [Results](results/pentagon_paths.csv)

**Proof draft · 27 December 2026.** Fix a perfect matching M in a fullerene on v vertices. In its plane dual T, mark the edges crossing M. Every triangular face has exactly one marked side. Let A be the set of dual vertices corresponding to alternating hexagons. At each vertex in A the six incident edges are alternately marked and unmarked. Write a = |A|. Their conflict graph is exactly J = T[A]. Indeed faces sharing a vertex in a cubic plane graph share an edge. An edge between two members of A is marked, since both faces must contain the matching edge at a shared vertex. In particular each triangle has at least one vertex outside A, the one opposite its marked side.

## The equality

Give a vertex of T cost one if it lies in A and zero otherwise. Pair the twelve degree-five vertices of T by six paths. Minimize the **sum** of the costs of the six paths, counting a shared vertex separately on every path that uses it. Paths may intersect and may pass through pentagons other than their endpoints. Write p for this minimum. Then

    p = min { |X| : X ⊆ A and J − X is bipartite }.
    C ≥ ⌈(a − p)/2⌉.

The right-hand minimum in the equality is the odd cycle transversal number. For the bound on the Clar number C, take a larger color class after deletion. Its hexagons are disjoint and removing them deletes whole matched pairs.

This calculates the loss in the [two-color test](FLIPS.md) exactly for a **fixed** matching. It does not optimize the matching or compute a maximum independent set. The underlying principle of pairing odd faces to obtain a planar maximum cut is classical. Compare Hadlock, *Finding a maximum cut of a planar graph in polynomial time*, SIAM Journal on Computing 4 (1975), 221–225. [Baïou and Barahona](https://scispace.com/papers/maximum-weighted-induced-bipartite-subgraphs-and-acyclic-299brgx5ot?utm_source=chatgpt&utm_medium=tool) establish polynomial solvability even for weighted induced bipartite subgraphs of planar graphs of maximum degree three. The point here is a direct formulation in the full triangulation with just the twelve pentagons as terminals. Priority of this formulation is unverified.

## The parity criterion

For any B ⊆ A, the graph T[B] is bipartite if and only if each component of T − B contains an even number of degree-five vertices.

First suppose the components all have even counts. A simple cycle in T[B] separates the sphere into two disks. Take the triangular faces in one disk. Their number modulo two equals the length of the cycle, by counting sides. Each cycle vertex contributes an even number of corners in the disk, since its two cycle edges are marked and there are two or four triangles between them on either side. Counting corners therefore gives the same parity as the number of degree-five vertices strictly inside. Those vertices belong to whole components of T − B inside the disk. Thus the cycle is even.

Conversely suppose T[B] is bipartite and take a component K of T − B. Collect all triangles incident to K. Edges incident to exactly one collected triangle have both endpoints in B. Indeed a vertex outside B in any collected triangle belongs to K. These boundary edges have even degree at every vertex, by adding triangle boundaries modulo two. They have even cardinality, by summing those degrees on one side of the bipartition. Hence the number of collected triangles is even. At each vertex of B the incident triangles pair across its three unmarked edges. Each pair is collected together or omitted together, because the other endpoint of that unmarked edge is outside B. Thus the total number of corners contributed by B is even. The remaining corners sum to the degree sum in T of vertices of K. It is even, proving the criterion. This argument allows disconnected conflict graphs and regions with several boundary walks.

## From paths to deletions and back

Given six paths, delete from A all vertices they use, leaving B. Every pair lies in a single component of T − B, so the criterion applies. The number of deletions is at most the cost, proving one inequality.

For the reverse inequality take a deletion set X with B = A ∖ X and T[B] bipartite. Make a simple bipartite graph H with one part X and the other part the components of T − A. Join x to each component it touches. The components of H represent precisely the components of T − B. In fact any edge between two vertices of X can be replaced by a two-edge walk through the opposite vertex of an incident triangle, which lies outside A because the edge is marked. Contracting the connected pieces of T − A now gives the assertion.

Every x in X has degree at most three in H. Its three unmarked edges go outside A. Any additional neighbor outside A across a marked edge is adjacent around x to a neighbor across an unmarked edge and therefore belongs to a component already counted.

Label each component vertex in H by the parity of its pentagon count, and each x in X by zero. By the criterion each connected part has even label sum. In a spanning tree of each part, keep exactly the edges whose removal from the tree leaves odd label sum on both sides. The kept degree of a vertex has the parity of its label, as seen by summing over the branches at that vertex. At x in X this degree is zero or two.

Pair incident kept edges at each vertex, leaving one unpaired end at each odd vertex. This gives paths pairing the odd component vertices. No x is used twice. Lift each path to T, connecting its entries and exits within each component of T − A at zero cost. At each odd component use one pentagon as the endpoint, and pair all remaining pentagons internally at zero cost. This realizes six paths of total cost at most |X| and proves equality.

## Computation and checks

A shortest path computation from each pentagon, charging the cost of the vertex entered, gives the 66 terminal distances. For an even subset of terminals, pair its first element with each other element and minimize the distance plus the optimum on the remaining subset. The empty subset costs zero. There are at most 4096 subsets. With a deque for zero and unit costs, the distance computations take linear time in v. Retaining the optimizing paths and two-coloring the remainder produces an explicit Clar cover.

As a coarser corollary let τ be the minimum total number of **edges** in an unweighted pairing in T. The path endpoints cost zero, so p ≤ τ − 6. Taking a matching attaining the Fries number F gives C ≥ ⌈(F − τ + 6)/2⌉. The [earlier bound](FRIES.md) can be used independently.

In particular [Faria, Klein and Stehlík](https://scispace.com/papers/odd-cycle-transversals-and-independent-sets-in-fullerene-6qxe7o5jxb68?utm_source=chatgpt&utm_medium=tool) give a bipartizing edge set in a fullerene of size at most √(12v/5). To see why this bounds τ, take the dual edges of any such set and include isolated vertices. In each component collect its primal faces. Their mod-two boundary is an even-degree subgraph of the remaining bipartite graph, since no deleted edge can leave the component in the dual. The boundary therefore has even size. Its parity is also that of the total face lengths in the component, so the component contains an even number of pentagons. The same spanning-tree parity argument pairs them without reusing an edge. Thus τ ≤ √(12v/5) and

    C ≥ ⌈(F − √(12v/5) + 6)/2⌉.

This last consequence uses the cited theorem. Neither numerical criterion alone proves that a matching of sufficient quality always exists.

The checker builds the marked triangulations directly, compares p with an independent search branching on odd cycles, reconstructs the paths and verifies a disjoint cover with a residual matching. It takes all 64 subsets, including the empty one, on each of the three [stored parents](results/flip_inputs.json). For each subset it checks the prescribed matching and then the matchings after one and two successive alternating-face exchanges. All 576 cases passed, with costs from zero to six. The search verifies minimality by ruling out every transversal of size at most p − 1 when p is positive. The cases need not be distinct. The calculations ran in V8 using the checker function and parsed JSON. The Node entry point below is provided for replay. The checker uses simple quadratic Dijkstra scans for clarity.

```bash
set -eo pipefail
node scripts/pentagon_paths.cjs | diff -u results/pentagon_paths.csv -
```
