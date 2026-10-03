# F01 SrTiO3 (Z=1, a=3.9 A, g=4, P1) lattice-allocation optimum reproduced by exhaustive enumeration

Opportunity: PS-L081 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P, O

## Claim
For the Gusev et al. (2023) periodic lattice allocation problem SrTiO3_1 (1 formula unit, cubic cell 3.9 A, 4x4x4 grid,
space group P1, Buckingham parameters and ipcsp closeness rule 0.75(R_a+R_b) from lrcfmd/ipcsp data/SrTiO), the
minimum energy over all 2,382,660 allocations with Sr fixed at the origin (every allocation is a grid translate of one of
these) is E* = -158.4196662083 eV (true periodic energy, 1/2-weighted self-image terms). The minimiser is the ideal
cubic perovskite (Sr 0,0,0; Ti 1/2,1/2,1/2; O at face centres) and is unique up to grid translation; the next distinct
energy level among feasible allocations is -153.5506 eV (gap 4.869 eV). Computationally certified by complete
enumeration in float64 (the gap is ~10^10 times the floating-point error).

## Evidence
`work/A1_exhaustive_P1_g4/enumerate_srtio3.py`, `model.py` -> `result_g4.json`, `run_g4.out` (0.25 s).
Consistency with published numbers: (i) GULP single-point energy of ipcsp's published lattice solution,
-158.42110134 eV (typical_results/SrTiO_1/energies.txt), differs by -0.001435 eV, fully explained by GULP's Coulomb
constant (inferred 14.39975840 vs 14.39964535 used by ipcsp and by us; F04 notes; S13); (ii) the ipcsp IP objective
convention gives -158.757846, matching the published IP value -158.758 (ipcsp summary) and -158.76 (arXiv:2604.23921
Table 2) - see F04.

## Verification
`verification/check_energy.py` (`check_energy.out`), shares no code with the search: V1 structure-level Ewald+Buckingham
energy of the optimum agrees to 3e-14 eV, alpha-independence to 8e-13; V4 a second, differently organised exhaustive
enumeration (O-triples outer loop, scalar kernels) checks 2,382,660 allocations and reproduces min, second level and
uniqueness; negative controls N1 (59 single-O moves all higher or infeasible), N2 (Sr/Ti swap higher), N3 (perturbed
Coulomb constant detected). Caveat: both implementations written by the same agent in one session (correlated).

## Novelty
Novelty class (§10): stronger or certified verification of a known claim (reproduction only).

## Caveats and open questions
Certification is relative to the fixed cell, grid, force field and the ipcsp closeness rule (treated here as hard
constraints; in ipcsp it is a 300 eV penalty, which gives the same optimum).

## Provenance
PS-L081 deep-dive agent, run claude/jolly-faraday-rc4neg, 2026-10-03. Reproduce:
`cd work/A1_exhaustive_P1_g4 && python3 enumerate_srtio3.py 4 && cd ../../verification && python3 check_energy.py`.
Disclosure status: private.

## Promotion
Not promoted.
