# F01 — 2026 benchmark refresh leaves certified global-optimality gaps open

**Label:** OPEN_CONFIRMED_AS_OF_20261004  
**Evidence level:** literature-verified baseline / novelty gate

The March 2026 Optimization Online paper *Water network design and operation optimization: Leveraging approximations* is directly relevant and was absent from the 2026-10-02 intake card. It tests the standard urban water-network design instances and reports CVD feasible solutions against BARON lower bounds.

Reported Table-6 baseline:
- foss_poly_1: BARON LB 25,709; CVD feasible UB 27,051; reported gap ~5.0%.
- Pescara: BARON LB 1,663,840; CVD feasible UB 1,812,564; reported gap ~8.2%.
- Modena: BARON LB 2,130,040; CVD feasible UB 2,539,446; reported gap ~16.1%.

The paper describes CVD as a primal heuristic and explicitly says it improves best-known feasible solutions on several urban benchmarks; it does not claim global optimality for these three. Thus the global-closure opportunity remains open, but the older Tasseff-2020 numerical state is no longer the correct baseline.

Current searches also found 2025–2026 Pescara/Modena work on valve placement, partitioning, and design-for-control, but those solve different formulations and do not close the canonical pipe-sizing global-optimality gaps.

**Decision:** GO. Focus first on foss_poly_1 because it has the smallest residual certified gap and public benchmark data.

**Next falsifiable test:** reproduce LB >= 25,709 and a feasible design <= 27,051 under the exact same instance definition; then attempt a certificate-oriented exact strengthening. Failure to reproduce the published baseline triggers PARK pending artifact recovery.

No claim of a new bound is made in F01.
