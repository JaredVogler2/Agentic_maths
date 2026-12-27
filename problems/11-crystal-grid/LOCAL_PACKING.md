# A stronger Ti neighborhood inequality

[Problem](README.md) · [Energy model](PROOF.md) · [Earlier bound](AUDIT.md) · [Integer checker](scripts/local_packing.py) · [Output](results/local_packing.txt)

**27 December 2026 · Proof for review.** Let Xᵢⱼ(s) count pairs in the cell at squared grid distance s, counting both orientations for like species and counting unlike pairs once. Write b for the number of Ti atoms. In the specified periodic grid model, the following inequality holds for every side 4r ≥ 8.

    (3/2) X_OTi(3) + X_OTi(4) + X_OTi(5)
      − (X_OO(5) + X_OO(6))/4
      − (5/8) X_TiTi(2) − X_TiTi(6)/2  ≤  6b.

The earlier inequality charged 3/2 and 6 per ordered O–O count at 5 and 6. Here the charge falls to 1/4 for each, with two additional corrections for nearby titanium pairs. The inequalities are complementary. The repeated reference attains equality in both.

## Local certificate

Around each Ti take the 38 possible O offsets with squared lengths 3, 4 and 5. Assign each occupied offset weight 3/2 at 3 and 1 otherwise. Call the total W and let f count **unordered** pairs in this neighborhood at squared distance 5 or 6. The O–O exclusion requires mutual squared distance at least 5. The finite lemma is

    4W ≤ 24 + f.

The checker visits every feasible subset once. It visits the empty set, then tries every possible first offset and recurses on the compatible later offsets in a fixed order. Of 65,994 subsets, 1,037 give equality, including 1,028 with f positive. Thus for this W and constant term, the common coefficient 1/4 per local conflict cannot be decreased.

## How often can a pair be charged?

Write Aₛ and Bₛ for the numbers of **unordered** O–O and Ti–Ti pairs at squared distance s. The checker establishes three small facts.

1. A pair of O at 5 has at most two common Ti centers. A pair at 6 has eight candidate centers.
2. For the latter eight candidates take any subset of occupied Ti sites. Its size minus the number of pairs in that subset at 2 or 6 is at most two, by enumeration of all 256 subsets.
3. For a pair of Ti at 2 or 6, form the intersection of their two offset sets. On enumerating all allowed O subsets of this intersection, the largest number of O–O pairs at 6 is five or four, respectively.

One representative per distance suffices by sign and coordinate symmetry. The representatives at 2, 5 and 6 are (0,1,1), (0,1,2) and (1,1,2). Each offset component is at most two in absolute value. A difference within the shell therefore has components at most four, exactly within the minimum-image range even on the smallest grid. In a common-neighborhood calculation the fixed pair has coordinate differences at most two. Any other periodic lift would have a component of magnitude at least six, impossible for a difference of shell offsets. Thus the enumeration also covers neighborhoods crossing the periodic boundary.

Sum f over all Ti. Each O pair at 5 contributes at most two. Each pair at 6 contributes at most two plus one per nearby pair of common Ti centers at 2 or 6. Reversing this latter count and using the third fact gives

    ∑ f ≤ 2 A₅ + 2 A₆ + 5 B₂ + 4 B₆.

Sum the local certificate, divide by four and use Aₛ = X_OO(s)/2 and Bₛ = X_TiTi(s)/2. This proves the displayed global inequality. It supplies a valid constraint for the energy problem. Its impact on a numerical lower bound depends on the certificate multipliers.

## Reproduce

Run from this problem folder with assertions enabled. Only the Python standard library is required.

```bash
set -eo pipefail
python3 scripts/local_packing.py | diff -u results/local_packing.txt -
```
