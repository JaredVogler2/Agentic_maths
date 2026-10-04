# F04 — all six low-cost MINLPLib foss_poly_1 points fail exact fixed-design hydraulics; p4 positive control survives

**Label:** INDEPENDENTLY_VERIFIED_CANDIDATE  
**Date:** 2026-10-04

The fixed-design hydraulic audit was extended from p7 to every MINLPLib `waternd_fosspoly1` point p1–p7. For each point, its discrete diameter vector x96–x153 was fixed and the 36 conservation equations plus 58 Hazen-Williams equations and reservoir head were solved to ~1e-14 residual.

| point | listed objective | exact-hydraulic minimum-head result |
|---|---:|---|
| p1 | 29,032.3333 | FAIL: nodes 6 (-2.133 m), 7 (-5.175 m), 24 (-1.608 m) |
| p2 | 28,864.4461 | FAIL: nodes 6 (-2.136 m), 7 (-5.179 m), 24 (-1.616 m) |
| p3 | 28,660.7245 | FAIL: nodes 6 (-5.814 m), 24 (-8.470 m) |
| p4 | 322,922.2382 | **PASS** |
| p5 | 28,133.4955 | FAIL: nodes 6 (-0.731 m), 7 (-3.751 m) |
| p6 | 27,978.5416 | FAIL: nodes 6 (-6.021 m), 7 (-7.220 m), 24 (-2.209 m) |
| p7 | 27,431.4176 | FAIL: nodes 6 (-5.994 m), 7 (-5.482 m), 24 (-0.464 m) |

This aligns exactly with MINLPLib's own classification: p4 is the only point currently shown under “Primal Bounds (infeas <= 1e-08)”; p1–p3 and p5–p7 are shown as “Other points (infeas > 1e-08).” The new information is the **physical magnitude** hidden behind those seemingly small algebraic residuals: exact hydraulic recovery shows pressure deficits up to ~8.47 m.

The p4 PASS is a crucial positive control: the reconstruction/audit does not mechanically declare all designs infeasible.

## Consequence
The current rigorous/certified primal baseline for the public MINLPLib instance is not 27,431, and the March-2026 CVD UB 27,051 (tolerance 1e-5) cannot be promoted to a certified bound without its diameter vector and a fixed-design hydraulic audit. This creates a distinct, potentially publishable reproducibility/certification result separate from merely improving the global lower bound.

## Reproduction
`verification/audit_known_points.py` audits p1–p7 and asserts p4 passes while all six low-cost points fail.

## Next gate
1. Obtain/reconstruct the CVD 27,051 discrete design and audit it.
2. Search for a low-cost discrete design whose exact recovered hydraulics satisfy every minimum head.
3. Independently reproduce/tighten the strongest rigorous dual bound (MINLPLib currently displays solver-dependent duals; March-2026 Table 6 reports BARON LB 25,709).
4. Draft a short benchmark-certification note only after an independent implementation/red-team reproduces F04.
