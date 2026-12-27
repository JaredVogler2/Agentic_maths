# Periodic defect bounds and local stability in a rigid-ion model of strontium titanate

**Working manuscript · 27 December 2026**  
[Research log](README.md) · [Literature and search record](SOURCES.md) · [Evidence archive](../records/README.md)

## Abstract

We study a fixed neutral model of SrTiO₃ with charges +2, +4 and −2 and a truncated Buckingham interaction. Three questions arise when removing restrictions from a periodic grid optimization. Can one certify a discrete optimum without imposing point symmetry? Can a defect bound hold independently of the period? Can continuous displacements lower the energy locally? We present finite grid certificates for two through six primitive repeats per side. With oxygen fixed, the energy cost exceeds 0.56 eV per cation outside its prescribed sublattice for every commensurate period on the same grid. For exchanges alone the cost exceeds 31.7499 eV per exchanged pair. In a separate continuous calculation, the Hessian at the reference is positive modulo translation for cubic repeats through 24. The three conclusions have different domains. A global minimum for arbitrary oxygen and cation placements at unbounded periods remains open.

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

## 3. Finite global minima with all species free on the grid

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

## 4. A defect estimate independent of the period

**Result 2.** Fix the reference oxygen array. In any finite-index period lattice Γ contained in aℤ³, allow all stoichiometric cation placements on permitted grid sites. If m > 0 cations lie outside their respective reference sublattices, the cell energy increases by more than 0.56 m eV. If the cation site set is unchanged and k > 0 Sr/Ti pairs are exchanged, the increase exceeds 31.7499 k eV.

**Proof outline.** Expand the energy about the reference in the signed neutral increment δ. Its linear electrostatic part depends on the primitive potential, even for an oblique supercell. All Buckingham changes are linear in the changes of cation occupancy since oxygen is fixed. The remaining quadratic Coulomb energy has a nonnegative reciprocal sum. Bound its attractions by filling all possible negative sites, keeping the self correction. For a pure exchange the linear coefficient exceeds 65.170099 eV per pair and the quadratic loss is less than 33.420184 eV. An independent shell estimate also gives a weaker positive gap. See [exchange proof](ANTISITES.md).

For general cation motion the first estimate gives a negative coefficient near −0.53844 eV for Sr one grid step from its normal site. Assign each such Sr to its nearest normal Sr site. Several assigned Sr repel each other. With one assigned Sr, an occupied center removes a presumed attraction. A vacant center instead supplies a choice between repulsion and overestimated attraction at four neighboring Ti sites. These disjoint corrections recover at least 1.10 eV per problematic Sr. The smallest corrected coefficient exceeds 0.56154 eV. The [complete proof](CATIONS.md) includes the image counting and [outward bounds](results/cations.txt). The argument relies on fixing the oxygen array throughout.

## 5. Continuous local stability

**Result 3.** At fixed cell vectors and any cubic repeat d from 1 to 24, all nontranslational Hessian eigenvalues at the reference exceed 0.01 eV/Å² in Cartesian coordinates. This permits independent infinitesimal motion of every ion, including oxygen. It also covers any displacement periodic with an intermediate lattice between daℤ³ and aℤ³.

**Method.** Inversion forces stationarity. Fourier transformation reduces the Hessian to 15 × 15 blocks. Integer interval arithmetic, Gaussian tail bounds and strict Schur pivots certify 2,736 frequency representatives after symmetry reduction. The translation kernel is removed only at zero frequency. See the [derivation](HESSIAN.md) and [class census](results/hessian.csv). A separate supercell calculation agrees on three oxygen directions. Positivity gives a strict local minimum modulo translation. The computation gives no period-independent acoustic gap.

## 6. Interpretation and tests still needed

These results separate the effects of finite cell size, fixed oxygen and continuous local motion. None implies a global continuum optimum. In particular, the local result admits neither strain nor large displacements. [First-principles studies of cubic instabilities](https://scispace.com/papers/a-first-principles-investigation-into-the-ferroelectric-and-161l43fjpa?utm_source=chatgpt&utm_medium=tool) and [assessments of potential transferability](https://scispace.com/papers/interatomic-potentials-for-strontium-titanate-an-assessment-22l9z6hsa3?utm_source=chatgpt&utm_medium=tool) make it important to distinguish this rigid-ion calculation from experimental phase stability. The most useful next checks are an independent implementation of the defect accounting and Hessian, control of long-wavelength modes as q tends to zero, and a lower bound permitting oxygen defects at arbitrary periods.

## Reproducibility and disclosures

Reproduction commands and input data accompany each linked proof. The additional BigInt calculations were run in V8 using the archived inputs. The Node entry points support replay on a clean machine. The [search log](SOURCES.md) describes the limits of the prior-art screen. This is an AI-assisted research draft. Human authorship, external review, code licensing, priority and venue-specific disclosures remain to be resolved before submission.
