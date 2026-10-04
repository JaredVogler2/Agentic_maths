# F05 — conditioning explains residual-to-pressure amplification

**Label:** VERIFIED_FINITE_RESULT  
**Date:** 2026-10-04

At the exact recovered p7 fixed-design hydraulic root, the 95x95 residual Jacobian has estimated 2-norm condition number **~1.408e8** (largest singular value ~2.541; smallest ~1.804e-8). A second nonlinear solver (MINPACK LM/root) converges to the same state as least-squares to ~1.4e-8 in state variables.

This quantitatively explains the central reproducibility issue: judging physical feasibility from raw nonlinear residual magnitude alone is unsafe for this ill-conditioned benchmark. The correct certification operation is to fix the discrete design, solve/enclose the hydraulic state accurately, then test the physical pressure bounds.

This does not establish a universal condition number for all WDN instances; it is a finite result for p7.
