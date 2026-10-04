# PS-L064 search ledger

| date | attack | what | result | files |
|---|---|---|---|---|
| 2026-10-04 | lit | S1 full text, S2 code, S3 full text (arXiv v1), S4 partial, S5 header, S6 abstract, S3 citation list | partial prior art: S3 solved 2/36 m = 5 settings (per-age capacity model) | literature/SOURCES.md |
| 2026-10-04 | A1 exact VI (numpy, explicit multinomial enumeration, weekly MacQueen bounds) | m = 3: 36 settings; m = 5: 36 settings | all certified (bound width < 1e-9, rounding margin < 1e-6); 74,382 states at m = 5; ~4 s per m = 5 solve | work/A1_exact_vi/ |
| 2026-10-04 | A1 replicas | authors' Jacobi VI (tol 0.1) and authors' ExpCost simulator (seeds 5/6) | Fig. 6 'Optimal' reproduced to 4e-11 (36/36); Fig. 7 iteration-0 cost reproduced exactly (36/36, see m5_summary.txt) | work/A1_exact_vi/replica.py |
| 2026-10-04 | A1 independent residual check | plain-Python Bellman RHS from eqs. (1)-(9) at 200 random m = 3 and 30 random m = 5 states, plus a negative control | max residual 5e-12 / 3e-12; policy agrees 230/230; control rejected | work/A1_exact_vi/verify_m3.txt, verify_m5.txt |
| 2026-10-04 | A2 recursive convolution (numba, one-unit-at-a-time multinomial recursion) | second algorithm; m = 3/5 cross-check; m = 8 attempt | m = 3/5 V*(0,0) agree with A1 (36/36 m = 5 to 2.7e-10); m = 8 exogenous 6/6 certified (~90 s each), endogenous 2.2 s per Bellman day-step (F06) | work/A2_recursive_convolution/ |
| — | not tried | the per-age capacity convention of S3 (to compare with S3's Table 6); (s,S,S(x)) structure tests; re-running the authors' ADP code | next steps | — |
