# PS-L111 — Strong NP-completeness of unrestricted SUBSET-ATOMIC

**Field:** theoretical chemical reaction networks / computational complexity  
**Track:** P  
**Status:** active high-value signal  
**Level:** 8 — discovery-specific novelty re-audited  
**Canonical finding:** `findings/F04_monotone_1in3_np_completeness/`

Doty–Zhu prove SUBSET-ATOMIC is in NP and SUBSET-FIXED-ATOMIC is strongly NP-complete, then leave the unrestricted lower bound open as journal Conjecture 26.

## Candidate resolution
Reduce directly from the same MONOTONE-1-IN-3-SAT language used by Doty–Zhu. For each Boolean variable create twins `X_i,X'_i` and an isomerization `X_i -> X'_i`. Conservation forces equal twin decompositions; either twin being an atom contradicts Definition 6, so every valid atom set excludes all twins and is forced to be `{A}`.

For each clause occurrence triple add `7A -> X_i+X_j+X_k` (with stoichiometric multiplicity if an index repeats). Write `x_i=d_Xi-2`. Clause conservation becomes `x_i+x_j+x_k=1`, exactly the one-in-three condition. Conversely a satisfying assignment uses molecular counts 3 for true and 2 for false variables.

The construction is polynomial and all coefficients are constant-bounded by 7. Together with the published NP upper bound, this gives NP-completeness and, under the same concise numeric-encoding convention used in the source paper, strong NP-completeness.

## Verification state
- journal Definition 3/6 and Conjecture 26 checked directly;
- hostile arbitrary-Delta proof audit survives;
- exhaustive standard-library check of all 1,042 formula families on 3–5 variables: zero mismatches;
- separate MILP formulation enumerates arbitrary atom sets rather than assuming the twin lemma;
- discovery-specific 2026 novelty audit found no later resolution in bounded web, academic-index and author-page searches;
- GitHub clean-checkout publication gate is being installed/tested.

## Separate structural result
F01 proves atom-set contraction/singleton collapse. It is not needed by the F04 NP-hardness proof.

## Next gate
Clean-checkout CI, then freeze the manuscript/bibliography/reviewer packet and move to `EXPERT_REVIEW_READY` only when autonomous packaging is complete. Human specialist review remains required before any public correctness or priority claim.
