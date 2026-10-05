# Author / expert-review brief — PS-L111

## Claim
Unrestricted SUBSET-ATOMIC, as defined by Doty and Zhu, is strongly NP-complete. The ordinary NP-completeness statement resolves their Conjecture 26.

## One-paragraph proof
Reduce MONOTONE-1-IN-3-SAT. Create one distinguished species A and, for each Boolean variable v_j, twin species X_j,X'_j with an isomerization X_j->X'_j. For each clause (v_i,v_j,v_k), add 7A->X_i+X_j+X_k. In any subset-atomic witness, no twin can be an atom: if one twin has its required unit atom decomposition, isomerization conservation forces the other twin to have the same unit vector, which is invalid whether the other twin is molecular (size 1) or atomic (wrong basis vector). Thus the only possible atom set is {A}. Set x_j=d_Xj-2. Clause conservation becomes x_i+x_j+x_k=1 with nonnegative integers, hence exactly one variable per clause is true. Conversely a one-in-three assignment gives molecular counts 3 for true variables and 2 for false variables. The reduction uses only constant-bounded stoichiometric coefficients (at most 7).

## What is new
The source paper proves SUBSET-ATOMIC is in NP and SUBSET-FIXED-ATOMIC strongly NP-complete, but explicitly leaves unrestricted SUBSET-ATOMIC NP-completeness as Conjecture 26 because unintended atom sets defeat the fixed-atom reduction. The twin-isomerization gadget is the new mechanism that removes that escape route.

## Separate secondary result
F01: every valid subset-atomic witness can be contracted to any nonempty subset of its atom set, so every subset-atomic network has a singleton-atom witness. F04 does not depend on F01.

## Evidence
- journal definition and conjecture re-read directly;
- statement-fidelity memo;
- hostile internal proof audit;
- exhaustive 1,042-formula Boolean/molecular checker, zero mismatches;
- separate arbitrary-Delta MILP cross-check, zero mismatches on all formula families through four variables and a deterministic five-variable sample;
- discovery-specific 2026 novelty search found no collision.

## Weak points the expert should attack
1. Does the journal definition permit all reaction forms exactly as used?
2. Is there any way an unintended atom coordinate can survive the isomerization equation?
3. Does the strong-NP-completeness strengthening use the correct encoding convention?
4. Is MONOTONE-1-IN-3-SAT being used with the same clause convention as the source paper?
5. Has Conjecture 26 been resolved after 2018 under different terminology?
6. Is F01's atom-set contraction valid under every clause of Definition 6?

## Recommended external review
First reviewer: theoretical computer scientist or CRN-computation researcher familiar with atomic CRNs and reductions. Ask them to rederive soundness from Definition 6 without relying on the repository's prose. A second reviewer should focus on bibliography/priority.
