# STATUS

**Ladder:** 8 — NOVELTY_REAUDITED / candidate resolution of journal Conjecture 26

## Frozen claim
Unrestricted SUBSET-ATOMIC is NP-complete; under the same concise numeric-encoding convention used by Doty–Zhu, the constant-coefficient reduction gives strong NP-completeness.

Canonical finding: `findings/F04_monotone_1in3_np_completeness/`.

The direct reduction from the same MONOTONE-1-IN-3-SAT source used by Doty–Zhu uses:
- `X_i -> X'_i` for each variable, excluding both twins from every possible atom set;
- `7A -> X_i + X_j + X_k` for each clause.

Every valid witness is forced to `Delta={A}`; with `x_i=d_Xi-2`, clause conservation is exactly `x_i+x_j+x_k=1`.

## Verification completed
- journal Definition 3/6 and Conjecture 26 statement checked directly;
- proof is independent of F01;
- hostile arbitrary-Delta audit survives;
- standard-library exhaustive checker: all 1,042 clause families on 3–5 variables, 493 YES / 549 NO, zero mismatches;
- separate arbitrary-Delta MILP falsification directly encodes the journal axioms and does not preprocess with the twin lemma;
- negative-control mutation is part of the publication gate;
- discovery-specific 2026 novelty re-audit found no later resolution in the bounded web/academic-index/author-page search.

## Important audit correction
The journal primitive-atomic occurrence condition requires an atom to occur in the decomposition of some species. In subset atomicity this is already satisfied by the atom species' required unit decomposition; the journal definition does **not** impose the stronger 'must occur in a molecular species' condition. Auxiliary verification has been normalized to the journal statement.

## Superseded drafts
The historical `F03_x3c_np_completeness` folder records the route by which the result was discovered. F04 is canonical; RX3C/X3C formulations are superseded.

## Next gates
9. Clean-checkout reproduction / GitHub Actions publication gate green.
10. Freeze manuscript, bibliography, hashes and expert-review packet.
11. `EXPERT_REVIEW_READY`: all autonomous packaging complete; independent human specialist review is the next substantive step.

No public submission or external outreach is authorized by this status.
