# Crystal grid optimization

[All problems](../README.md) · [Progress log](#progress-log) · [Sources](SOURCES.md) · [Parent project PS-L081](../../publication_scout/opportunities/PS-L081_certified-crystal-structure-prediction/README.md)

**Solid-state chemistry** · External review draft · 28 December 2026

## Research question

Can the lowest energy for SrTiO₃ with eight formula units on an 8³ grid be certified without an imposed space-group symmetry? This would give a trustworthy target for approximate crystal search.

[Read the 11-page manuscript](crystal.pdf) · [Review questions and replay guide](external/START.md) · [Fillable report](external/REPORT.pdf) · [Build a standalone packet](../records/EXTERNAL.md)

**Current result.** The [full-cube argument](GLOBAL.md) gives a proposed computer-assisted proof that the reference is the unique grid minimum up to translation **at every commensurate period**, even with all species mobile and oblique cells. Every nontranslate costs **more than 0.00495 eV per period cell**. The earlier finite, [three-plane](PLANES.md) and [line](TUBES.md) results give larger bounds on their respective domains. The [sharp exchange result](SHARP_EXCHANGE.md) remains separate. A [local correction of limited range and size](ROBUSTNESS.md) preserves more than three quarters of the gap.

## Next test

Obtain external proof review of the Ewald normalization, integer local count, primitive-mode corrections, interpolation bounds and corner positivity test. Obtain an independent implementation of the entire interval comparison. Determine how much the parameters can vary, and seek the sharp gap. A global result for continuous positions or variable cells remains open.

## Progress log

### 2026-12-28 UTC · External review packet and stability bound

The [focused paper](crystal.pdf) and [TeX source](crystal.tex) give the argument for the discrete all-period model. The [earlier manuscript](MANUSCRIPT.md) includes separate continuous and restricted results. The packet includes the tables, replay code, expected output, reviewer questions and a blank report. A clean extraction rebuilt the PDF byte for byte and passed [the full replay](external/replay.sh). No invitation was sent.

- **New result.** For the same local energy function at every site with radius at most 16 grid steps in maximum norm and range width at most 10⁻¹⁰ eV, the advantage over every nontranslate exceeds **0.0037125 eV per period cell**. A [block count](ROBUSTNESS.md) controls the number of changed local terms independently of the period. The [finite checks](results/blocks.txt) identify all possible oxygen maxima. This is a mathematical tolerance in a fixed model.
- **Independent checks.** A [direct interval sum and rational inverse](scripts/primitive.py) now supply both sets of primitive corrections. [All 33 per table](results/primitive.txt) overlap the older axial computation. Both frequency checks still pass, including [581 terminal subtiles](results/global.txt). A separate C++ build with undefined-behavior checks and the [numerical Ewald audit](results/field_audit.txt) also passed. The implementations share inputs and proof assumptions.
- **Open.** [Earlier work](SOURCES.md) requires full-text comparison. The sharp gap, practical tolerances on fitted parameters and global continuous optimization remain unknown.

### 2026-12-28 UTC · All three periods unrestricted

The [new proof](GLOBAL.md) uses a [15-site inequality](scripts/cluster_audit.py) that holds on 1,049,088 local patterns and a [frequency comparison](results/global.json) covering the entire reciprocal cube. The [interval and integer replay](results/global.txt) passed all 20 tiles with 581 terminal subtiles. The [manuscript](MANUSCRIPT.md#the-full-reciprocal-cube) states the uniform bound and the stronger estimate in terms of failed repetitions. These concern the specified rigid-ion grid, with no inference about experimental phase stability.

An initial comparison failed near (0,0.481π,0.481π). The revised weights passed that test and the full interval proof. A [separate numerical calculation](results/field_audit.txt) checked all nonzero mode representatives of a 96³ cell and 4,100 further frequencies. These are internal checks. [Reproduction commands](GLOBAL.md#5-reproduction-and-independent-tests) include the optional search and a solver-free proof check. External confirmation and priority assessment remain open.

### 2026-12-28 UTC · One eight-step period and bounds on all other modes

The [new proof](SLABS.md) uses a count of titanium neighbors around each oxygen. The same weights now cover every frequency in the two earlier domains and all frequencies with at least one coordinate in (π/4)ℤ. The [interval calculation](results/slabs.txt) passed 105 initial tiles on five planes with 777 terminal subtiles. The [manuscript](MANUSCRIPT.md) gives the resulting gap for arbitrary placements on 8 × 4m × 4n grids.

At arbitrary periods a [three-dimensional interval calculation](results/leakage.txt) raises the necessary lower bound on a competitor’s Fourier power outside the original three planes by a factor of 92.5. It also gives a separate necessary bound outside the five planes. A [second numerical implementation](results/slabs_check.txt) checked 12,478 nonzero frequencies across two cells. The new comparison has a negative direction at (2π/5,2π/5,2π/5), so its positive semidefinite test does not cover all frequencies. No competing placement follows from this failure. These results await external review.

### 2026-12-28 UTC · Unrestricted placements with two unbounded periods

The [new proof](PLANES.md) permits all three species to move together in cells with one four-step period and two independent, arbitrarily long periods. With general periods, it also applies when every occupation indicator has vanishing third mixed difference for four-step shifts. The [manuscript](MANUSCRIPT.md) gives the bounds in terms of failed repetitions. At every period, a competing nontranslate would need a [minimum amount of Fourier power outside the three planes](PLANES.md#4-an-obstruction-at-arbitrary-periods). No symmetry of an assignment within its cell is assumed.

The [interval checker](scripts/verify_planes.py) applies the [weights](results/planes.json) to three continuous frequency planes, removes the Coulomb pole from each leading minor and checks the zeros using second derivatives. The [replay](results/planes.txt) passed 63 tiles with 582 terminal subtiles. A [separate numerical Ewald check](results/planes_check.txt) tested 1,682 frequencies on the planes. A second grid test covered every nonzero frequency of a 4 × 20 × 28 cell. The smallest eigenvalue at its 2,176 nonprimitive frequencies exceeded 0.003 eV. The interval calculation also shows that these weights fail at (π/4,π/4,3π/4), a frequency covered by the older line certificate. This limits the comparison and gives no competing placement. These calculations need external review.

### 2026-12-28 · Unrestricted placements with one unbounded period

The [proof](TUBES.md) allows Sr, Ti and oxygen to move together on the grid. For cells with two transverse periods of eight steps, it bounds the energy by counting broken four-step repetitions. The [interval replay](results/tubes.txt) checks all axial wavelengths on 15 lines using 67 Bernstein intervals. The [separate Ewald comparison](results/tubes_check.txt) tests 494 frequencies. The [manuscript](MANUSCRIPT.md) now includes the cell gap and a necessary condition on the occupation patterns of any lower-energy competitor at a general period.

The [weights](results/tubes.json) and [checker](scripts/verify_tubes.py) are independent of the axial length. A [second numerical implementation](results/ewald2.txt) checked 974 frequencies and found a negative diagonal outside the tested lines. The same weights do not extend directly to arbitrary periods. These internal calculations still need external mathematical and physical review.

### 2026-12-27 · The sharp cost of fixed-site Sr/Ti exchange

The [new proof](SHARP_EXCHANGE.md) proposes that reversing the entire cation array gives the lowest cost **per pair** among all nonempty exchanges, for any commensurate period. A partial reversal costs extra, by more than 0.09 eV for each nearest cation edge crossing between reversed and unchanged sites. The reference itself still minimizes energy. The earlier proof only guaranteed more than 31.7499 eV per pair.

The [interval calculation](results/sharp_exchange.txt) bounds the coefficient to a width of 10⁻¹² eV within the prescribed model. The [direct Ewald checks](results/exchange_cells.txt) cover 25,740 assignments across two period shapes. A [second calculation](results/exchange_cube.csv) checked all nonempty cubic cases using charge increments. Internal review examined the Gaussian minimum, the Ewald normalization and equality. [The manuscript](MANUSCRIPT.md) retains the separate all-period local stability result. Global stability with both species and oxygen free and the physical validity of this idealized interaction model remain separate questions.

See the [updated literature search](SOURCES.md) and [evidence record](../records/README.md). These are internal results awaiting external review.

### 2026-12-27 · From finite wavelengths to all periods and joint defects

The [revised manuscript](MANUSCRIPT.md) extends the continuous result to any fixed commensurate cell with all species mobile. The [all-wave proof](ALL_WAVES.md) bounds the Hessian by the squared maximum wave coordinate, using 34 interpolation boxes and a Taylor estimate at zero. All 4,250 control matrices passed. No uniform positive acoustic gap is asserted.

With the cations fixed, the [oxygen bound](OXYGEN.md) exceeds 0.67 eV per displaced oxygen on the grid. For [simultaneous changes](MIXED.md) the proposed bound exceeds 3.8 eV per Sr/Ti exchange pair plus 0.67 eV per one-step oxygen shift. These last two coefficients may be used jointly only under the hypotheses of the mixed proof. Separate primitive-cell sums checked [476 oxygen placements](results/oxygen_primitive.csv) and [65 mixed cases](results/mixed_primitive.csv). See the [literature screen](SOURCES.md) for remaining priority questions.

### 2026-12-27 · Cross-checking the cation energies

A [separate field calculation](CATIONS.md#separate-field-check--27-december-2026) reproduced all 12 reported energy coefficients and exchange values inside their integer intervals. This tests the numerical fields. It shares the analytic defect and contact counts.

### 2026-12-27 · Cation defects at any period and continuous local stability

The [first manuscript draft](MANUSCRIPT.md) separates three domains. A [third arithmetic implementation](FIXED_POINT.md) reproduced all five unrestricted grid bounds. With oxygen fixed, [cation rearrangements](CATIONS.md) cost more than 0.56 eV per misplaced cation at any commensurate period, rising to [31.7499 eV per exchanged pair](ANTISITES.md) for pure swaps. The [continuous Hessian calculation](HESSIAN.md) passed 2,736 wave classes for cubic repeats 1–24, including motion of all oxygen ions. A [separate supercell calculation](BRIDGE.md) corroborated three directional curvatures. See the [literature comparison](SOURCES.md). These are internal checks of a fixed model. No experimental validation or priority claim is made.

### 2026-12-27 · Closing the larger grids and extending to 1,080 ions

The [five-grid proof](GRID_SERIES.md) combines a [65,994-neighborhood packing check](LOCAL_PACKING.md) with a [four-step periodicity bound](PERIOD.md). Guaranteed energy separations per cell now exceed 0.69625, 0.20714, 0.13502, 0.06751 and 0.03388 eV in increasing order of grid size. The [alternate interval calculation](results/alternate.txt) confirmed every bound using different summation parameters and explicit reference coordinates. The earlier unresolved 12³ and 16³ brackets are closed under this model. Arbitrary periods and continuous placements remain open.

### 2026-12-27 · Independent energy calculation and a stronger separation

The [audit and run instructions](AUDIT.md) give a candidate global minimum for the original 512-site grid with an energy gap **above 0.35902 eV** to every nontranslate. A [new counting argument](GAP.md) forces at least 30 pair counts outside the reference support. A local oxygen packing bound and new [interval check](results/verified2.txt) improve the separation. [Twelve direct numerical tests](results/direct_energy.txt) also reproduced the energy of the original placement. No error in the original grid certificate emerged.

We extended the model at fixed spacing to 1,728 and 4,096 sites. The recorded bounds limit any improvement over the repeated reference to less than **1.797 eV** and **8.866 eV** per cell respectively. Neither larger cell is settled. The model assumptions, proof and novelty still need external review.

### 2026-12-27 · Certificate for the discrete P1 minimum

The known arrangement now has a **computer-assisted optimality argument for the specified grid**. The candidate energy is approximately **−1267.357329666755 eV**. A [standalone interval checker](scripts/verify_grid.py) bounds every placement using a pair class absent from this arrangement at least **0.0009 eV higher**. The remaining pair classes force the known arrangement up to translation. See the [argument, parameters and tail bounds](PROOF.md) and [checker output](results/check.txt).

We grouped ordered pair counts by species and displacement into 210 variables, without requiring a symmetric placement. Nonnegative squared Fourier amplitudes supply valid inequalities. A [numerical search](scripts/pair_relaxation.py) rewarded departures from the candidate support, then iteratively cut away solutions violating positivity. The [search trace](results/pair_relaxation.txt) records convergence. The checker uses only the [92 retained multipliers and equality weights](results/dual.json). It recomputes the energy from the model constants with interval arithmetic and checks a strict separation. The solver's floating-point status is unnecessary.

This is a candidate proof pending independent mathematical and physical review. It concerns the periodic decimal-parameter Ewald model with the specified Buckingham cutoff and exclusion convention. Continuous positions, cell relaxation and other parameter sets remain outside the result.

#### Reproduce

Use Python 3.12 with python-flint 0.9.0 and assertions enabled. The verification requires no solver or downloads after installation.

```bash
python3 scripts/verify_grid.py results/dual.json
```

To repeat the optional numerical search with NumPy 2.3.5 and SciPy 1.17.0, run from this folder in the full repository. Different LP bases may give different multipliers. Verify any regenerated file with the standalone checker.

```bash
set -eu
d=$(mktemp -d)
w=../../publication_scout/opportunities/PS-L081_certified-crystal-structure-prediction/work
OPENBLAS_NUM_THREADS=1 python3 scripts/pair_relaxation.py "$w/A1_exhaustive_P1_g4" "$w/A3_highs_orbit_ip/result_SrTiO3_2_G195_g8.json" "$d/dual.json"
python3 scripts/verify_grid.py "$d/dual.json"
```

### 2026-12-27 · Initial review

[PS-L081](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L081_certified-crystal-structure-prediction/STATUS.md) reproduced symmetric cases. In P1 the 40 atoms can occupy 512 candidate sites. The P23 solution at −1267.3573 eV gives a feasible upper bound only. Check [Gusev et al.](https://doi.org/10.1038/s41586-023-06071-y), [the implementation](https://github.com/lrcfmd/ipcsp) and [the neural optimization study](https://scispace.com/papers/crystal-structure-prediction-using-graph-neural-l0469xw4wsr5?utm_source=chatgpt&utm_medium=tool) for identical energy conventions. The missing object is a certificate on this exact instance.
