# PS-L081 reproduction

Baseline: Gusev et al., Nature 619, 68-72 (2023) / lrcfmd/ipcsp commit 21b5e45 (MIT), SrTiO3 rows of Table 1
(typical_results/summary.txt) and the quantum_SrTiO3 IP target.

| case | published (ipcsp) | ours | status |
|---|---|---|---|
| SrTiO3_1 g4 P1 IP optimum | GULP single point of lattice solution -158.42110134; IP objective -158.758 | true energy -158.4196662083 (exhaustive, F01); IP-convention -158.757846 | reproduced; both discrepancies explained (F04) |
| SrTiO3_2 g8 P23 | Gurobi 21.6 s; GULP -1267.36881068 | HiGHS optimal 66 s, -1267.3573296668 | reproduced (F02) |
| SrTiO3_3 g6 Pm-3m | Gurobi 2.07 s; GULP -4277.36973605 | HiGHS optimal 208 s, -4277.3309876 | reproduced (F02) |
| SrTiO3_1 g4 P1 with HiGHS | Gurobi 3.66 s | HiGHS not closed in 500 s | negative (F03) |

Energy offsets: (a) GULP Coulomb constant 14.39975840 (inferred) vs 14.39964535 -> -0.001435 eV per SrTiO3;
(b) ipcsp IP objective double-counts same-species Buckingham self-image energy -> -0.338180 eV per SrTiO3 at a=3.9.
Force-field data: ipcsp data/SrTiO/buck.lib (Sr-O 1952.39/0.33685/19.22; Ti-O 4590.7279/0.261/0; O-O 1388.77/0.36262/175;
cutoff 10 A; charges +2/+4/-2), radii.lib (O 1.35, Sr 1.18, Ti 0.42). GULP relaxation step not reproduced (GULP not
installed; licence not accepted).
Commands: see each finding's Provenance; checker `verification/check_energy.py` (ALL_PASS=True, 2026-10-03).
