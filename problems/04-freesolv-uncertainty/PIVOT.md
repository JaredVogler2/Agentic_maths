# How precisely must one uncertainty be known to protect the ranking?

[Research log](README.md) · [Source investigation](SOURCES.md) · [Exact computation](scripts/pivot.py) · [Output](results/pivot.txt) · [Replay](REPRODUCE.md)

**28 December 2026 UTC.** In the paired FreeSolv comparison, confirming an uncertainty **below 0.114670691040… kcal/mol** for 2-hydroxybenzaldehyde (`mobley_2850833`) would guarantee that v0.31 has smaller weighted mean absolute error than v0.52. This holds under every combination of the other 102 allowed changes. The stored value is 0.10. Its experimental support still needs verification. See [the source record](SOURCES.md).

## The two readings of the record

Use the [previous paired sample](README.md#progress-log) of 640 records with matching IDs and SMILES. Keep both changelog-supported uncertainties fixed. Each other eligible record can independently retain its stored experimental uncertainty or use 0.60 kcal/mol. The gap is weighted MAE of v0.52 minus weighted MAE of v0.31, with the same inverse experimental variance weights in both releases.

| Fixed uncertainty of 2-hydroxybenzaldehyde | Minimum gap, kcal/mol | Maximum gap, kcal/mol |
|---|---:|---:|
| 0.10 | +0.012380169375 | +0.242345384766 |
| 0.60 | −0.040208045757 | +0.157094696906 |

These are attained extrema, rounded for display. Between them, discrete reset choices need not attain every value. The same extrema apply if each other eligible uncertainty varies continuously between its two endpoints.

## Sharp boundary

For a record i, let dᵢ be the newer absolute error minus the older one. The reported gap is ∑ wᵢ dᵢ / ∑ wᵢ with wᵢ = 1/σᵢ². All weights are positive. The experimental value of the pivotal record is −4.68. Its predictions changed from −4.89 to −8.81, giving d = 4.13 − 0.21 = **3.92**. Thus the numerator equals

    3.92 / σ² + A,

where A sums the other 639 terms. Taking each of the other weights at the endpoint minimizing its contribution gives A_min ≈ −298.113200858406. Maximizing instead gives A_max ≈ +732.273030923846. Choices on different rows are independent, so both endpoints are attained. This linearity in each weight also covers all interpolated uncertainties.

Define σ* = √(−3.92 / A_min). The [output](results/pivot.txt) gives the exact rational square. Integer comparisons show

    0.114670691040 < σ* < 0.114670691041.

For every positive σ below σ*, even the minimum numerator is positive. At σ* it vanishes for a minimizing choice. Above σ* it is negative while the maximum stays positive. Thus either release can lead above the threshold. The threshold describes the sensitivity of this particular score. It supplies no measurement of σ.

## Why this record is unique

Start with all 103 eligible values stored. Switching record i to 0.60 changes the numerator by gᵢ = dᵢ (1/0.60² − wᵢ). Let L be the file numerator plus ∑ min(0,gᵢ). Forbidding just switch i raises the minimum to L − min(0,gᵢ). Among all 103 choices only `mobley_2850833` makes this positive. Every other single hold still permits a negative numerator.

Exact enumeration gives zero reversals among the 103 one-record changes and 5,253 two-record changes. There are **14 reversing triples among 176,851**. Every such triple includes `mobley_2850833` and `mobley_667278`. The [output](results/pivot.txt) lists the 14 possible third records. Holding `mobley_667278` at its stored value removes all triple reversals, yet larger sets of changes can still give a gap of −0.020581338647.

## Independent calculation of the gap magnitudes

To maximize the ratio, sort the dᵢ and use high weights above a candidate threshold and low weights below it. To minimize, reverse those choices. The program tests every cut in this order. For the proposed maximum v it separately verifies that ∑ max(wᵢ(dᵢ−v)) = 0, with the maximum taken over each row's weight choices. Every denominator is positive, so no choice exceeds v. Reversing signs certifies the minimum. This sorted search reproduces the earlier unrestricted extrema obtained by [residual iteration](scripts/weight_extremes.py). All comparisons use fractions or integers.

The study concerns these two parameter releases and their shared compounds. It does not infer statistical superiority on new molecules, correct any experimental value or assume that replacing the unresolved uncertainties is justified.
