# Arbitrary cation positions with a fixed oxygen framework

[Problem](README.md) · [Model](PROOF.md) · [Exchange-only argument](ANTISITES.md) · [Exact interval code](scripts/cations.cjs) · [Output](results/cations.txt)

**Theorem draft · 27 December 2026.** Fix the oxygen sites at their reference positions. Keep the grid step h = 0.975 Å and all interaction and exclusion rules of the reference model. For any period lattice Γ of finite index b in aℤ³, a = 4h, allow **all placements of the b Sr and b Ti on distinct permitted grid sites** in a period cell. Write m for the number of cations outside their own reference sublattice, counting both an Sr on a Ti site and a Ti on an Sr site. Whenever m > 0,

    E − E_ref > 0.56 m eV.

For m = 0 all reference sites are filled. Thus the reference is the unique minimizing assignment up to identical-ion permutations. The theorem covers oblique cells, arbitrary periods, vacancies in the normal cation sites with compensating interstitials, and simultaneous changes to both cation species. Oxygen motion, arbitrary continuous displacements and other force fields remain open. For pure exchanges the [earlier estimate](ANTISITES.md) is much stronger.

## Reference fields and admissible sites

In grid units write X = 000 and Y = 222 for the Sr and Ti residues modulo four. The oxygen residues form O = {022, 202, 220}. The labels also denote their infinite translates by four grid steps. Folding signs and permuting axes, each other candidate cation site has a representative u with 0 ≤ u₁ ≤ u₂ ≤ u₃ ≤ 2. The minimum allowed squared O separation in grid units is 4 for Sr and 2 for Ti. Hence outside X and Y the allowed representatives are

- Sr at 001 or 002,
- Ti at 001, 002, 011, 111 or 112.

The checker verifies this list using the exact exclusion radii. The positions 001 and 002 include all signed coordinate permutations throughout the argument.

Let g be the neutral periodic Coulomb kernel of the primitive cell, in inverse Å, with its regular part used at zero. Write K = 14.399645351950543 and define

    Φ(u) = K [2g(u−X) + 4g(u−Y) − 2 ∑ over o in O of g(u−o)]
    Wⱼ(u) = j Φ(u) + ∑ over o in O of Bⱼ(u−o).

The sums here are over the three basis residues. The charge j = 2 or 4 identifies Sr or Ti and Bⱼ is its Buckingham interaction with one full oxygen orbit, including all images through 10 Å. The [primitive reduction](ANTISITES.md) applies regardless of Γ. The change in energy is the sum of W for new cations minus the sum for old cations, plus the Coulomb quadratic energy Q of the signed charge increments δ. The W terms include the exact changes to every Buckingham interaction because oxygen is fixed and there is no cation–cation Buckingham interaction.

## A bound on Q before the local correction

Put α = 0.55 Å⁻¹, c = α/√π and

    D(u) = ∑ over n in ℤ³ of erfc(α |hu + an|) / |hu + an|,
    V(u) = 2D(u−X) + 4D(u−Y),

omitting a zero denominator. The neutral increment has nonnegative reciprocal Ewald energy and self correction −K c ∑δ². Drop that nonnegative reciprocal energy and all like-sign real-space interactions for now. Every negative increment is at X with magnitude at most 2, or at Y with magnitude at most 4. Replacing the entire negative array by these maximal magnitudes in the attraction of every positive increment gives

    Q ≥ −K c ∑ δ² − K ∑ over positive sites u of δ(u) V(u).

At a positive X site omit the coincident term as in D. Its actual negative charge increment is zero. All periodic images are counted, and the unlike interactions are counted once from their positive ends.

Let s count Sr on Y, t count Ti on X, u₂ count Sr outside X ∪ Y and u₄ count Ti outside X ∪ Y. Then m = s+t+u₂+u₄. The numbers of vacant X and Y sites are u₂+s−t and u₄+t−s. The signed increments are −2 on vacant X, −4 on vacant Y, −2 on Sr at Y, +2 on Ti at X and +j at each occupied off-sublattice site of charge j. Consequently

    ∑ δ² = 8u₂ + 32u₄ − 8s + 16t.

Substituting into the energy bound gives one contribution for each misplaced cation.

| Misplaced cation | Preliminary contribution |
|---|---|
| Sr on Y | W₂(Y) − W₂(X) + 8K c |
| Ti on X | W₄(X) − W₄(Y) − K [16c + 2V(X)] |
| Sr outside X ∪ Y | W₂(u) − W₂(X) − K [8c + 2V(u)] |
| Ti outside X ∪ Y | W₄(u) − W₄(Y) − K [32c + 4V(u)] |

All contributions exceed 0.56 eV except Sr at 001, where the preliminary coefficient is about −0.53844 eV. The following correction is essential.

## Recovering 1.10 eV per Sr at 001

Define fₗ = 4K erfc(α h√ℓ)/(h√ℓ). This is the real-space repulsion between two charge increments of magnitude two and the same sign at squared grid distance ℓ. The function decreases in ℓ. The checker verifies

    f₁ > 1.10,    f₄ > 2.20,    8 f₉ > 1.10,    8 f₁₂ > 1.10.

Assign every Sr of type 001 to its unique nearest X center one grid step away. Examine each center with at least one assigned Sr.

1. **Two or more assigned.** If there are q ≥ 2, any two lie at squared distance at most four. Their positive increments have discarded repulsions totaling at least binom(q,2) f₄ > 1.10 q.
2. **One assigned, X occupied.** The negative charge presumed at X in the attraction estimate is absent. For this Sr the slack at X alone is f₁ > 1.10.
3. **One assigned, X vacant.** There are four Y sites at squared distance 9 from the Sr and 12 from X. For an Sr at (0,0,1) around the origin these are (±2,±2,2). At each let the actual negative magnitude be 2j with j in {0,1,2}. The excess attraction charged to this Sr is (2−j) f₉. The omitted repulsion between the vacant X and this Y contributes j f₁₂. Together they give at least 2 min(f₉,f₁₂). The four contacts thus recover more than 1.10.

No saving is used twice. Assigned Sr pairs belong to a unique group. Attraction slack is indexed by its positive Sr and the specific negative site or image. The recovered negative repulsions join one X to one Y and only one Sr is assigned in that case. In small cells several Y images may belong to the same orbit. They still occur separately in the periodic real-space sum. Equivalently, count interaction orbits under simultaneous translations of both endpoints. Each X–Y orbit has a unique representative with its X endpoint in the chosen period cell.

## Numerical conclusion and checks

The resulting conservative coefficients, rounded down in eV per misplaced ion, are

| Cation | Site types in order | Lower bounds in the same order |
|---|---|---|
| Sr | Y, 001, 002 | 11.941, 0.5615, 4.128 |
| Ti | X, 001, 002, 011, 111, 112 | 14.915, 6.015, 0.5991, 11.060, 2.889, 15.103 |

Their minimum proves the result. The 001 value includes exactly 1.10 of the recovered slack. The certificate uses the integer interval arithmetic and tail bounds in [the exchange calculation](ANTISITES.md). The primitive kernel is checked at both β = 1 and β = 4/5 Å⁻¹. Phases are now quarter turns with cosines exactly 0, 1 or −1. The direct defect sum uses 0.55 in place of 0.43, so the same tail bound suffices. The two primitive evaluations share code. Separate review of the periodic contact bookkeeping and force-field implementation is still needed.

Run from this problem directory using Node.js with BigInt.

```bash
set -eo pipefail
node scripts/cations.cjs | diff -u results/cations.txt -
```

## Separate field check · 27 December 2026

A [floating-point calculation](scripts/field_check.cjs) scans signed, unfolded displacements between basis sites, using a reference Ewald parameter of 0.72 Å⁻¹. It sums direct and reciprocal image indices from −7 to 7 in each coordinate without grouping by symmetry. It evaluates erf by the positive series obtained from its first-order equation, multiplying by exp(−x²) after 140 recurrence steps, and sets erfc to zero above 6. This approximate computation is independent of the interval arithmetic. The [12 results](results/field_check.txt) all fall inside the printed intervals in [the cation calculation](results/cations.txt) and [the exchange calculation](results/antisites.txt). The 001 correction of 1.10 eV and the defect bookkeeping are shared assumptions. Only the interval programs provide error guarantees.

```bash
set -eo pipefail
node scripts/field_check.cjs | diff -u results/field_check.txt -
```
