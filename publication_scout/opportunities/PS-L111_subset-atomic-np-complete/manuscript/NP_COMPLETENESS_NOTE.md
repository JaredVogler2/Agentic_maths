# Strong NP-completeness of subset-atomic chemical reaction networks

## Abstract
Doty and Zhu proved that SUBSET-ATOMIC belongs to NP and that SUBSET-FIXED-ATOMIC is strongly NP-complete, while leaving unrestricted SUBSET-ATOMIC NP-completeness as a conjecture. We give a direct reduction from the same Monotone-1-in-3-SAT problem used in their fixed-atom proof. A two-species isomerization gadget excludes every encoding species from any possible atom set, forcing a single distinguished atom species A. Each Boolean clause is then represented by the reaction 7A -> X_i+X_j+X_k. Subtracting the mandatory molecular baseline of two atoms from each X_i turns atom conservation into the equation x_i+x_j+x_k=1. Hence the CRN is subset atomic exactly when the monotone formula has a 1-in-3 satisfying assignment. All stoichiometric coefficients are in {1,7}; together with the known NP upper bound this proves strong NP-completeness under the same encoding convention as the source paper.

## 1. Problem and prior result
For a CRN C=(Lambda,R), SUBSET-ATOMIC asks whether there exists a nonempty atom set Delta subseteq Lambda and integer composition vectors d_S satisfying atom conservation, unit decompositions for atom species, l1-size at least 2 for every nonatom, and the requirement that every atom occur in the composition of at least one molecular species.

Doty and Zhu prove SUBSET-ATOMIC in NP, prove SUBSET-FIXED-ATOMIC strongly NP-complete, and state unrestricted SUBSET-ATOMIC NP-completeness as Conjecture 5.9 in the conference/arXiv numbering (Conjecture 7.2 in the journal text indexed by current web search).

## 2. Twin-exclusion lemma
**Lemma.** If species X and X' are connected by an isomerization X -> X', then X and X' cannot be atoms in any subset-atomic witness if both species are present as a designated twin pair in the construction.

**Proof.** Conservation forces d_X=d_X'. If X is atomic, d_X=e_X. If X' is molecular, equality gives ||d_X'||_1=1, contradicting the molecular lower bound. If X' is atomic, it must instead have d_X'=e_X', which is distinct from e_X. Thus X is not atomic. Symmetry excludes X'. QED.

The key feature is that the common molecular count remains otherwise free.

## 3. Reduction
Take the Monotone-1-in-3-SAT language used by Doty and Zhu: each clause contains three positive variables and a satisfying assignment must set exactly one variable in every clause to true.

For variables v_1,...,v_n create
`
Lambda={A} union {X_i,X'_i : i=1,...,n}.
`
Add `X_i -> X'_i` for every variable. For each clause `(v_i OR v_j OR v_k)`, add
`
7A -> X_i+X_j+X_k.
`

### Completeness
Given a satisfying assignment, take Delta={A}. Put d_A=1, and give both twins count 3 for a true variable and 2 for a false variable. Each clause reaction conserves 7 A-atoms because 3+2+2=7. The atom-use condition also holds because every twin species is molecular and contains A.

### Soundness
The twin lemma excludes every X_i and X'_i from Delta. Since Delta is nonempty, Delta={A}. Put x_i=d_Xi-2>=0. Every clause gives
`
x_i+x_j+x_k=1.
`
Thus exactly one variable per clause has x=1. Setting precisely those variables true yields a monotone 1-in-3 satisfying assignment.

Therefore Monotone-1-in-3-SAT <=p SUBSET-ATOMIC.

## 4. Complexity consequence
The construction has O(n) species and O(n+m) reactions and uses only coefficients 1 and 7. Doty and Zhu already establish NP membership. Hence SUBSET-ATOMIC is NP-complete, and under their same numeric-encoding convention the constant-bounded construction gives strong NP-completeness.

## 5. Separate structural theorem
An independent result F01 shows that any subset-atomic witness can be contracted to any nonempty subset of its atom set, hence to a singleton atom set. F01 is potentially publishable as a structural lemma, but the NP-hardness reduction above does not depend on it.

## 6. Verification
A separate verifier exhaustively checked every nonempty monotone formula formed from distinct 3-variable clauses for n=3,4,5: 1,039 formulas total, comprising 490 YES and 549 NO instances. The truth value and reduced conservation equations agreed in every case.

## 7. Remaining gates
1. Fresh independent proof reconstruction without consulting this note.
2. Forward-citation search from Doty–Zhu and search for later work using the terms subset atomic / subset-atomic / Conjecture 5.9 / Conjecture 7.2.
3. Check exact journal notation and whether the desired venue prefers NP-complete or strongly NP-complete wording.
4. Produce referee-facing proof appendix and reproducibility artifact.
5. Human expert review before any public claim or submission.
