# At least 4b−2 off-support counts for every other placement

[Problem and progress](README.md) · [Pair counts and energy conventions](PROOF.md)

**27 December 2026.** Let the periodic grid have side 4r, spacing 0.975 Å and b = r³. There are b Sr, b Ti and 3b O atoms on distinct sites. The reference repeats the five-ion pattern every four steps in each direction. Let M be the sum of the counts in species/displacement classes absent from the reference. Same-species pairs count in both directions. Unlike-species pairs count once. Then every placement outside the translation orbit satisfies **M ≥ 4b−2**.

| Grid | b | Minimum M outside the orbit |
|---|---:|---:|
| 8³ | 8 | 30 |
| 12³ | 27 | 106 |
| 16³ | 64 | 254 |

## Reduction to four residues

Reduce coordinates modulo four. For Ti only, subtract (2,2,2) before reducing. Denote the four-element subgroup {000,022,202,220} by H, writing three digits for the three coordinates. The reference fills residue 000 with Sr, shifted residue 000 with Ti and the three other H residues with O. Each filled residue has exactly b sites.

For a given pair of species, its displacement class occurs in the reference exactly under the conditions below on the difference of the adjusted residues.

| Species pair | Allowed adjusted differences |
|---|---|
| Sr–Sr, Ti–Ti, Sr–Ti | 000 |
| Sr–O, Ti–O | H except 000 |
| O–O | H |

Indeed, differences between the three oxygen residues exhaust H. For any allowed difference all its lifts modulo 4r occur because the occupied residue classes are full. Permuting coordinates and changing signs preserves every condition, since ±2 are identical modulo four. Thus pooling displacements into cubic symmetry classes does not change the test.

If the adjusted residues occupy more than one coset of H, take a nonempty coset containing k of the 5b atoms. Every pair across its boundary contributes at least one to M. Therefore M ≥ k(5b−k) ≥ 5b−1.

Otherwise translate into H. On its four residues write s, t, o for the vectors of Sr, adjusted Ti and O counts. The 4b atoms of Sr and O fill the 4b available sites, so oᵢ = b−sᵢ. The b Ti occupy sites in the disjoint unshifted coset H+(2,2,2). Counting violations in the table gives

    M = 2(b² − s·s) + (b² − t·t) + 2(b² − s·t).

Here Sr–O contributes s·o = b²−s·s, matching Sr–Sr. Ti–O contributes t·o = b²−s·t, matching Sr–Ti.

A nonnegative integer vector of sum b split over at least two entries has squared norm at most (b−1)²+1, by concentrating all but one unit in one entry. If either vector splits, s·t ≤ b(b−1). Thus a split t costs at least (2b−2)+2b = 4b−2. A split s costs at least 2(2b−2)+2b = 6b−4. If both are concentrated at different residues, M = 2b² ≥ 4b−2. If they coincide, every site is forced and we have a translate of the reference.

## Attainment and energy interpretation

Leave Sr and O fixed. Move one Ti from (2,2,2) to (2,0,0). Its adjusted residue becomes 022, so s = (b,0,0,0) and t = (b−1,1,0,0). This placement attains 4b−2. All old Sr–O and O–O separations are at least √8 grid steps. The new Ti is at least two steps (1.95 Å) from every O, exceeding the Ti–O cutoff of 1.3275 Å for the hard exclusion. No other hard exclusion is used.

This is sharp for M. It does not identify the second-lowest energy. Given a lower bound L on energy minus a nonnegative penalty λ times M, every nontranslate has energy at least L + λ(4b−2). Each grid requires its own verified energy bound.
