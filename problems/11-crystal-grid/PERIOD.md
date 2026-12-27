# A deficit test for four-step periodicity

[Problem](README.md) · [Off-support count M](GAP.md) · [Model and pair counts](PROOF.md)

**27 December 2026 · Additional lemma for review.** Let the periodic grid side be 4r, r ≥ 2, and write b = r³. For each species i consider the displacement class (0,0,4), the signed permutations of a four-step shift along one axis. Its size q is six for r ≥ 3 and three for r = 2. Let

    D = 5b q − ∑ᵢ Xᵢᵢ(0,0,4),   K = 2q.

An occupied site contributes one unit to D for each shift in the class that fails to reach another site of the same species. Thus D ≥ 0. The following dichotomy holds outside the reference translation orbit.

1. At least one species is not four-periodic. Then D ≥ K.
2. All species are four-periodic. Then D = 0 and M ≥ 2b².

## Proof

Within each fixed coordinate residue modulo four, the four-step shifts form the nearest-neighbor graph of a three-dimensional torus of side r. For one species in one residue, the corresponding contribution to D is exactly the number of edges leaving its occupied subset. Count each edge only from its occupied endpoint. For r = 2, positive and negative unit shifts coincide.

Every nonempty proper subset of this torus has at least q edges leaving it. For r ≥ 3, a coordinate line containing both occupied and empty sites has at least two crossing edges along its cycle. If each axis has such a line, the sum is at least six. Otherwise the subset is invariant along one axis. Since it is nonempty and proper, there is a mixed line in another direction, repeated in all r slices along the invariant axis. These r lines give at least 2r ≥ 6 crossings. For r = 2 a mixed line contributes one edge. If exactly k axes lack mixed lines, each remaining direction supplies at least 2ᵏ mixed lines by translation. The three possible lower bounds (3−k)2ᵏ for k = 0, 1, 2 are all at least three.

Each species has a number of sites divisible by b. If one of its residues has strictly between zero and b occupied sites, there must be at least two such residues since all other residue totals are multiples of b. Together these contribute at least 2q, proving the first case.

If no residues are partially occupied, compress each full residue to a single atom. There are five atoms on 64 residue sites. Each off-support ordered residue pair expands to b² pairs in the original placement. The same holds for a pair of two different species counted once. Using the [residue argument](GAP.md), either multiple adjusted cosets occur and there are at least four offending residue pairs, or the two cation residues differ in the same coset and there are two. Equal cation residues in the same adjusted coset force a reference translate. This proves the second case.

## Application to the relaxation

For all nontranslates M ≥ 4b−2. The dichotomy therefore gives the single linear bound

    D + K (M − 4b + 2)/(2b² − 4b + 2) ≥ K.

Alternatively certify the two cases separately. In the first, enforce the bound on D in addition to the overall lower bound on M. In the second, if an existing certificate without the D constraint gives B using a nonnegative weight λ times the lower limit 4b−2, replace the limit by 2b². The same multipliers give B + λ(2b²−4b+2). A certificate that assumes D ≥ K cannot be used directly for the second case.
