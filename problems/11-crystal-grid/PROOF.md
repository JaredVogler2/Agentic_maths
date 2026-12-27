# A finite certificate for the 8 × 8 × 8 SrTiO₃ problem

[Problem and progress](README.md) · [Standalone verifier](scripts/verify_grid.py) · [Dual data](results/dual.json)

## Scope

The claim concerns exactly 24 O, 8 Sr and 8 Ti on distinct points of the periodic grid G = (ℤ/8ℤ)³, cubic cell side 7.8 Å. Each index step is 0.975 Å. There is no symmetry constraint on the placement. Adopt the decimal parameters in [PS-L081's model](../../publication_scout/opportunities/PS-L081_certified-crystal-structure-prediction/work/A1_exhaustive_P1_g4/model.py) as exact constants. Evaluate half the ordered periodic pair sum including self images, excluding the zero self interaction. Use the neutral Ewald sum and the Buckingham term A exp(−r/ρ) − C/r⁶ through 10 Å, without taper. Apply the 0.75 times sum of radii exclusion only to the three species pairs with Buckingham terms, as in the [orbit calculation](../../publication_scout/opportunities/PS-L081_certified-crystal-structure-prediction/work/A3_highs_orbit_ip/orbit_ip.py). The checker lists all constants directly.

The [known placement](../../publication_scout/opportunities/PS-L081_certified-crystal-structure-prediction/work/A3_highs_orbit_ip/result_SrTiO3_2_G195_g8.json) has Sr on coordinates all 0 modulo 4, Ti all 2 modulo 4 and O with two coordinates 2 and one 0 modulo 4. Its energy is approximately **−1267.357329666755 eV**. Under the assumptions above the following certificate makes this a candidate proof of global minimality, unique up to translation and permutations within species.

## A necessary constraint on every placement

For each species pair i ≤ j and displacement class d, let xᵢⱼ(d) count ordered pairs starting at i and ending at j. The class is the sorted triple of absolute minimum-image coordinates. It includes all sign changes and axis permutations. There are 35 classes and six species pairs. Index 0 includes self pairs. The constraints are

- the sum over d is NᵢNⱼ,
- the origin has Nᵢ pairs for i = j and zero otherwise,
- excluded pairs have count zero,
- every other count is between zero and min(NᵢNⱼ, |d| min(Nᵢ,Nⱼ)), where |d| is orbit size.

The cap follows by counting at most one endpoint at each displacement from each possible starting site, and then reversing the pairs. The pair-potential coefficient cᵢⱼ(d) includes a factor of ½ for i = j. Cubic symmetry makes it constant within each class.

For frequency k, let Kₖ(d) be the average of cos(2π k·z/8) over z in class d. Let v be any real triple. The sum over i ≤ j and d of

    (2 − δᵢⱼ) vᵢ vⱼ Kₖ(d) xᵢⱼ(d)

is nonnegative. Indeed, sum vᵢ exp(2π i k·s/8) over occupied sites s of all species, using their respective weights. Expand its squared modulus and average over signed coordinate permutations of the frequency. Averaging the frequency against a fixed displacement equals averaging the displacement against a fixed frequency. The inequality holds for every individual placement, including asymmetric ones.

## A strict separation test

Let z mark the species/class entries with count zero in the known placement. Decrease each marked coefficient by 0.001 eV. This rewards alternative placements. Denote each Fourier row above by F. The supplied multipliers μ for the six count equalities are unrestricted and the 92 multipliers u for Fourier rows are nonnegative. Write

    r = c − 0.001 z − μ (repeated across classes) − Σ u F.

For any feasible placement the penalized energy is at least

    Σ μᵢⱼ NᵢNⱼ + Σ fixed rₗ xₗ + Σ free min(0,rₗ) capₗ.

This follows by dropping nonnegative terms and minimizing each remaining term separately. The [checker output](results/check.txt) bounds this expression from below within 0.000001 eV of the known energy. A placement using even one marked class pays back at least 0.001 eV because the counts are integers. The checker directly requires a separation greater than 0.0009 eV after this adjustment.

## Why the remaining support fixes all sites

Translate one Sr to the origin. The only permitted Sr–Sr classes on the known support have all coordinates in {0,4}. Exactly eight sites exist, so all are filled. The only Sr–Ti class is (2,2,2), giving exactly eight Ti sites. Sr–O classes (0,2,2) and (2,2,4), including permutations and signs, give precisely the 24 O sites described above. Thus every placement avoiding marked entries is a translate of the known one. There are 64 such distinct translates with indistinguishable same-species atoms.

## Numerical enclosure and checks

The verifier uses 144-bit Arb balls. It reads decimal multipliers directly, builds the energy kernels independently of the search and uses lower endpoints for free-variable contributions. A multiplier list is acceptable only if the inequality passes. Numerical convergence of the search is unnecessary for verification.

For Ewald splitting α = 3.2/L, both direct and reciprocal sums include all vectors of maximum norm through 10. For shell m ≥ 11 there are 24m²+2 vectors. Using erfc(x) ≤ exp(−x²) for x ≥ 0, each omitted direct term is bounded by exp(−10.24(m−½)²)/(L(m−½)). Each omitted reciprocal term is bounded by exp(−π²m²/10.24)/(πLm²). Both are below exp(−0.9m²). The combined majorant 52m² exp(−0.9m²) starts below 4 × 10⁻⁴⁴ and decreases by a factor less than ½ per shell. A ±10⁻³⁸ enclosure per Coulomb kernel therefore covers the tail. All nonzero Buckingham contributions lie inside the cube. Integer comparisons implement the 10 Å cutoff and minimum separations.

The result covers the specified real-arithmetic potential. It makes no claim for other cell sizes, relaxed continuous positions, different force fields or real material stability. External proof and convention review remain outstanding.
