# PS-L073 — Certified global bounds for water-network design benchmarks

**Status:** GO · **ladder:** 1 · **label:** OPEN_CONFIRMED_AS_OF_20261004 · **tracks:** P, O

## Question
Can one close or materially tighten the certified global-optimality gaps on the standard gravity-fed water-network design benchmarks, especially foss_poly_1, Pescara, and Modena?

## 2026-10-04 deep dive
The lead survives, but its intake baseline was stale. A March 2026 Optimization Online paper ("Water network design and operation optimization: Leveraging approximations") reports new feasible solutions and BARON lower bounds. Its Table 6 gives foss_poly_1 LB 25,709 / UB 27,051 (~5.0%), Pescara LB 1,663,840 / UB 1,812,564 (~8.2%), and Modena LB 2,130,040 / UB 2,539,446 (~16.1%). It explicitly presents CVD as a primal heuristic and does not claim global closure of these three instances.

The most bounded next target is **foss_poly_1**: smallest residual gap and a public benchmark representation exists. Pescara and Modena remain secondary targets.

## Next falsifiable milestone
Reproduce the 2026 foss_poly_1 baseline under the identical benchmark definition and independently verify both sides: feasible design <= 27,051 and rigorous lower bound >= 25,709. Then test exact-MICP/OBBT/cut strengthening. If the baseline cannot be reproduced from public artifacts, PARK and record the missing artifact/definition precisely.

No public disclosure or external contact occurred.
