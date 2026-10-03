# F02 Open-source HiGHS certifies the SrTiO3_2 (2x2x2, g=8, P23) optimum

Opportunity: PS-L081 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P, O

## Claim
With our own re-implementation of the Gusev et al. orbit-constrained IP (ipcsp orbit file CO8G195, 56 blocks;
40 ions; cell 7.8 A; g=8), linearised exactly (sign-aware McCormick) and solved by HiGHS 1.15.1 (MIP, 1 thread,
mip_rel_gap 0), the solver reports status Optimal with objective = dual bound = -1267.3573296668 eV, i.e. exactly
8 x E*(F01) (ideal perovskite supercell). Published: Gurobi 9.5, 21.6 s (ipcsp summary.txt); GULP single point of
the published lattice solution -1267.36881068 eV (difference explained by the Coulomb constant, check_energy V2).
HiGHS time: 66 s solve, single thread.
Also SrTiO3_3 (3x3x3, 135 ions, a=11.7 A, g=6, Pm-3m, CO6G221, 20 blocks): HiGHS status Optimal, objective = dual
bound = -4277.3309876 eV = 27 x E*(F01), 208 s single thread (Gurobi published 2.07 s); the checker evaluates the
published 135-atom lattice solution at -4277.33098763 eV (check_energy V2).

## Evidence
`work/A3_highs_orbit_ip/orbit_ip.py` -> `result_SrTiO3_2_G195_g8.json`, `run_SrTiO3_2.out`; `result_SrTiO3_3_G221_g6.json`, `run_SrTiO3_3.out`.

## Verification
The structure-level checker (`verification/check_energy.py` V2) evaluates the published 40-atom lattice solution at
-1267.35732967 eV, equal to the HiGHS objective. The optimality claim rests on HiGHS's dual bound (no exported proof
log; float tolerances 1e-6 abs gap): an uncertified solver bound, so the optimality part is `EXPERIMENTAL_SIGNAL`-grade
evidence that agrees with Gurobi's published certificate. The P23 orbit file was checked to equal true P23 orbits
(F05 controls).

## Novelty
Novelty class (§10): stronger or certified verification of a known claim (open-solver reproduction).

## Caveats and open questions
Different machine, so runtimes are not comparable to Gurobi's; no ablation done.

## Provenance
Run claude/jolly-faraday-rc4neg, 2026-10-03. Reproduce: `cd work/A3_highs_orbit_ip && python3 orbit_ip.py 8 7.8 ../ipcsp_src/ipcsp/data/grids/CO8G195.json 2 900 SrTiO3_2_G195_g8`. Private.

## Promotion
Not promoted.
