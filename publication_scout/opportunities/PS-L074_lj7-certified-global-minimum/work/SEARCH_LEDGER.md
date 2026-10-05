# PS-L074 search ledger

| attack | method | status | explored region / outcome | artifacts |
|---|---|---|---|---|
| A0 | Seeded multistart L-BFGS (400 starts/N, seed 20261004) + exact rational energy of the rounded optimum | done | N = 3..8: all six CCD values reproduced to 1e-6; exact upper bounds V*_5 <= -9.103852415708, V*_6 <= -12.712062256809, V*_7 <= -16.505384168012, V*_8 <= -19.821489192155 | `A0_local_opt/local_opt.py`, `putative.json`, `local_opt.txt` |
| A0b | KS slice (diameter) bound, exact re-derivation, conservative kernel | done | diam < 3, 4, 5, 6 for N = 5, 6, 7, 8 (agrees with S2's code) | `A0_local_opt/diameter_bounds.txt` |
| A1 | Depth-first coordinate B&B, gauge fixing (closest pair, atom 3 closest to atom 1, x-order, reflection), exact pair squared-distance ranges, recursive subset bound (L_{N-1}, L_{N-2}), optional mean-value bound; replayable bisection-tree certificate | pilot done | N = 5: eps 0.3 to 1e-3 closes (1e-3: 1.19e8 nodes, 27 s); eps 3e-4 does not close in 600 s. N = 6: eps 1 / 0.5 / 0.3 close (7.6e6 / 8.3e7 / 2.3e8 nodes). N = 7: eps = 1 probe (see `A1_interval_bnb/runs_N7_probe.txt`). | `A1_interval_bnb/ljbb.c`, `runs_N5.txt`, `runs_N6.txt` |
| A1-MV | Mean-value (first-order centred form) leaf bound | tried, weak | N = 5 eps 1e-3: 1.19e8 -> 8.6e7 nodes (-28 %); the cluster effect remains because error ~ 690 w^2 against small curvature | `runs_N5.txt` |
| A1-abl | Subset-bound ablation | done | N = 6 eps 1: 7.0e7 -> 7.6e6 nodes with L1 = V*_5 bound (9.3x). N = 5: inert (L1 = -6 equals the pair floor) | `runs_N5.txt`, `runs_N6.txt` |

## Dead / not tried (and why)
- A second-order (interval-Hessian) convex-neighbourhood test plus Krawczyk/alpha certification of the minimiser:
  needed for the exact statement; not implemented (beyond the pilot budget).
- Coupled relaxations: the KS coordinate-space convex envelope in an LP per node, or Cayley-Menger / distance-geometry
  cuts. These are the only credible routes to the >= 100x node reduction N = 7 needs; not implemented.
- A best-first search: S3 reports memory exhaustion at N = 6 with best-first, so we used depth-first (O(depth) memory).
