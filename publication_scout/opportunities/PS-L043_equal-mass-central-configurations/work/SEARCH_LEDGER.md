# PS-L043 search ledger

| date | attack | region / parameters | outcome | where |
|---|---|---|---|---|
| 2026-10-04 | A1 multistart damped Newton + arb Krawczyk (augmented system, rotation removed) | n = 3..6: 5000 starts, n = 7: 20000 starts, seed 1 | 2, 4, 5, 9, 14 classes, all certified, all match S1 | work/A1_multistart_krawczyk/out/, F02 |
| 2026-10-04 | A1 | n = 8: 60000 starts, seed 1 | see F03 | work/A1_multistart_krawczyk/out/n8_s1.txt |
| 2026-10-04 | A2 interval B&B (numpy, no directed rounding) on reduced symmetric system, S1 a priori bounds, stop at width 1e-2 | n = 3 (a,p) = (1,1),(3,0); n = 4 (2,1); n = 5 (3,1),(1,2); n = 6 (4,1),(2,2),(0,3), 300 s cap each | cost measurements, see F04 | work/A2_symmetric_bnb/out/ |

Not tried: compiled (C++/CAPD or arb) B&B with directed rounding; Krawczyk on residual boxes; MZ's cluster tests
(S1 §4.2-4.3) in the symmetric system; spatial n = 7; homotopy continuation / Morse-equality completeness arguments.
