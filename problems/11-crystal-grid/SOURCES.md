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
