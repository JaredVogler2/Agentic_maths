# From alternating faces to a lower bound on the Clar number

[Problem](README.md) · [Earlier construction](FLIPS.md) · [Example check](scripts/independent_sets.cjs) · [Counts](results/independent_sets.csv)

**Proof draft · 27 December 2026.** Let G be a simple cubic 3-connected plane fullerene. Write C for its Clar number and F for the largest number of alternating hexagonal faces over all perfect matchings, the Fries number. We obtain

    C ≥ ⌈3F/8⌉.

More generally, finding one perfect matching with a alternating hexagons certifies C ≥ ⌈3a/8⌉. This is a sufficient test. It does not say how large F must be. Priority of the implication is unverified.

## Why the conflict graph is triangle-free

Fix a perfect matching M. Put one vertex in J for every facial hexagon alternating on M. Join two vertices if the hexagons share a vertex. At a shared vertex both faces contain the unique incident matching edge. They therefore meet along that edge. Thus J is a subgraph of the plane dual. Each alternating face has three matching edges and there is at most one other face across each edge. This gives maximum degree at most three.

Suppose J contains a triangle. It gives a 3-cycle in the dual triangulation. Such a cycle bounds a face on one side. To see this, deleting the three crossed edges of G gives an edge cut, with connected sides corresponding to the two triangulated disks. Triangles in each disk are connected through their internal edges. A side with t vertices has (3t−3)/2 internal edges, strictly more than t−1 if t > 1, so it contains a cycle. If both sides had more than one vertex this would contradict the [cyclic edge-connectivity theorem for fullerenes](https://scispace.com/papers/a-note-on-the-cyclical-edge-connectivity-of-fullerene-graphs-50457crwr0?utm_source=chatgpt&utm_medium=tool) of Došlić, with a subsequent proof by Qi and Zhang.

The three hexagons would therefore all be incident to a single primal vertex. At that vertex just two of the three incident faces contain the unique matching edge. The third cannot alternate. This contradiction proves the assertion.

## Apply the planar independent set theorem

By the Heckman–Thomas theorem, stated in [Cames van Batenburg, Goedgebeur and Joret](https://scispace.com/papers/large-independent-sets-in-triangle-free-cubic-graphs-beyond-2izwie83cy?utm_source=chatgpt&utm_medium=tool), every triangle-free planar graph of maximum degree at most three has an independent set of size at least three eighths of its order. Apply it to J. The selected faces are pairwise vertex-disjoint and each contains complete edges of M covering all of its vertices. Removing their vertices therefore leaves a perfect matching. This proves the bound for a and hence for F.

An optimal matching for the Fries objective need not attain the Clar optimum. The proof only asks for an independent set of its alternating faces. Compare the definitions and examples of [Fowler, Myrvold and Vandenberg](https://scispace.com/papers/clar-and-fries-structures-for-fullerenes-3h8kcmie?utm_source=chatgpt&utm_medium=tool) and [Hartung's work on lower bounds](https://scispace.com/papers/the-clar-structure-of-fullerenes-3adt4jwbjf?utm_source=chatgpt&utm_medium=tool).

## Consequence for the modified leapfrog family

In the [specified construction](FLIPS.md) there are v = 3N vertices after k flips based on distinct pairs of pentagons. The constructed matching leaves at least N−2k alternating hexagons. Thus

    C ≥ ⌈(v−6k)/8⌉.

The previous elementary coloring proof gave denominator 9. Comparing unrounded expressions gives the target C ≥ ⌈(v−20)/10⌉ for v ≥ 30k−80. Since k ≤ 6 this suffices for v ≥ 100. Orders are multiples of six since N is even. At 90 and 96, taking the worst k = 6 gives 7 and 8 respectively, exactly the rounded targets. **Every member of this family with at least 90 vertices meets the target.** This lowers the earlier sufficient order of 180. It does not address arbitrary fullerenes with few alternating faces.

## Finite regression check

For each of the three existing [parent maps](results/flip_inputs.json), the script tries all 63 nonempty subsets of the six supplied flips. It searches directly for an independent set among untouched parent vertices, rebuilds the dual triangles in matched pairs, checks the six surrounding triangles per chosen vertex, and verifies disjointness and coverage of the remainder. All 189 choices produced witnesses. The new numerical guarantee was strictly stronger on 167. These choices need not produce distinct isomorphism classes. The check does not validate the two cited theorems.

```bash
set -eo pipefail
node scripts/independent_sets.cjs | diff -u results/independent_sets.csv -
```

The next test is to bound F or certify a suitable matching outside the constructed family. The criterion ⌈3a/8⌉ ≥ ⌈(v−20)/10⌉ is sufficient, and failure to meet it is inconclusive.
