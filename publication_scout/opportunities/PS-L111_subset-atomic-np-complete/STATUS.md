# STATUS

**Ladder:** 7 — PROOF_ADEQUATE / APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW  
**Headline:** candidate resolution of Doty–Zhu Conjecture 26: unrestricted SUBSET-ATOMIC is NP-complete; F04 further gives a constant-coefficient strong-NP-completeness strengthening under the source paper's encoding convention.

## Canonical result
F04 reduces directly from MONOTONE-1-IN-3-SAT, the same NP-complete source problem used by Doty–Zhu. For each variable it creates twins X_j,X'_j and the isomerization X_j->X'_j; each clause becomes 7A->X_i+X_j+X_k. The twin equation excludes both twins from any arbitrary atom set, forcing Delta={A}; after x_j=d_Xj-2, every clause is exactly x_i+x_j+x_k=1.

F04 does **not** depend on F01 singleton-collapse. The earlier X3C/RX3C route is superseded.

## Verification completed
- journal Definition 6 / Corollary 13 / Conjecture 26 statement-fidelity audit;
- hostile internal proof audit: SURVIVES;
- standard-library exhaustive equivalence check over all 1,042 distinct monotone 3-clause families on 3–5 variables: 493 YES, 549 NO, zero mismatches;
- separate arbitrary-Delta integer-programming cross-check through all formulas on <=4 variables plus 150 deterministic 5-variable formulas: zero mismatches;
- manuscript and author/expert brief drafted;
- targeted discovery-specific 2026 novelty search found no later resolution.

## Why level 7, not 8
The proof/certificate evidence is adequate for the mathematical claim internally, but the novelty protocol is not yet exhaustive enough for Level 8. A specialist forward-citation/citation-graph audit of the 2018 journal paper and adjacent atomic-CRN literature remains required. Human expert proof reproduction is also required before Level 11.

## Next gates
1. specialist bibliography/forward-citation audit, including terminology variants;
2. independent human proof reproduction from Definition 6 and the frozen theorem;
3. check/approve the strong-NP wording; the conservative NP-complete headline is unaffected;
4. add clean-checkout verification gate/CI and freeze hashes;
5. finalize bibliography, authorship/AI disclosure and venue after review.
