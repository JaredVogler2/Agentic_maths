# Grid optimality at every period and local stability in a rigid-ion model of strontium titanate

> The [focused external review draft](crystal.pdf) covers the all-period grid result and its [local perturbation bound](ROBUSTNESS.md). The broader working notes below include separate calculations.

**Working manuscript · 28 December 2026**
[Research log](README.md) · [Literature and search record](SOURCES.md) · [Evidence archive](../records/README.md)

## Abstract

We study a fixed neutral model of SrTiO₃ with charges +2, +4 and −2 and a truncated Buckingham interaction. Three questions arise when removing restrictions from a periodic grid optimization. Can one certify a discrete optimum without imposing point symmetry? Can a defect bound hold independently of the period? Can continuous displacements lower the energy locally? We give a computer-assisted proof of uniqueness up to translation on the specified grid at every commensurate period. All species can move simultaneously. Every nontranslate costs more than 0.00495 eV per period cell. A local inequality on 15 sites and a determinant estimate over the whole reciprocal cube remove the need for a short axis. The bounds improve to 0.115 eV for 4 × 4m × 4n and 0.043 eV for 8 × 8 × 4r with r ≥ 2. With oxygen fixed, the energy cost exceeds 0.56 eV per cation outside its prescribed sublattice for every commensurate period on the same grid. For exchanges alone we identify a sharp minimum cost per exchanged pair of approximately 35.110125 eV, achieved by complete reversal. With cations fixed instead, the lower bound is 0.67 eV per displaced oxygen. A joint estimate covers exchanges with one-step oxygen motion. In a separate continuous calculation, we prove a quadratic lower bound on the Hessian across the entire reciprocal cell, giving local stability modulo translation at every commensurate period. The global result applies to the fixed grid. Global minimization at continuous positions remains open.

## 1. Motivation

A candidate configuration provides an upper bound in crystal structure prediction. To interpret a low energy one also needs to know which competitors were excluded. [Gusev et al.](https://doi.org/10.1038/s41586-023-06071-y) develop discrete optimization for crystal structure prediction. [Gerolymatos et al.](https://arxiv.org/abs/2604.23921) examine graph-based optimization. The [benchmark comparison](../../publication_scout/opportunities/PS-L081_certified-crystal-structure-prediction/deep_dive.md) documents differences involving a 300 eV penalty and Buckingham self-image counting. We specify our convention explicitly and make no claim of a direct improvement in those reported numerical objectives.

Charge ordering results such as [Bétermin and Knüpfer](https://scispace.com/papers/on-born-s-conjecture-about-optimal-distribution-of-charges-26t87ts0nq?utm_source=chatgpt&utm_medium=tool) motivate a second question about size-independent guarantees. Here ions may leave their prescribed sublattices. Comparing the reference with a signed charge increment yields a useful estimate even when no small period is available for exhaustive computation.

## 2. Model

The primitive side a is 3.9 Å. In grid steps of h = a/4, Sr fills 000, Ti fills 222 and O fills 022, 202 and 220, modulo four. A cell of index b in aℤ³ contains b Sr, b Ti and 3b O. Grid placements are injective. We sum one half of all ordered periodic pairs, retaining self images and omitting zero self separation. Electrostatics uses conducting neutral Ewald summation with K = 14.399645351950543 eV Å and zero reciprocal mode omitted. Add A exp(−R/ρ) − C/R⁶ for R ≤ 10 Å for the following pairs only. Shorter distances than the final column are forbidden. The parameters are treated as exact decimals.

| Pair | A (eV) | ρ (Å) | C (eV Å⁶) | Minimum (Å) |
|---|---:|---:|---:|---:|
| O–O | 1388.77 | 0.36262 | 175 | 2.025 |
| O–Sr | 1952.39 | 0.33685 | 19.22 | 1.8975 |
| O–Ti | 4590.7279 | 0.261 | 0 | 1.3275 |

All energies below are differences from the reference in the same cell. The [model derivation](PROOF.md) and [convention audit](AUDIT.md) form part of this draft.

## 3. Global minima with all species free on the grid

**Result 1.** In a cubic cell of d primitive repeats per side, for each d in the table, every feasible grid placement outside the translation orbit has an energy gap strictly above the stated bound. Identical ions are interchangeable.

| d | Grid side | Ions | Gap per cell (eV) |
|---:|---:|---:|---:|
| 2 | 8 | 40 | 0.69625 |
| 3 | 12 | 135 | 0.20714 |
| 4 | 16 | 320 | 0.13502 |
| 5 | 20 | 625 | 0.06751 |
| 6 | 24 | 1,080 | 0.03388 |

**Method.** Count pairs by species and displacement. For each frequency the matrix of Fourier correlations is positive semidefinite, because before averaging it is an outer product of species amplitudes. Averaging preserves this constraint without requiring the placement itself to have symmetry. The [oxygen packing bound](LOCAL_PACKING.md) and [periodicity argument](PERIOD.md) give additional necessary inequalities. The [finite certificate](GRID_SERIES.md) combines the inequalities with stored multipliers and encloses the residual energy coefficients. The numbers are guaranteed lower bounds and need not be the smallest attainable excitation energies.

A [separate integer checker](FIXED_POINT.md) reproduces the five bounds without the optimizer or Arb and rejects three corrupted controls. It shares the mathematical relaxation and multiplier files with the first two checks. The [displacement estimate](BRIDGE.md) extends half the separation to very small neighborhoods of nonreference grid points, with radii ranging from 2.78 × 10⁻⁷ to 1.81 × 10⁻¹¹ Å. These neighborhoods do not cover the continuous search domain.

### Unbounded length with simultaneous grid defects

**Result 1a.** On every rectangular 8 × 8 × 4r grid with r ≥ 2 the gap to each nontranslate exceeds 0.043 eV per cell. All species may move simultaneously. More generally suppose the period lattice in grid units lies in 4ℤ³ and contains 8e₁ and 8e₂. Count D failed same-species shifts by four along the six signed axes, with multiplicity. The gap exceeds (0.043/12)D eV for D > 0. If D = 0, any nontranslate costs more than 0.05 b eV.

The [proof and interval tests](TUBES.md) reduce the Fourier symbol to 15 continuous lines. Along each line the Coulomb multiplier is a sum of simple rational functions of the cosine of the axial angle, up to an additive constant. A lower polynomial for the regular part preserves every reference value. Solving 33 linear equations exactly in the definition of the weights forces the required kernels and double zeros. Bernstein coefficients certify the resulting leading minors. A [separate Ewald calculation](results/tubes_check.txt) compares 494 points at a different splitting parameter.

At general periods the same bounds hold for a placement whose species indicators all have vanishing mixed second differences for eight-step shifts in each pair of distinct axes. Each occupied Fourier mode then lies on one of the tested lines up to permutation. This yields a necessary condition for a competing placement even when all three axial periods grow.

### Two independently unbounded periods

**Result 1b.** On every rectangular 4 × 4m × 4n grid with m,n ≥ 2 the gap to each nontranslate exceeds 0.115 eV per cell. More generally write Sⱼ for a four-step shift along axis j. For any commensurate period, suppose each species indicator u satisfies

    (S₁ − I)(S₂ − I)(S₃ − I)u = 0.

Then the gap exceeds (0.173/12)D eV when D > 0 and 0.077 b eV for every nontranslate when D = 0. This includes unrestricted placements for any period lattice containing one of the primitive axis translations.

The [three-plane proof](PLANES.md) uses new short-range weights. Each occupied Fourier mode has at least one coordinate in (π/2)ℤ, so two angles remain free. Multiplying each leading minor by the squared wave number clears the central rank-one Coulomb pole. Tensor Chebyshev interpolation bounds the minors and the errors in their second derivatives. At a primitive corner the exact determinant and gradient vanish, allowing a quadratic error bound that preserves the zero. Bernstein tests on [63 tiles](results/planes.txt) establish the required signs. A [separate Ewald sum](results/planes_check.txt) tests 1,682 frequencies.

Results 1a and 1b use different comparison matrices. In particular the three-plane residual has a negative Ti–Ti diagonal at (π/4,π/4,3π/4), which lies on a certified line of Result 1a.

### One eight-step period and a test at arbitrary periods

**Result 1c.** On every 8 × 4m × 4n grid with m,n ≥ 2 the gap to each nontranslate exceeds 0.00368 eV per cell. This includes simultaneous changes of all species. More generally, at any commensurate period, suppose each indicator u satisfies

    (S₁² − I)(S₂² − I)(S₃² − I)u = 0.

Then the gap exceeds (0.00368/12)D eV for D > 0 and 0.08 b eV for each nontranslate when D = 0. This applies whenever the cell has an eight-step period along at least one axis. Each occupied frequency needs only one coordinate in (π/4)ℤ. The hypothesis therefore covers both earlier frequency domains with one set of weights.

The [additional inequality](SLABS.md#2-a-second-packing-inequality) counts titanium neighbors of an oxygen at axial offsets of type 002 and corner offsets of type 222. Bounds on common oxygen centers charge the excess to three types of Ti pairs. Combining this with the preceding packing bound gives a comparison that passes [five continuous frequency planes](results/slabs.txt), indexed by iπ/4 for i = 0,…,4. A [separate Ewald sum](results/slabs_check.txt) checks all nonzero frequencies in 8 × 20 × 28 and 20 × 20 × 20 cells.

For k = 4,8 write Pₖ for the sum of squared unnormalized species amplitudes over modes with all three coordinates outside (2π/k)ℤ, divided by the number of grid sites. The [three-dimensional proof](SLABS.md#4-controlling-the-remaining-frequencies) bounds the two residual matrices from below over the full reciprocal cube. At **any** commensurate period a nontranslate with energy no higher than the reference must satisfy both P₈ > (0.00368/6) D and P₄ > (0.173/60) D. This raises the [earlier bound on P₄](PLANES.md#4-an-obstruction-at-arbitrary-periods) by a factor of 92.5. The five-plane residual has a negative direction at (2π/5,2π/5,2π/5), so the comparison alone cannot prove positivity for all frequencies.

### The full reciprocal cube

**Result 1d.** For every period lattice Γ of finite index b in 4ℤ³ in grid steps and every feasible simultaneous placement of the three species, the reference is the unique minimizer up to translation. The gap for every nontranslate exceeds **0.00495 eV per cell**. More precisely it exceeds (0.00495/12) D eV for D > 0, and 0.01 b eV for a nontranslate with D = 0. This uniform bound applies to oblique cells as well as rectangular ones. It concerns total energy in a cell. The excess energy per formula unit need not have a positive lower bound independent of b.

The [proof](GLOBAL.md) adds a 15-site inequality verified on 1,049,088 occupancy patterns. The comparison uses displacements up to maximum coordinate seven. With M the difference between the exact model symbol and the comparison, we certify positivity of ‖q‖² det M away from its prescribed zeros on 20 angular tiles. Once one interior point in each tile has positive definite M, continuity of the eigenvalues and connectedness away from the zeros suffice. Exact equations preserve the primitive kernels, while second-derivative error bounds permit positivity checks arbitrarily close to them. The [interval and integer checks](results/global.txt) cover 581 terminal subtiles. An [alternative Ewald sum](results/field_audit.txt) checks the result numerically on the 96³ period and additional frequencies.

If no axis is invariant under a four-step shift then D ≥ 12 by counting partial cycles along each axis. Otherwise the stronger bound of Result 1b handles D > 0. The [replication argument](GLOBAL.md#other-periods-at-the-same-density) also rules out lower energies per formula unit on incompatible grid periods at the same stoichiometry and density.

## 4. A defect estimate independent of the period

**Result 2.** Fix the reference oxygen array. In any finite-index period lattice Γ contained in aℤ³, allow all stoichiometric cation placements on permitted grid sites. If m > 0 cations lie outside their respective reference sublattices, the cell energy increases by more than 0.56 m eV. If the cation site set is unchanged and k > 0 Sr/Ti pairs are exchanged, the increase is at least C k + D B eV, where C ≈ 35.110124948, D > 0.09 and B counts nearest cation edges crossing between changed and unchanged sites, with periodic multiplicity.

**Proof outline.** Expand the energy about the reference in the signed neutral increment δ. Its linear electrostatic part depends on the primitive potential, even for an oblique supercell. All Buckingham changes are linear in the changes of cation occupancy since oxygen is fixed. The remaining quadratic Coulomb energy has a nonnegative reciprocal sum. Bound its attractions by filling all possible negative sites, keeping the self correction. For a pure exchange the linear coefficient exceeds 65.170099 eV per pair and the quadratic loss is less than 33.420184 eV. An independent shell estimate also gives a weaker positive gap. See the [first exchange proof](ANTISITES.md).

**Sharp exchange coefficient.** Subtract k times the full reversal cost per pair. The primitive fields cancel. The remaining difference is a positive integral of quadratic forms on the body-centered cubic cation lattice. For each Gaussian, the alternating mode minimizes the Fourier multiplier. At large Gaussian parameter the difference controls the number of crossing edges, so every partial reversal is strictly costlier per pair. The [proof and checks](SHARP_EXCHANGE.md) include the sign reduction in each coordinate, the translated lattice inequality and the conversion to the neutral Ewald convention. This fixes the sharp coefficient of k. Optimality of the boundary coefficient is open.

For general cation motion the first estimate gives a negative coefficient near −0.53844 eV for Sr one grid step from its normal site. Assign each such Sr to its nearest normal Sr site. Several assigned Sr repel each other. With one assigned Sr, an occupied center removes a presumed attraction. A vacant center instead supplies a choice between repulsion and overestimated attraction at four neighboring Ti sites. These disjoint corrections recover at least 1.10 eV per problematic Sr. The smallest corrected coefficient exceeds 0.56154 eV. The [complete proof](CATIONS.md) includes the image counting and [outward bounds](results/cations.txt). The argument relies on fixing the oxygen array throughout.

### Oxygen vacancies and displacements

**Result 3.** Keep the ideal Sr and Ti positions. Any feasible grid arrangement with m > 0 oxygen ions off their normal sites costs more than 0.67 m eV relative to the ideal reference, for any commensurate period. The [oxygen proof](OXYGEN.md) assigns the nearest interstitial type to its unique adjacent reference site. The exclusion distances make this map injective. The two remaining interstitial types are counted against the unassigned reference sites. To control oxygen–oxygen interactions we allocate the cost of each nearest pair to its endpoints and use overlapping eight-site cubes to bound the remaining attractions. The [independent primitive-cell calculation](results/oxygen_primitive.csv) evaluates all 476 placements of three oxygens directly.

The two bounds for fixed sublattices cannot be added. For instance, translating the entire reference by (2,2,2) grid steps exchanges the cation sites and moves every oxygen off its original orbit while leaving the energy unchanged.

### Joint changes

**Result 4.** Retain the cation site set, allow k exchanged pairs and allow m oxygen ions to move one grid step from their centers, subject to the exclusions. For k+m > 0 the energy cost exceeds 3.8 k + 0.67 m eV per cell. The [mixed-defect proof](MIXED.md) bounds the reciprocal energy of the combined increment at a common Ewald parameter. For the direct contribution it uses the unused part of each oxygen contact bound at most twice, each time with half weight. A local search around twelve neighboring oxygen sites visits 2,313,403 partial assignments. This establishes a joint estimate without assuming the constituent changes have independent energies.

## 5. Continuous local stability

**Finite comparison.** At fixed cell vectors and any cubic repeat d from 1 to 24, all nontranslational Hessian eigenvalues at the reference exceed 0.01 eV/Å² in Cartesian coordinates. This permits independent infinitesimal motion of every ion, including oxygen. It also covers any displacement periodic with an intermediate lattice between daℤ³ and aℤ³.

**Method.** Inversion forces stationarity. Fourier transformation reduces the Hessian to 15 × 15 blocks. Integer interval arithmetic, Gaussian tail bounds and strict Schur pivots certify 2,736 frequency representatives after symmetry reduction. The translation kernel is removed only at zero frequency. See the [derivation](HESSIAN.md) and [class census](results/hessian.csv). A separate supercell calculation agrees on three oxygen directions. Positivity gives a strict local minimum modulo translation. The computation gives no period-independent acoustic gap.

### Proof for unbounded periods

**Result 5.** For every nonzero wave vector q represented in [−1/2,1/2]³, in primitive reciprocal units, the unweighted Cartesian Hessian H(q) satisfies

    H(q) ≻ ‖q‖∞² I     in eV/Å².

At q = 0 the kernel consists precisely of translations. The reference is a strict local energy minimum modulo translations for every fixed commensurate period, including oblique cells.

**Argument.** Removing the positive semidefinite reciprocal term indexed by h = 0 yields a smooth lower matrix F. We bound derivatives of the analytic Ewald terms using complex disks that avoid the poles. On 34 boxes we control the interpolation error and verify 4,250 Bernstein coefficient matrices by integer interval elimination. This proves the inequality down to a maximum wave coordinate of 1/256. Evenness then permits a Taylor comparison along each ray between that endpoint and zero. The fourth-order error is smaller than the certified margin. The bound scales quadratically and allows acoustic eigenvalues to approach zero.

The [detailed proof and checker](ALL_WAVES.md) extend the earlier finite calculation. The result concerns the model at prescribed lattice vectors. [Prior work on multilattice defects](https://scispace.com/papers/regularity-and-locality-of-point-defects-in-multilattices-1wtc51vux5?utm_source=chatgpt&utm_medium=tool) illustrates the role of a phonon stability assumption. [Lattice and continuum stability criteria](https://scispace.com/papers/stability-of-crystalline-solids-i-continuum-and-atomic-255829fr25?utm_source=chatgpt&utm_medium=tool) have different scopes.

## 6. Interpretation and tests still needed

These results separate the effects of finite cell size, fixed oxygen and continuous local motion. None implies a global continuum optimum. In particular, the local result admits neither strain nor large displacements. [First-principles studies of cubic instabilities](https://scispace.com/papers/a-first-principles-investigation-into-the-ferroelectric-and-161l43fjpa?utm_source=chatgpt&utm_medium=tool) and [assessments of potential transferability](https://scispace.com/papers/interatomic-potentials-for-strontium-titanate-an-assessment-22l9z6hsa3?utm_source=chatgpt&utm_medium=tool) make it important to distinguish this rigid-ion calculation from experimental phase stability. The most useful next checks are external reimplementations of the local counting, determinant interpolation and exact kernel corrections. The sharp discrete gap, robustness to the parameters and behavior under large continuous displacements remain open.

## Reproducibility and disclosures

Reproduction commands and input data accompany each linked proof. The additional BigInt calculations were run in V8 using the archived inputs. The Node entry points support replay on a clean machine. The [search log](SOURCES.md) describes the limits of the prior-art screen. This is an AI-assisted research draft. Human authorship, external review, code licensing, priority and venue-specific disclosures remain to be resolved before submission.
