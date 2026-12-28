# Sources for FreeSolv uncertainty estimates

[Problem](README.md) · [Screening method](../../publication_scout/scouts/2026-12-27-cross-disciplinary/SOURCES.md)

## Research and data links

- [FreeSolv](https://scispace.com/papers/freesolv-a-database-of-experimental-and-calculated-hydration-f2z0kn89zl?utm_source=chatgpt&utm_medium=tool)
- [update](https://scispace.com/papers/approaches-for-calculating-solvation-free-energies-and-2jftdr0p2l?utm_source=chatgpt&utm_medium=tool)
- [v0.52](https://github.com/MobleyLab/FreeSolv/blob/6c7d19b4b565537365ffd22006aa2cd4643200c6/database.txt)

## Literature search

SciSpace, 27 December 2026. Each query returned 20 records. Screening used titles and selected abstract excerpts. Publication status and priority need confirmation.

- Has sensitivity of GAFF hydration free energy error rankings or weighted bias to default experimental uncertainty annotations in FreeSolv been quantified?
- Do inconsistencies in FreeSolv uncertainty notes and numerical experimental error bars affect inverse variance weighted hydration free energy benchmark results?

### Selected records

- [FreeSolv: a database of experimental and calculated hydration free energies, with input files](https://scispace.com/papers/freesolv-a-database-of-experimental-and-calculated-hydration-f2z0kn89zl?utm_source=chatgpt&utm_medium=tool) — 2014 · David L. Mobley, David L. Mobley, J. Peter Guthrie · Journal of Computer-aided Molecular Design · Journal Article
- [Approaches for calculating solvation free energies and enthalpies demonstrated with an update of the FreeSolv database](https://scispace.com/papers/approaches-for-calculating-solvation-free-energies-and-2jftdr0p2l?utm_source=chatgpt&utm_medium=tool) — 2017 · Guilherme Duarte Ramos Matos, Daisy Y. Kyu, Hannes H. Loeffler · bioRxiv · Posted Content

## 27 December 2026 · Follow-up evidence

- [v0.31 archive](https://github.com/MobleyLab/FreeSolv/blob/3bc2ce8c728201d81434d0f85a10e7c77979d73c/database.txt)
- [2012](https://doi.org/10.1007/s10822-012-9568-8)
- [2010](https://doi.org/10.1007/s10822-010-9350-8)
- [jp806724u](https://doi.org/10.1021/jp806724u)
- [maintainers’ change history](https://github.com/MobleyLab/FreeSolv/blob/6c7d19b4b565537365ffd22006aa2cd4643200c6/README.md#L118)

## 28 December 2026 · The record that determines the worst case

The earlier [v0.31](https://github.com/MobleyLab/FreeSolv/blob/3bc2ce8c728201d81434d0f85a10e7c77979d73c/database.txt) and [v0.52](https://github.com/MobleyLab/FreeSolv/blob/6c7d19b4b565537365ffd22006aa2cd4643200c6/database.txt) files both give −4.68 kcal/mol and experimental uncertainty 0.10 for `mobley_2850833`. They have the same default-only note and identify the source as SAMPL4_Guthrie. These two records share a history.

The [challenge README](https://github.com/samplchallenges/SAMPL4/blob/743a38da2b7dc6e97a14764a54d458f5ba651ae6/hydration_free_energy/sampl4_xfer/README) identifies the definitive title and SMILES lists. In [the supplementary list](https://github.com/samplchallenges/SAMPL4/blob/743a38da2b7dc6e97a14764a54d458f5ba651ae6/hydration_free_energy/sampl4_xfer/supplementary/title_vs_smiles.txt#L11) the exact SMILES `c1ccc(c(c1)C=O)O` maps to **SAMPL4_035**. [Table 2 of Mobley et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC4006301/#T2) confirms the name 2-hydroxybenzaldehyde. Its value 1.89 is average unsigned prediction error across submissions. It gives no experimental uncertainty for this record.

SciSpace searches on SAMPL4 2-hydroxybenzaldehyde uncertainties and the sources for diazinon and chlorinated biphenyl hydration energies returned 20 records each, with overlap. The [challenge paper](https://scispace.com/papers/blind-prediction-of-solvation-free-energies-from-the-sampl4-1yxjsyryob?utm_source=chatgpt&utm_medium=tool) and [Guthrie’s experimental account](https://scispace.com/papers/sampl4-a-blind-challenge-for-computational-solvation-free-1t1ot9wp85?utm_source=chatgpt&utm_medium=tool) identify the relevant literature. The latter's indexed abstract discusses how experimental estimates were assembled. The article's individual calculation for this compound was unavailable in the material retrieved. Verification still requires checking the underlying experimental sources and uncertainty convention against the [critical value](PIVOT.md). The structural match alone cannot validate 0.10.
