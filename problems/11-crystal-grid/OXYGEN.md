# Oxygen defects with fixed cations at arbitrary commensurate periods

[Problem](README.md) · [Manuscript](MANUSCRIPT.md) · [Interval checker](scripts/oxygen.cjs) · [Output](results/oxygen.txt)

**Theorem draft · 27 December 2026.** In the [specified model](PROOF.md), keep the reference Sr and Ti sites fixed. For any period lattice Γ of finite index b in aℤ³, a = 3.9 Å, allow all feasible placements of the 3b oxygen ions on the periodic grid. If m > 0 oxygens lie outside their reference sites, then

    E − E_ref > 0.67 m eV per period cell.

For m = 0 the configuration is the reference up to permutation of identical ions. This bound and the [fixed-oxygen theorem](CATIONS.md) address different sets of competitors. Neither can be added to the other to justify arbitrary simultaneous defects. The result requires the stated grid and fixed cation framework.

## 1. Classify the sites and assign oxygen ions to centers

Use grid steps h = 0.975 Å, so the Sr and Ti residues are X = 000 and Y = 222 modulo four. Call the reference oxygen sites **centers**, at residues 022, 202 and 220. Write a residue by folding signs and sorting its coordinates. A permissible oxygen must have squared grid distance at least four to each Sr, at least two to each Ti and at least five to every other oxygen. Enumerating all 64 residues gives four possible site types 002, 012, 022 and 112. Only 022 is a center.

An oxygen of type 012 lies exactly one step from a unique center. Assign it to that center. An occupied center retains its own oxygen. The four possible 012 sites assigned to one center differ from it by a unit step along either coordinate with residue two. No two can be occupied together or with the center, by the oxygen exclusion. Thus the assignment is injective. Call these centers shifted and stationary, respectively. All remaining centers are called vacant for the purposes of the assignment. Their number equals the number of 002 and 112 oxygens, which we leave unassigned.

Work in the infinite periodic lift and count modulo translations in Γ. This convention counts distinct image contacts separately even in a one-cell period. All assignments above commute with period translations.

## 2. Separate a one-site potential and a short-range oxygen pair interaction

Set α = 0.61 Å⁻¹ and K = 14.399645351950543 eV Å. For squared grid separation n > 0 put R = h√n and

    V(n) = 4K erfc(αR)/R + 1388.77 exp(−R/0.36262) − 175/R⁶    for n ≤ 105,
    V(n) = 0                                                   for n > 105.

The Buckingham cutoff is exactly n ≤ 105. The positive real-space Coulomb tail beyond that cutoff will be handled separately. Let g be the primitive periodic Coulomb kernel without K, regularized at coincidence, and D_α the primitive sum of erfc(αR)/R excluding zero separation. Write O for the three center residues, B_Sr and B_Ti for the full short-range orbit sums against the two fixed cations, and define

    Φ(u) = K [2g(u−X)+4g(u−Y)−2∑ over o in O of g(u−o)]
    W(u) = −2Φ(u) + B_Sr(u−X) + B_Ti(u−Y)
           −4K∑ over o in O of D_α(u−o) + 8Kα/√π [u is a center].

In the reciprocal Ewald energy at α expand the squared amplitude around the reference and drop the nonnegative quadratic remainder. The linear term is the reference reciprocal field times the oxygen charge increment. It is primitive periodic by the [coset argument](ANTISITES.md), independently of Γ. The real cation–oxygen terms, including Buckingham interactions, are exactly linear in oxygen occupancy, and the Ewald self term is constant at fixed composition. Combining these gives W, up to a constant. In particular, the expression −2Φ still contains the reference real oxygen field, which must be subtracted. The positive correction at a center cancels the −2α/√π regularization of the Coulomb kernel there, including the product of charges. This leaves the desired reference reciprocal field.

The energy change is therefore at least the sum of W(u)−W(022) over off-center oxygens, plus the change in the unordered oxygen pair sum of V, minus 10⁻¹⁰ m eV. To see the tail allowance, all stationary–stationary pairs cancel. Charge the lost positive reference tail to shifted or vacant centers and discard any new positive terms on changed pairs. In each shell j ≤ R < j+1 for integer j ≥ 10 there are at most (3j)³ grid sites and each contributes at most 4K exp(−α²j²)/j eV. The first shell bound is below 1.2 × 10⁻¹¹ eV and successive bounds have ratio below one half. The number of changed centers is m.

## 3. Nearest center contacts

Every center has eight other centers at squared distance eight. All remaining center distances have squared length at least 16. For each nearest unordered center pair assign a number to each end. Let v be the vector toward its partner. For a shifted end let δ be its displacement to the assigned oxygen.

| End | Contribution in eV |
|---|---:|
| Stationary | S = V(8)/2 |
| Shifted, δ·v = 2 | T = 0.390 |
| Shifted, δ·v = −2 | A = −0.296 |
| Shifted, δ·v = 0 | N = 0.034 |
| Vacant | Z = −0.390 |

The new pair interaction is at least the sum of these two numbers, taking zero for a missing pair. Stationary pairs give equality. For other pairs the [checker](scripts/oxygen.cjs) considers all eight offsets at center 022, each possible displacement at either end, and vacancy. It skips forbidden occupied pairs at squared distance below five. All 272 remaining nontrivial inequalities pass. Permuting coordinates covers the other center types.

Summing by endpoints, each shifted center incurs a change at least 2T+2A+4N−8S and each vacant center incurs at least 8Z−8S. Indeed, the four shifts are symmetry equivalent and exactly two of the eight offsets point toward the shift, two away and four perpendicular. Each missing pair receives valid endpoint bounds even if both ends are vacant.

## 4. Other center contacts

For 16 ≤ n ≤ 105 the checker verifies V(n) < 0. Thus a missing non-nearest pair incurs no loss. For a shifted center c with new position u and each other center y beyond the nearest shell, assign the minimum of the following quantities to c.

- Zero.
- V(|y−u|²)−V(|y−c|²) for a stationary partner.
- [V(|y+δ−u|²)−V(|y−c|²)]/2 for each allowed shift δ at y.

A pair of shifted centers is thereby charged at most half its change to each end. A shifted–stationary pair is charged in full to its shifted end. Missing pairs can absorb a nonpositive bound. The sum is identical for all shifts by symmetry, so the checker evaluates c = 022 and u = 012 only. Both old and new costs are zero if any component of y−c exceeds 12 in absolute value.

## 5. Pairs involving unassigned oxygens

For each 002 or 112 oxygen at u retain only negative V contributions against all actual oxygens. This is safe even for two unassigned oxygens, since the negative contribution is then counted twice in a lower bound. For each integer vector z consider the eight positions u+z−e, with e in {0,1}³. This cube holds at most one oxygen because all differences have squared length at most three. Take the minimum of zero and V over the permissible oxygen sites in the cube between squared distances five and 105 from u. Sum over z with coordinates −11 to 11 and divide by eight. Every relevant relative site occurs in exactly eight such cubes. This bounds the full negative interaction at u from below. The enumeration uses all site types allowed by the fixed cations, so ignoring additional oxygen exclusions only weakens the estimate.

## 6. Result and verification

Charge each unassigned oxygen one vacancy cost in Section 3. Its other cost is from Section 5. Charge a 012 oxygen the shifted cost in Section 3 and the bound of Section 4. Combining these with the linear term and subtracting the tail allowance gives the following lower endpoints rounded down in eV.

| Oxygen type | Linear contribution | Final lower bound |
|---|---:|---:|
| 002 | 8.011018 | 0.709589 |
| 012 | 3.109738 | 0.673929 |
| 112 | 8.132619 | 0.780680 |

This proves the claimed coefficient. The rows are bounds on a decomposition of the total cost. They need not be the energies of isolated relaxed oxygen defects.

The program adapts the BigInt interval primitives from [the cation calculation](scripts/cations.cjs). The primitive kernels use β = 1 and 4/5 Å⁻¹ with α fixed in the direct oxygen term. The [existing truncation proof](ANTISITES.md) applies because all kernel offsets have coordinates between zero and two grid steps and α exceeds the smallest permitted splitting there. For the finite V table, any erfc argument above five is bounded between zero and 1.5 × 10⁻¹¹. The two β calculations share arithmetic. Reproduction in a separate implementation and review of the pair bookkeeping are desirable.

Run from this problem folder with Node.js 18 or later.

```bash
set -eo pipefail
node scripts/oxygen.cjs | diff -u results/oxygen.txt -
```

## 7. Independent small-cell comparison

The [direct energy check](scripts/oxygen_primitive.cjs) enumerates all 476 admissible oxygen triples among the 30 permitted sites of a single primitive cell. It computes the changes in pair energy at two different Ewald parameters, 0.731 and 0.956 Å⁻¹, using floating point and no center assignment, nearest-contact inequalities or cube bounds. Self-image and fixed-cation terms cancel. The two calculations agree to better than 10⁻⁸ eV on each difference. In this cell, the [smallest observed gaps](results/oxygen_primitive.csv) at one, two and three misplaced oxygens were 8.49324039, 14.97869819 and 19.45637340 eV. This finite comparison cannot establish the claim for other periods and has no role in the interval proof.

```bash
set -eo pipefail
node scripts/oxygen_primitive.cjs | diff -u results/oxygen_primitive.csv -
```
