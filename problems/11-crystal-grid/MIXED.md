# A joint bound for cation exchanges and one-step oxygen shifts

[Problem](README.md) · [Oxygen proof](OXYGEN.md) · [Cation exchange proof](ANTISITES.md) · [Checker](scripts/mixed.cjs) · [Output](results/mixed.txt)

**Theorem draft · 27 December 2026.** Use the [same grid and interaction model](PROOF.md) for any finite-index period lattice Γ contained in aℤ³. Retain the cation site set X ∪ Y, allowing arbitrary stoichiometric rearrangements of Sr and Ti on it. Allow every oxygen to stay at its own reference center or shift one grid step to a site of type 012, subject to the model exclusions. For k exchanged Sr/Ti pairs and m shifted oxygens with k+m > 0,

    E − E_ref > 3.8 k + 0.67 m eV per period cell.

This accommodates changes in both sublattices at once. Each oxygen center has one assigned ion by the injective matching in [Section 1 of the oxygen proof](OXYGEN.md) and stoichiometry. In particular the hypothesis can be stated by allowing oxygen only at residues 022 and 012 under signed permutations. An unrestricted additive extension is impossible. Translating the entire reference by grid vector (2,2,2) exchanges all cations and places every oxygen at a residue of type 002 while leaving the energy unchanged.

## One expansion including the mixed terms

Expand the full reciprocal Ewald energy at α = 0.61 Å⁻¹ about the reference. Drop only the nonnegative quadratic energy of the **combined** charge increment. The remaining reciprocal linear term splits exactly into the cation and oxygen increments. The self term is constant at fixed composition. In the direct Coulomb and Buckingham sums, first change the oxygen positions alone and the cation species alone, then include the cation–oxygen mixed differences described below. Thus the two separate lower bounds can be reused only at this common splitting parameter and only together with the mixed correction.

The oxygen-only terms of this expansion give at least 0.67 m eV by [the oxygen proof](OXYGEN.md), including a strict margin if m > 0. Retain, in addition, the following nonnegative slack for each nearest-center oxygen pair. For each center s write xₛ for its actual oxygen position and λₛₜ for its [endpoint contribution](OXYGEN.md) in the direction of t. Put

    Rₛₜ = V(|xₛ−xₜ|²) − λₛₜ − λₜₛ,       |s−t|² = 8.

Only the two λ values were used for that pair in the oxygen certificate. Thus this slack is available even when the other oxygen estimates hold with equality.

For cations use the [exchange calculation](ANTISITES.md) with the direct attraction sum evaluated at the new α. Its linear exchange coefficient L exceeds 65.170099 eV using the [existing interval output](results/antisites.txt). The bound per exchanged pair is

    L − 4K [2α/√π + D_α(Y)] ≥ 25.037002 eV.

Here D_α is the primitive real-space Coulomb sum without K and Y = 222. For clarity on self terms, the full linear cation term uses the regularized potential and hence contains its self part. The quadratic defect self correction −8Kα/√π per pair cancels that linear self part at unchanged composition. The reciprocal quadratic term is excluded in this computation just as in the oxygen computation. Consequently their sum represents the retained contributions in the combined expansion.

## The interaction between changes

Let n denote squared grid distance and r = 0.975√n Å. Define

    F(n) = B_Ti−O(r) − B_Sr−O(r) − 4K erfc(αr)/r      for n ≤ 105,
    F(n) = 0                                            otherwise.

This function describes changing a Sr to Ti against a single oxygen, with real-space Coulomb and Buckingham interactions. At an X site p occupied by Ti, the mixed correction for each oxygen is

    F(|xₛ−p|²) − F(|s−p|²).

At a Y site occupied by Sr the sign is reversed. The neglected direct Coulomb tails cost at most 2 × 10⁻¹⁰ eV per changed cation, by applying the oxygen shell bound once to the initial and once to the final positions.

For a changed Y sum the worst correction for each oxygen over its five possible positions. For a changed X do the same outside the twelve nearest centers at squared distance eight. The enumeration needs only offsets with coordinate magnitudes at most 11 since the motion has length one and the cutoff has radius below 11. Including the tail allowances gives the following lower bounds.

| Contribution | Bound per site (eV) |
|---|---:|
| All centers at a changed Y | −14.543558 |
| Non-nearest centers at a changed X | −0.061118 |

## Twelve-center estimate

At each changed X with position p let C(p) consist of the twelve nearest oxygen centers. The checker verifies the local inequality

    ∑ over s in C(p) of [F(|xₛ−p|²) − F(8)]
      + ½ ∑ over unordered nearest pairs s,t in C(p) of Rₛₜ ≥ −6.60 eV.

For each slot it considers the five options of staying or moving in one of the four allowed directions. Configurations violating oxygen exclusion within C(p) are rejected. Pair costs at squared center distance eight are half the unused contact slack, and all other allowed pairs contribute zero to this local expression. Center separations with squared distance above 16 are at least √24 in this set. Such centers cannot violate the exclusion after two one-step displacements. The checker rounds each separate lower endpoint down to integer milli-eV. It searches assignments sequentially, pruning when the current subtotal plus the sum of remaining individual minima already reaches −6600. Unassigned pair contributions cannot be negative. The verified search visits 2,313,403 partial assignments and never reaches a complete assignment below the target. All finite integer subtotals are much smaller than the exact-integer limit of JavaScript numbers.

To sum the local inequalities, every nearest pair of centers is contained in exactly two X neighborhoods. For example, centers (0,2,2) and (2,0,2) share only X positions (0,0,0) and (0,0,4). Signed permutations, translations by multiples of four and reversing the pair give all cases. A pair therefore spends at most its full slack, including if one or neither X is changed. This counting uses periodic images separately and remains valid when the two X positions have the same period residue.

## Conclusion

There is one changed X and one changed Y per exchanged pair. The exchange contribution after mixed corrections is at least

    25.037002 − 14.543558 − 0.061118 − 6.60 = 3.832326 eV.

Together with the retained oxygen bound this proves the theorem. The [standalone checker](scripts/mixed.cjs) repeats the oxygen interval calculation, uses the linear exchange lower endpoint from [the exchange checker](scripts/antisites.cjs), and evaluates the additional mixed bounds. Its numerical primitives are shared with those calculations. Run from the problem folder under Node.js 18 or later.

```bash
set -eo pipefail
node scripts/antisites.cjs | diff -u results/antisites.txt -
node scripts/mixed.cjs | diff -u results/mixed.txt -
```

The contact argument and the common Ewald expansion need external review. Larger oxygen displacements, cation interstitials and unrestricted simultaneous defects are not covered.

## Independent primitive check

The [direct calculation](scripts/mixed_primitive.cjs) tests all 65 feasible primitive-cell oxygen triples of the stated types with both cations exchanged. The unchanged cation self-image sum and the product of the two cation charges are invariant under a complete swap in a primitive cell. Every tested difference is above the proposed joint bound. Two Ewald parameters agree to within 10⁻⁸ eV. See the [four minimum gaps](results/mixed_primitive.csv). This check is floating-point and tests only this smallest period.

```bash
set -eo pipefail
node scripts/mixed_primitive.cjs | diff -u results/mixed_primitive.csv -
```
