# STATUS

**Ladder:** 8 — NOVELTY_REAUDITED / candidate resolution of journal Conjecture 26

## Frozen claim
Unrestricted SUBSET-ATOMIC is strongly NP-complete under the same concise numeric-encoding convention used by Doty–Zhu. A direct reduction from their own Monotone-1-in-3-SAT source uses:
- X_i -> X'_i for each variable, excluding both twins from every possible atom set;
- 7A -> X_i+X_j+X_k for each clause.

Every subset-atomic witness is thereby forced to Delta={A}; with x_i=d_Xi-2, clause conservation is exactly x_i+x_j+x_k=1.

## Verification completed
- written direct proof independent of F01;
- hostile arbitrary-Delta audit survives;
- equation-level falsification: 101,039 formulas, zero mismatches;
- independent definition-level MILP checker directly enforces the journal axioms and enumerates alternative atom sets: 55 formulas including 19 NO cases, 37,393 atom-set models checked, zero mismatches;
- mutation/negative-control mode included in CI;
- targeted 2026 web + academic-index novelty re-audit found no later resolution of Conjecture 26.

## Corrections made during audit
- journal Definition 6 inherits the molecular atom-use condition; proof and F01 were corrected to retain it;
- F01 singleton-characterization now includes the degenerate one-species edge condition;
- RX3C draft superseded by simpler Monotone-1-in-3-SAT reduction;
- journal target is Conjecture 26.

## Next gates
9. Clean-checkout reproduction / GitHub Actions publication gate green.
10. Final manuscript and expert-review packet.
11. Independent human specialist review (EXPERT_REVIEW_READY only after packaging; not a public correctness claim).

No public submission or outreach is authorized by this status.
