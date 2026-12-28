# Two disjoint face covers of an arbitrary fullerene

[Problem](README.md) · [Pentagon path criterion](PENTAGON_PATHS.md)

**Proof draft · 28 December 2026.** A face cover here is a set of faces meeting every vertex of the fullerene. Two covers are disjoint if they have no face in common. Faces belonging to the same cover may intersect. For any fullerene with v vertices and Clar number C,

    C = v/2 + 2 − min (|S| + |R|),

where S and R range over disjoint face covers. In particular the numerical target is equivalent to finding two disjoint face covers with combined size at most ⌊2v/5 + 4⌋. This reformulation and the one-cover bound below apply without any construction hypothesis. They do not prove that the desired covers exist, and priority is unverified.

## Proof

Let T be the spherical dual triangulation. Throughout, a triangle means a facial triangle of T. A red and blue coloring of its vertices in which every triangle has both colors specifies a perfect matching of the fullerene. Mark the unique monochromatic edge of each triangle. Both triangles at a marked edge agree on it, so the corresponding primal edges are a perfect matching.

A fullerene is bridgeless and cubic, so it has a perfect matching by Petersen’s theorem. Conversely every perfect matching gives such a coloring and thus a feasible pair of covers. Mark the edges of T dual to the primal matching, start at one vertex of T and change color precisely when traversing an unmarked edge. The rule is consistent around each triangle, since exactly two sides are unmarked. It is therefore consistent around every cycle by adding triangle boundaries on one side modulo two.

Given disjoint covers S,R, color them red and blue respectively and leave the other faces temporarily uncolored. Every triangle has both colors, so the uncolored vertices are independent. Around each uncolored vertex the neighbors alternate red and blue, since consecutive neighbors must supply both colors in the intervening triangle. Its degree is therefore six. Give the uncolored vertices arbitrary colors. Their incident edges now alternate marked and unmarked, so the corresponding hexagons are disjoint and alternate on the same matching.

Conversely start with any Clar cover, completing each selected hexagon with three alternating matching edges. Use the coloring of the resulting perfect matching. Erase the colors at the selected faces. Each affected triangle loses exactly one color label, and its other two vertices have opposite colors since the two sides at the erased vertex alternate between marked and unmarked. Thus both remaining color classes cover every primal vertex. Exactly C faces can be left uncolored at optimum. Euler's formula gives v/2 + 2 faces in total and proves the claim.

## A sufficient test from a single cover

Suppose S meets every triangle of T in one or two vertices. Put s = |S| and let p be the number of pentagons in S. Write P for the complementary set. Color S red and P blue. In T[P] let mᵢ count vertices of degree i. The degree in this induced graph is at most three, since consecutive neighbors in the cycle about a blue vertex cannot both be blue. Exactly the degree-three vertices correspond to blue alternating faces. Indeed three blue neighbors force a six-cycle with alternating colors.

Counting triangle incidences at S gives 6s−p. Subtracting the v triangles counts those with two red vertices, twice the number of red-red edges. There are v/2 monochromatic edges altogether. Hence the blue degree sum is 2v−6s+p. Subtract twice the number of blue vertices to obtain

    m₃ = v − 4s − 4 + p + m₁ + 2m₀.

Let q be the minimum total vertex cost of six paths pairing the twelve pentagons in T, giving cost one to the m₃ blue vertices of degree three and zero elsewhere. Removing all of these vertices used on the paths leaves a bipartite conflict graph by the [parity criterion](PENTAGON_PATHS.md). The criterion applies to any subset of alternating faces. A larger color class gives

    C ≥ ⌈(v − 4s − 4 + p + m₁ + 2m₀ − q)/2⌉.

In particular 4s−p+q ≤ 4v/5 suffices for the target. The bound can also be used with any explicit pairing cost in place of q. When minimizing 4s−p among sets meeting every triangle once or twice, no red vertex can be alternating. Recoloring it blue would preserve the condition and lower the cost. Thus in that optimization all alternating faces are counted by m₃.

One next question is how small 4s−p and the pairing cost can be made **simultaneously**. A large value of the sufficient test on a particular cover gives no obstruction to a different pair of disjoint covers.
