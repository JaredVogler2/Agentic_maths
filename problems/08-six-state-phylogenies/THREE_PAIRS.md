# Three equal loads in a weighted forest

[Problem](README.md) · [Manuscript](LINEAR_BOUND.md) · [Finite tests](PALETTE_TESTS.md) · Proof draft · 27 December 2026

**Lemma.** Let k ≥ 3 be an integer. In a finite forest let every heavy vertex have weight 2 and degree at most 3, and every light vertex have weight 1 and degree at most 2. Suppose the total weight is 6k. If there are exactly two light vertices, require that they be nonadjacent. Then there is a proper vertex coloring in three colors, each of total weight 2k.

The exception is necessary. With two light vertices, even class weights force both into the same class. The lemma allows isolated vertices, including the light vertices used for padding. Removing padding after coloring can only reduce loads. It concerns the allocation to three palettes of two colors each. The recovery of phylogenetic characters from a palette assignment is a separate step.

## 1. Reduce to one mixed class

Join the components in a chain if necessary. Each nonsingleton component offers two distinct leaves as attachment points. A singleton can accept both new edges. If the only two light vertices lie in different components, avoid joining them directly. A nonsingleton component containing just one of them can be put at an end of the chain and attached by a heavy leaf. Two singleton light components can be placed at opposite ends with at least one intervening component, since their weight alone is less than 6k. This gives a tree with the same degree bounds. A coloring of the tree suffices for the forest.

Write w for weight and use the bipartition A, B of the tree, with w(A) ≥ w(B). The tree has

    |A| + |B| − 1 = sum of degrees on B ≤ w(B) + |B|,

so |A| ≤ w(B)+1. This gives w(B) ≥ 2k, since otherwise w(A) ≤ 2|A| ≤ 4k. Put

    w(B) = 2k + b,      w(A) = 4k − b,      d = k − b,
    h = number of heavy vertices in A,       0 ≤ b ≤ k.

Then |A| = 3k+d−h and the number of light vertices in A is 3k+d−2h. Each side has a number of light vertices congruent to b modulo two. If b = 0 the weights are 4k and 2k and we simply split A. A set of weights 1 and 2 realizes every even target up to its total, and also every odd target if it contains a 1. Indeed, take as many twos as possible and fill any shortfall with ones.

For b > 0 it is enough to find a set S in B satisfying

1. w(S) = b,
2. w(N(S)) ≤ 2k, where N(S) consists of all its neighbors in A,
3. if b is odd, at least one light vertex of A is outside N(S).

Take B minus S as the first class. Take S together with weight 2k−b from A outside N(S) as the second. The weight available there is at least 2k−b and the parity condition makes this selection possible. The rest of A forms the third class.

## 2. A selection rule

Call a B vertex *low* if its degree is at most its weight. A heavy leaf has degree one less than its weight. Join two B vertices in an auxiliary graph when they share a neighbor in A. This graph is connected because the original tree is connected. Order the B vertices from any specified starting vertex so that every nonempty prefix is connected in this auxiliary graph.

For a nonempty prefix P, the induced graph on P and N(P) is a tree. Consequently

    |N(P)| − w(P) = 1 − ∑ over v in P of [w(v)+1−deg(v)].       (1)

The right side is at most 1, at most 0 starting at a low vertex, and at most −1 starting at a heavy leaf. For P = B its value is 2d−h. In particular a low vertex exists whenever 2d−h < 1.

Stop at the largest prefix of weight at most b. If its weight is b−1, add any remaining light vertex of B. One exists because the remaining weight is odd. This addition increases the neighborhood size by at most two, hence increases the difference in (1) by at most one. For b ≥ 2 the prefix is nonempty. We thus obtain

    |N(S)| ≤ b+2, or b+1 starting low, or b starting at a heavy leaf.   (2)

We also use a version that protects a specified light vertex a in A when b ≥ 3 is odd. Suppose at least one light vertex of B misses a. Exclude from selection all neighbors of a and, if their total weight is odd, one more light vertex of B. The excluded weight r is even and at most 4. At least b+2 weight remains available, with the right parity for the same prefix and possible last light vertex.

In the auxiliary graph on the remaining B vertices take first all components containing a low vertex, each ordered from a low vertex with connected prefixes. Then take the other components with connected prefixes. Degrees in (1) are unchanged, as only B vertices were excluded. Distinct components have disjoint neighborhoods. In each first component every nonempty prefix contributes at most zero to the difference in (1). In each later component every nonempty prefix contributes exactly one. The final difference is at most

    |A|−1 − (w(B)−r) = 2d−h+r−1

because a is missed. Thus every nonempty prefix has difference at most max(0, 2d−h+r−1). If a heavy leaf of B remains, we can start there to replace the 0 by −1. The possible last light vertex still costs at most one extra unit of difference.

For b = 1, choose one light B vertex missing a light A vertex. Such a pair exists whenever b is odd. Each side then has a positive odd number of light vertices. A side with at least three cannot be covered by the neighbors of a single light vertex, and the case of one on each side is the hypothesis. This settles b = 1 since the neighborhood has weight at most 4.

## 3. Unequal sides, d ≥ 1

Assume b ≥ 2. For d ≥ 2 the first bound in (2) gives |N(S)| ≤ k. When d = 1 start low if possible, again giving |N(S)| ≤ k. When d = 1 and there is no low vertex, (1) gives h = 1, and

    w(N(S)) ≤ |N(S)| + h ≤ k+2 ≤ 2k.

These choices suffice for even b. For odd b and h ≤ k+d−1, there are at least b+2 light vertices in A. If equality holds, h = k+d−1 and 2d−h = 1−b < 1, so start low and (2) gives at most b+1 neighbors. If the inequality is strict, even b+2 neighbors miss a light vertex.

In the remaining odd case h ≥ k+d, protect a light vertex a as in Section 2, choosing it to miss at least one light B vertex. Now b ≥ 3 and

    2d−h+r−1 ≤ d−k+3 = 3−b ≤ 0.

The protected selection gives |N(S)| ≤ b+1 ≤ k. This finishes the unequal case.

## 4. Equal sides, d = 0

Now w(A) = w(B) = 3k and b = k. Orient the sides so that A has at least as many heavy vertices as B. Write g for the heavy count in B. Since |B|−|A| = h−g, the degree sum on B gives

    number of leaves in B − number of degree-three vertices in B = h−g+1.  (3)

A low vertex always exists by (1). If h ≤ k−1, the low start gives |N(S)| ≤ k+1, so w(N(S)) ≤ k+1+h ≤ 2k. There are at least k+2 light vertices in A, ample for odd k. Henceforth h ≥ k.

### 4.1. If B has no heavy leaf

There is at least one leaf in B by (3), necessarily light. Every low B vertex has degree exactly its weight, and every other B vertex has degree one more than its weight. By (1) there are exactly h+1 low B vertices. Any selection of weight k among them has at most k neighbors, by adding their degrees. For even k this suffices.

For odd k choose a light vertex a in A so that the low B vertices missing a have total weight at least k and include a light vertex. This will give the required S. Notice that a cannot touch two leaves, since the tree has more than three vertices.

- If h ≥ k+1, excluding the neighbors of a leaves at least k low vertices. We can preserve a light leaf of B. With two or more leaves any a works. With just one, (3) forces g = h. If there is just one light vertex on each side they are nonadjacent by assumption. Otherwise choose a missing the leaf.
- If h = k, A has k light vertices. If B has no low heavy vertex, any a excludes at most one low vertex since all are leaves. Otherwise retain at least one low heavy vertex and one light leaf. With at least two light leaves choose a missing a fixed low heavy vertex, possible because its degree is two. With just one light leaf choose a missing it, and at least one of the k low heavy vertices survives. In either case at least k−1 low vertices remain, including a heavy one, so their weight is at least k.

### 4.2. If B has a heavy leaf

For even k the heavy-leaf start in (2) suffices. Suppose k is odd. If some heavy leaf x of B misses a light vertex a of A, we can preserve both. Indeed at least one light vertex of B misses a, since B has at least as many light vertices as A, and the case of one on each side is covered by hypothesis.

For k ≥ 5 use the protected selection starting with x. Now 2d−h+r−1 ≤ 3−h ≤ −1. Even with a final light vertex the neighborhood size is at most k. For k = 3 take x and any light B vertex missing a. Their degrees total at most three.

### 4.3. The remaining odd case

Every heavy leaf of B touches every light vertex in A. Thus there is just one light vertex a in A, and one heavy leaf x in B attached to a. There cannot be two leaves attached to a. We have h = (3k−1)/2.

**If g = h**, the sides are interchangeable. Apply Section 4.1 or 4.2 with the sides exchanged if possible. If neither applies, there is also just one light vertex c in B with a heavy leaf in A attached to it. Neither a nor c can itself be a leaf. These two attached heavy leaves are the only leaves, so the tree is a path with 3k+1 vertices. Its order from one end is x, a, ..., c, then the other heavy leaf. Choose c and (k−1)/2 heavy vertices of B missing a, including the vertex two steps from c toward a. That vertex misses a since the path has at least ten vertices. There are h−2 eligible heavy vertices, enough. One common neighbor reduces the sum of degrees to a neighborhood size at most

    2 + 2(k−1)/2 − 1 = k.

**If g < h**, B has at least one light leaf by (3). Every such leaf misses a since x is already attached to a. Formula (1) says the sum of w(v)+1−deg(v) over B is h+1. Vertex x contributes two and every other low vertex contributes one. Exclude the neighbors of a. At least h−2 low vertices remain and they include a light leaf. Each has degree equal to its weight. For k ≥ 5 we have h−2 ≥ k, so choose weight k from these vertices.

For k = 3 we have h = 4. The same argument works unless the surviving low vertices are just two light leaves. In that case a has a second neighbor y which is a low heavy vertex of degree two. Indeed, besides x there were three low vertices, and a cannot be adjacent to a light leaf. Delete x, a, y. This removes a pendant path and leaves a connected tree containing the two surviving light leaves. In the remaining B side, one of these leaves shares its A neighbor with some other B vertex z, by connectivity. The vertex z retains its original degree because the only lost edge to the surviving tree ends in A. If z is heavy, take the leaf and z. Their common neighbor leaves at most 1+deg(z)−1 ≤ 3 distinct neighbors. If z is light, take both light leaves and z, using a different third light vertex if z is itself the second leaf. There are at least three light vertices in B since g < 4. The degree sum is at most four and the shared neighbor again saves one. All selected vertices miss a.

This proves the three conditions of Section 1 in every case and establishes the lemma.
