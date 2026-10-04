# Hostile numerical referee — PS-L073 F03/F04

**Date:** 2026-10-04  
**Verdict:** SURVIVES_WITH_SCOPE_LIMITS

## Attacks performed
1. **Equation-transcription attack.** The reconstructed p7 equations reproduce MINLPLib's published maximum infeasibility: reconstructed 7.79138268e-7 vs displayed 7.791e-7. This is a strong end-to-end checksum on the 58 nonlinear equations and p7 values.
2. **False-positive attack.** The same recovery applied to p4—the only point MINLPLib currently places under its strict <=1e-8 primal-bound threshold—returns a hydraulically feasible state. Therefore the method does not mechanically manufacture pressure violations.
3. **Solver dependence.** SciPy least_squares and the independent MINPACK LM/root path converge for p7 to the same hydraulic state to ~1.4e-8 in state variables, with equation residuals ~1e-15.
4. **Initial-condition dependence.** Ten perturbed starts converge to the same p7 state (exploratory max state difference <3e-5).
5. **Conditioning attack.** SVD of the p7 fixed-design hydraulic Jacobian at the recovered root gives condition number ~1.41e8 (smallest singular value ~1.80e-8). This explains why a sub-micro equation residual can coexist with meter-scale error in the implied physical state; it is not paradoxical.
6. **Scope attack.** F04 says nothing yet about the March-2026 CVD 27,051 diameter vector because that vector has not been recovered. Any statement that 27,051 is infeasible is prohibited until audited.
7. **Objective attack.** Refining hydraulics with fixed binaries does not change the discrete pipe-cost objective; the question is feasibility of the fixed design, not objective recomputation.
8. **Benchmark-definition attack.** The earlier public 20,291 false positive uses a different continuous pipe-length mixing model and is separately rejected in F02.

## Remaining risks
- Both numerical solvers share the same reconstructed equation function, so this is not yet an uncorrelated implementation.
- A rigorous interval/Newton enclosure has not yet been produced.
- CVD's 27,051 design is unavailable in the paper and must not be inferred from MINLPLib p7.

## Decision
F03/F04 survive as a **VERIFIED_FINITE_RESULT**. Evidence is strong enough for ladder 5 numerical red-team status, but not for an independently verified candidate label until a separately written checker or interval certificate agrees.
