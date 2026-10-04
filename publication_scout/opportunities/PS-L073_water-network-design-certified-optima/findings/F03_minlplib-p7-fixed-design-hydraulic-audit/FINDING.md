# F03 — MINLPLib p7's small algebraic residual masks large physical pressure violations

**Label:** VERIFIED_FINITE_RESULT  
**Date:** 2026-10-04  
**Target:** `waternd_fosspoly1` point p7, objective 27,431.4176

MINLPLib lists p7 with infeasibility about 7.791e-7. Reconstructing public GAMS equations e2–e95 reproduces 7.79138268e-7. Fixing p7's 58 diameter choices and solving the resulting continuous hydraulic system to ~3e-15 equality residual yields minimum-head violations:

| node | refined head | minimum | deficit |
|---|---:|---:|---:|
| 6 | 99.40628313 | 105.40 | **-5.99371687** |
| 7 | 102.41808548 | 107.90 | **-5.48191452** |
| 24 | 107.03576275 | 107.50 | **-0.46423725** |

Ten perturbed starts converge to the same hydraulic state (exploratory maximum state difference <3e-5), supporting uniqueness/stability of the recovered fixed-design state.

## Interpretation
For this benchmark, sub-micro residual in the nonlinear equalities is not a reliable proxy for physical feasibility. The p7 diameter design is not feasible when hydraulic equations and minimum-pressure bounds are enforced simultaneously.

The March-2026 CVD paper reports foss_poly_1 UB 27,051 using feasibility tolerance 1e-5. Its diameter vector is not in the paper, so **F03 does not claim the 27,051 design is infeasible**. It establishes that the same fixed-design audit is mandatory before treating it as a certified UB.

## Reproducibility
Run `python verification/audit_minlplib_p7.py` with NumPy/SciPy. It reproduces the p7 residual, refines the hydraulic equations, checks pressure bounds, repeats 10 perturbed starts, and asserts the observed violation pattern.

## Next falsifiable milestone
Audit p1–p6 and obtain/reconstruct the CVD 27,051 diameter vector. If the low-cost MINLPLib points systematically fail exact hydraulics, reframe PS-L073 as a benchmark-feasibility/certification result before attempting a new global bound.
