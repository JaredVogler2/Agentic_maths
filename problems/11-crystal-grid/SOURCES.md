# Sources for Crystal grid optimization

[Problem](README.md) · [Screening method](../../publication_scout/scouts/2026-12-27-cross-disciplinary/SOURCES.md)

## Research and data links

- [PS-L081](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L081_certified-crystal-structure-prediction/STATUS.md)
- [Gusev et al.](https://doi.org/10.1038/s41586-023-06071-y)
- [the implementation](https://github.com/lrcfmd/ipcsp)
- [the neural optimization study](https://scispace.com/papers/crystal-structure-prediction-using-graph-neural-l0469xw4wsr5?utm_source=chatgpt&utm_medium=tool)

## Literature search

SciSpace, 27 December 2026. Each query returned 20 records. Screening used titles and selected abstract excerpts. Publication status and priority need confirmation.

- Has the P1 SrTiO3 Z=8 g=8 discrete grid lattice allocation problem been solved with global optimality certificates for crystal structure prediction?
- Have open-source exact methods for Gusev crystal lattice allocation solved the SrTiO3 P1 instance from the graph neural combinatorial optimization benchmark?

### Selected records

- [Crystal structure prediction using graph neural combinatorial optimization](https://scispace.com/papers/crystal-structure-prediction-using-graph-neural-l0469xw4wsr5?utm_source=chatgpt&utm_medium=tool) — 2026 · Stavros Gerolymatos, John Kyle Brubaker, Martin J. A. Schuetz · Journal Article

## Prior-art update · 27 December 2026

The [earlier benchmark audit](../../publication_scout/opportunities/PS-L081_certified-crystal-structure-prediction/deep_dive.md) compared the [Gusev et al. framework](https://doi.org/10.1038/s41586-023-06071-y), the [ipcsp implementation](https://github.com/lrcfmd/ipcsp) and [Gerolymatos et al.](https://arxiv.org/abs/2604.23921). Its accounting of finite collision penalties and self images matters for comparisons. New SciSpace searches screened titles and selected abstracts, including these records.

- [On Born’s Conjecture about Optimal Distribution of Charges for an Infinite Ionic Crystal](https://scispace.com/papers/on-born-s-conjecture-about-optimal-distribution-of-charges-26t87ts0nq?utm_source=chatgpt&utm_medium=tool). Bétermin and Knüpfer study charge order on lattices. The present defect comparison uses a multispecies basis, fixed oxygen, variable cation occupancy and an additional short-range potential.
- [Defects and threshold displacement energies in SrTiO3 perovskite using atomistic computer simulations](https://scispace.com/papers/defects-and-threshold-displacement-energies-in-srtio3-eei6cg0ieq?utm_source=chatgpt&utm_medium=tool). Thomas et al. provide context on simulated defects. A bound on the energy of a whole class of periodic configurations has a different meaning from the threshold to displace a particular ion.
- [Interatomic potentials for strontium titanate: An assessment of their transferability and comparison with density functional theory](https://scispace.com/papers/interatomic-potentials-for-strontium-titanate-an-assessment-22l9z6hsa3?utm_source=chatgpt&utm_medium=tool). Benedek et al. assess transferability. A certificate cannot validate the parameters by itself.
- [A first-principles investigation into the ferroelectric and antiferrodistortive instabilities of cubic SrTiO3](https://scispace.com/papers/a-first-principles-investigation-into-the-ferroelectric-and-161l43fjpa?utm_source=chatgpt&utm_medium=tool). Xie et al. study cubic instabilities by first-principles calculations. The sign of a model curvature depends on its force field and lattice constant.

Queries used in this follow-up

- Which papers study optimization certificates with pair correlations, semidefinite constraints and Fourier transforms for crystal-structure prediction of ionic crystals by integer programming?
- Which works have modeled strontium titanate with a rigid ion Buckingham potential and Ewald interactions and reported ferroelectric or antiferrodistortive instabilities of cubic SrTiO3?
- Which papers prove optimality guarantees for crystal structure prediction of periodic ionic crystals on grids by Gusev and Gerolymatos?
- Are there rigorous lower bounds for all stoichiometric cation defects and interstitials in SrTiO3 using an Ewald lattice potential with frozen oxygen sites?

This screen did not identify an identical guarantee for the stated conventions. It cannot establish priority. Full-text comparison of close methods, checking subsequent versions and a separate patent search remain outstanding. No physical or patentability inference follows from the search.

## All-period stability screen · 27 December 2026

Additional SciSpace queries screened titles and selected abstracts for [ALL_WAVES.md](ALL_WAVES.md).

- Which papers prove phonon stability with a rigorous uniform bound for the entire Brillouin zone of a multilattice using interval arithmetic or interpolation?
- What are the mathematical results on phonon stability, atomistic stability constants and long-range Coulomb forces in ionic crystals and multilattices?
- Which papers use Bernstein polynomials or certified interpolation to bound eigenvalues of a Bloch dynamical matrix for phonon stability or band gaps in a crystal?

- [Olson and Ortner on multilattice defects](https://scispace.com/papers/regularity-and-locality-of-point-defects-in-multilattices-1wtc51vux5?utm_source=chatgpt&utm_medium=tool) work under a phonon stability hypothesis. Our question concerns how to check stability for this particular Ewald model.
- [Davies and Mainville](https://scispace.com/papers/long-wavelength-normal-mode-vibrations-of-infinite-ionic-13bmgibaab?utm_source=chatgpt&utm_medium=tool) treat long wavelengths in ionic lattices. [Elliott, Triantafyllidis and Shaw](https://scispace.com/papers/stability-of-crystalline-solids-i-continuum-and-atomic-255829fr25?utm_source=chatgpt&utm_medium=tool) distinguish lattice and continuum criteria.
- [Hoang, Plum and Wieners](https://scispace.com/papers/a-computer-assisted-proof-for-photonic-band-gaps-wifuexf0nv?utm_source=chatgpt&utm_medium=tool) give a computer-assisted spectral argument in photonic crystals. [Lei et al.](https://scispace.com/papers/band-structure-analysis-of-phononic-crystals-based-on-the-323aezvrex?utm_source=chatgpt&utm_medium=tool) use Chebyshev methods for uncertain phononic crystals.
- [Liu on certified crystal dynamics](https://scispace.com/papers/differential-algebraic-framework-for-quantum-and-non-jyplh6q2dw9l?utm_source=chatgpt&utm_medium=tool) also surfaced in this search. Its methods, bibliographic status and possible overlap need full-text review.

The candidate contribution is the explicit long-wave bound for this ionic model combined with its reproducible certificate. The screen provides no evidence of priority or experimental validation.

## The sharp cost of fixed-site Sr/Ti exchange · 27 December 2026

This targeted SciSpace screen used titles and selected abstract excerpts. Each question returned 20 records with possible overlap. The search cannot establish priority. Full texts and later versions require comparison.

- For the translated FCC lattice D3, which works prove that octahedral deep holes minimize the Gaussian lattice theta sum for every Gaussian parameter, or that alternating charges on the BCC lattice minimize energy?
- Has the minimum of the translated Gaussian theta function been proved at octahedral holes of FCC, the A3 or D3 root lattice, for all parameters in the polarization problem of stable cold spots?
- What papers on CsCl structure, charge ordering, or Madelung potentials prove a minimum energy alternation theorem on a body-centered cubic lattice?

The [exchange proof](SHARP_EXCHANGE.md) uses a translated lattice minimum for every Gaussian scale and a quantitative estimate on the energy cost of boundaries. The scope of earlier results needs close comparison.

- [On Born’s Conjecture about Optimal Distribution of Charges for an Infinite Ionic Crystal](https://scispace.com/papers/on-born-s-conjecture-about-optimal-distribution-of-charges-26t87ts0nq?utm_source=chatgpt&utm_medium=tool) develops the relation between optimal charge distributions and lattice geometry. Its abstract covers orthorhombic and triangular examples. Check the full general result against the body-centered cubic specialization.
- [Dimension reduction techniques for the minimization of theta functions on lattices](https://scispace.com/papers/dimension-reduction-techniques-for-the-minimization-of-theta-1nwqmcdy9g?utm_source=chatgpt&utm_medium=tool) treats dimension reduction for lattice theta functions. [Polarization of lattices: Stable cold spots and spherical designs](https://scispace.com/papers/polarization-of-lattices-stable-cold-spots-and-spherical-526xix5z1wjn?utm_source=chatgpt&utm_medium=tool) studies minimizers of translated lattice sums for sufficiently large parameters. Verify whether a prior proof yields the all-parameter result on the face-centered cubic dual or a stronger estimate.
- [Short- and long-range order of the binary Madelung lattice.](https://scispace.com/papers/short-and-long-range-order-of-the-binary-madelung-lattice-3f8g9izhhv?utm_source=chatgpt&utm_medium=tool) examines binary ordering, including bcc alloys. [Some results on the electrostatic energy of ionic crystals](https://scispace.com/papers/some-results-on-the-electrostatic-energy-of-ionic-crystals-1uqz1a3ltj?utm_source=chatgpt&utm_medium=tool) considers alternating ionic crystals including CsCl. The candidate result here concerns the exact ratio for fixed-site Sr/Ti exchanges and the cost per boundary edge under the specific zero-mode convention.
- [On Sarnak--Strömbergsson conjecture](https://scispace.com/papers/on-sarnak-strombergsson-conjecture-ff1orpojuzu4?utm_source=chatgpt&utm_medium=tool) compares lattice shapes at a fixed covolume. The present minimization is over translations for a fixed lattice. The two optimization variables differ.

The screened material does not establish priority for either the theta inequality or the physical application. A rigorous model coefficient is not an experimental defect energy.

## External review screen · 28 December 2026 UTC

Two SciSpace searches returned 20 records each, with possible overlap. Questions were “Which rigorous global optimality proofs in crystal structure prediction treat all periodic supercells of multicomponent ionic crystals using lattice allocation and Ewald energies?” and “Which Fourier lower bounds and local cluster constraints rigorously certify ground states for multicomponent lattice models at arbitrary periods?”. This was a title and abstract screen with Crossref bibliographic checks. Use the journal dates for papers with earlier preprints.

- [Gusev et al., Nature (2023)](https://doi.org/10.1038/s41586-023-06071-y) gives the closest lattice-allocation comparison. Check grid, symmetry, potential and period restrictions before comparing guarantees.
- [Köster et al., npj Computational Materials (2025)](https://doi.org/10.1038/s41524-025-01690-7) studies Coulomb optimization in large configurational spaces ([search record](https://scispace.com/papers/optimization-of-coulomb-energies-in-gigantic-configurational-9g7x4zqc9189?utm_source=chatgpt&utm_medium=tool)). Size of a finite search is distinct from a bound uniform in the period.
- [Bétermin, Faulhuber and Knüpfer (2021)](https://doi.org/10.1142/S021820252150007X) treat rock-salt lattice optimality with charges ([search record](https://scispace.com/papers/on-the-optimality-of-the-rock-salt-structure-among-lattices-21iaoskpqo?utm_source=chatgpt&utm_medium=tool)). The admissible arrangements and interactions differ.
- [Huang et al. (2016)](https://doi.org/10.1103/PhysRevB.94.134424) prove generalized Ising ground states using optimization and MAX-SAT ([search record](https://scispace.com/papers/finding-and-proving-the-exact-ground-state-of-a-generalized-154aitqyq8?utm_source=chatgpt&utm_medium=tool)). Compare local lower bounds with the additional reciprocal-space treatment of the Coulomb term here.

The review question is the combination of simultaneous species freedom, the stated infinite-range interaction, arbitrary commensurate periods and a quantitative gap. This screen does not establish priority.
