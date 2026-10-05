# F04 — Unrestricted SUBSET-ATOMIC is strongly NP-complete (candidate proof)

**Status:** candidate resolution of Doty–Zhu Conjecture 26. Internally derived 2026-10-04/05; requires independent expert and bibliographic review before public claim.

## Theorem
SUBSET-ATOMIC is strongly NP-complete. NP-hardness already holds for networks whose reactions have only the forms

- `X_j -> X'_j` (isomerization), and
- `7 A -> X_i + X_j + X_k` (one reaction per monotone 3-clause).

Membership in NP is Proposition/Corollary 13 of Doty–Zhu's journal paper.

## Reduction from MONOTONE-1-IN-3-SAT
Doty–Zhu use the same source problem in their proof for SUBSET-FIXED-ATOMIC and state it is NP-complete.

Let a monotone 3-CNF instance have variables v_1,...,v_n and clauses C_t=(v_i OR v_j OR v_k), with the goal that exactly one variable in every clause is true.

Create species
  Lambda={A} union {X_j,X'_j : j=1,...,n}.

For every variable j add
  X_j -> X'_j.                                      (R1_j)

For every clause C_t=(v_i,v_j,v_k) add
  7 A -> X_i + X_j + X_k.                          (R2_t)
The product is a multiset: if a variable occurs more than once in a clause, its species appears with the same stoichiometric multiplicity. Under the usual distinct-variable 3-CNF convention all product coefficients are 1; either way every coefficient is bounded by 7.

The construction is polynomial and every stoichiometric coefficient is bounded by the constant 7.

### Completeness
Suppose phi is a 1-in-3 satisfying assignment. Choose Delta={A} and define scalar decompositions
  d_A=1,
  d_Xj=d_X'j=3 if phi(v_j)=true,
  d_Xj=d_X'j=2 if phi(v_j)=false.

Every nonatom has decomposition size at least 2. R1_j conserves A-count. In each clause exactly one variable is true, so the product side of R2_t contains 3+2+2=7 copies of A, matching the reactant side. The primitive-atomic occurrence condition is automatic because A is itself a species with d_A={A}. Hence the network is subset atomic.

### Soundness
Assume the constructed network is subset atomic with respect to an arbitrary nonempty atom set Delta.

**Twin exclusion.** No X_j can be an atom. If X_j in Delta, then d_Xj=e_Xj. Conservation of X_j -> X'_j forces d_X'j=e_Xj. If X'_j is molecular, this composition has l1-size 1, violating the molecular lower bound >=2. If X'_j is also atomic, Definition 6 requires d_X'j=e_X'j, a distinct unit vector. Contradiction either way. The same argument excludes X'_j.

Thus Delta contains none of the twins. A is the only remaining species and Delta is nonempty, so Delta={A}. Therefore d_A=1 and R1_j gives d_Xj=d_X'j.

For each variable define
  x_j=d_Xj-2 >=0 integer.

For every clause occurrence triple (i,j,k), conservation of 7A -> X_i+X_j+X_k, with repeated indices interpreted stoichiometrically, gives
  d_Xi+d_Xj+d_Xk=7,
hence
  x_i+x_j+x_k=1.                                   (*)

Thus every variable appearing in a clause has x_j in {0,1}; set phi(v_j)=x_j for such variables and assign arbitrary truth values to variables appearing in no clause. Equation (*) says exactly one literal is true in every clause. Therefore the monotone formula is 1-in-3 satisfiable.

Hence
  MONOTONE-1-IN-3-SAT <=p SUBSET-ATOMIC.

Together with the published NP upper bound, SUBSET-ATOMIC is NP-complete.

## Strong NP-hardness
The source problem is combinatorial, and every numerical stoichiometric coefficient in the constructed CRN is the constant 1 or 7. Under the same "reasonable and concise" numeric-encoding convention used by Doty–Zhu to obtain strong NP-hardness for SUBSET-FIXED-ATOMIC, this reduction establishes strong NP-hardness. Thus SUBSET-ATOMIC is strongly NP-complete.

## Why the original fixed-atom reduction did not already prove this
Doty–Zhu explicitly note that their SUBSET-FIXED-ATOMIC construction remains subset atomic under unintended atom sets, so removing Delta from the input breaks their soundness argument. Here, every variable species is paired with an isomeric twin. The equality reaction excludes both members of every pair from *any* valid atom set, leaving only A. This directly eliminates the atom-set indeterminacy identified in Conjecture 26.

## Red-team checklist
1. Journal Definition 6 checked directly: subset atomicity requires primitive atomicity, atom species to have their own unit decompositions, and nonatoms to have l1-size >=2.
2. Twin exclusion is valid for arbitrary multi-atom Delta and does not depend on F01.
3. Isomerization reactions are legal CRN reactions under journal Definition 1 and are discussed explicitly by the authors.
4. Clause conservation is componentwise. Once Delta={A}, it is the scalar equality 7=d_Xi+d_Xj+d_Xk.
5. Variables absent from all clauses do not matter to satisfiability and need not have binary x_j.
6. Constant coefficients avoid pseudo-polynomial numeric growth.
7. Full forward-citation novelty audit remains required; current targeted searches found the 2018 conjecture and later works citing the paper, but no resolution.
