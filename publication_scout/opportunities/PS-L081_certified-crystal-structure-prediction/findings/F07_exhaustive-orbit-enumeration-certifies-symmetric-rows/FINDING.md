# F07 Exhaustive orbit enumeration certifies the hardest symmetric published rows in seconds

Opportunity: PS-L081 · Date found: 2026-10-03 · Label: `EXPERIMENTAL_SIGNAL` · Track(s): P, O

## Claim
For fixed cell, force field and space-group orbit constraint, a plain depth-first enumeration of every
orbit -> {empty, cation A, cation B, O} assignment, pruned only on infeasibility (exact stoichiometry and the
closeness rule) and with no energy bound, is a complete search. It is therefore a certificate of the global
minimum of the finite allocation problem. On one core it gives:

| instance (ipcsp name) | group, g | feasible allocations checked | Emin (eV, our Coulomb constant) | Gurobi time (ipcsp `typical_results/summary.txt`) | enumeration time |
|---|---|---|---|---|---|
| MgAl2O4_3 | 196 (F23), 8 | 120 | -1562.67417383 | 0.079 s | < 0.01 s |
| MgAl2O4_4 | 195 (P23), 8 | 14,198,549 | -1577.40308030 (2nd level -1574.36898108) | 5326.1 s | 3.4-3.6 s |
| SrTiO3_2 | 195 (P23), 8 | 8,434 | -1267.35732967 | 21.6 s | 0.013 s |
| SrTiO3_5 | 195 (P23), 6 | 9,959,600 | -4277.33098763 | 5263.5 s | 3.1-3.3 s |

Timings are on different hardware from the published ones, so the ratio (about 1500x on the two hardest rows) is
indicative only. Empirical/computational observation on four instances; P1 instances are NOT covered (the search
space at Z >= 8 in P1 is far beyond enumeration).

## Evidence
Red-team code `work/RT_K1_spinel/rt_orbit_enum.py` (orbits from the spglib operation database, definition-level
Ewald + truncated Buckingham orbit-pair energies, closeness flags) and `dfs2.cpp` (38 lines; the only `if`s are count
and closeness pruning, line 15-26). Outputs `work/RT_K1_spinel/dfs_*.out`, `k1_G196.out`. Finalizer re-ran the
compiled DFS on the exported MgAl2O4_4 and SrTiO3_5 models: `work/FZ_verify/rerun_*.out` (identical Emin, counts).

## Verification
- Cross-code agreement: SrTiO3_2 and SrTiO3_5 optima equal the discovery agent's HiGHS values (F02; separate energy
  code) and 8x / 27x the F01 energy.
- External agreement: MgAl2O4_4 top two levels differ from the published ipcsp pool (`typical_results/MgAl2O4_4/
  energies.txt`, initial energies -1577.41740061, -1574.38327757) by the same constant -0.0143 eV, i.e. the GULP
  Coulomb-constant offset of F04. MgAl2O4_3 optimum equals the published spinel lattice solution evaluated in the same
  code (difference 3.5e-11 eV).
- Negative controls (`negctl_dfs.out`): +5 eV per Mg orbit shifts Emin by exactly +10 eV; forbidding Mg and a wrong
  stoichiometry each give 0 feasible allocations.
- Caveats: the finalizer's re-run reuses the red team's exported model (same binary inputs), so it checks
  reproducibility, not the model. ipcsp uses a soft 300 eV closeness penalty, the DFS a hard ban; equivalence not
  proved, but the agreement with the published top-2 levels supports it. All checks were written by agents
  (correlated evidence; no human review).

## Novelty
Exhaustive / branch-and-bound site-ordering is old (pymatgen EwaldMinimizer; MAX-SAT exact ground states, Huang et
al. PRB 2016; MIP orderings, Larsen et al. PRL 2018; see `literature/sources.md`). The observation that the hardest
symmetric rows of Gusev et al. 2023 need no MIQP solver at all was not found in the 54 citing works (F06), but it is a
benchmark remark, not a method.
Novelty class (§10): stronger or certified verification of a known claim (benchmark observation).

## Caveats and open questions
Only four instances; Y2O3, garnet and pyrochlore rows not run. Does not touch P1, which is where certification is
hard for every method. It shows that "certifying new symmetric compositions" is cheap, which lowers its significance.

## Provenance
Red team, run claude/jolly-faraday-rc4neg, 2026-10-03 (`red_team/RED_TEAM_2026-10-03.md` §2); re-run by the
finalizer the same day. Reproduce: `g++ -O2 -o dfs2 work/RT_K1_spinel/dfs2.cpp && ./dfs2 work/RT_K1_spinel/export_G195.bin 8 16 32`.
Private.

## Promotion
Not promoted.
