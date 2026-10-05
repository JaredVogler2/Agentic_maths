# F03 — Unrestricted SUBSET-ATOMIC is NP-complete (candidate proof)

**Status:** candidate resolution of Doty–Zhu Conjecture 26. Internally derived 2026-10-04; requires independent expert/bibliographic review before public claim.

## Theorem
SUBSET-ATOMIC is NP-complete. In fact, NP-hardness holds for CRNs whose reactions are only (i) isomerizations X_j -> X'_j and (ii) reactions with one reactant species A and a product complex of unprimed X species.

Membership in NP is Doty–Zhu.

## Reduction from RRX3C
Let an RX3C instance have universe U, |U|=3q, and a collection of 3-sets S_1,...,S_m in which every element occurs in exactly three sets. This restricted exact-cover problem is NP-complete (Gonzalez 1985 and subsequent standard references).

Create species
  Lambda={A} union {X_j,X'_j : j=1,...,m}.

For each set j add the isomerization
  X_j -> X'_j.                                      (R1)

For each element e, let I(e)={j:e in S_j}. RX3C gives |I(e)|=3. Add
  7 A -> sum_{j in I(e)} X_j.                      (R2_e)

The construction is polynomial and every stoichiometric coefficient is either 1 or 7.

### YES direction
If J is an exact cover, choose singleton atom set Delta={A} and scalar decompositions
  d_A=1,
  d_Xj=d_X'j=3 if j in J,
  d_Xj=d_X'j=2 otherwise.
Every nonatom has at least two atoms. R1 conserves A-count. For R2_e, exactly one incident set is selected, so the product side has
  3 + 2(3-1)=7
A-atoms, equal to the reactant side. The primitive-atomic occurrence condition also holds automatically because A is itself a species with d_A={A}. Thus the CRN is subset atomic.

### NO/converse direction
Assume the constructed CRN is subset atomic with respect to an arbitrary nonempty atom set Delta.

No twin species can be an atom. Suppose X_j is in Delta. Then d_Xj=e_Xj. Conservation of R1 forces d_X'j=e_Xj. If X'_j is not in Delta, this vector has l1-size 1, contradicting the molecular lower bound >=2. If X'_j is in Delta, subset atomicity instead requires d_X'j=e_X'j, a different unit vector, again a contradiction. The same argument with the twins exchanged excludes X'_j. Thus Delta contains none of the twin species. Since Delta is nonempty and A is the only remaining species, Delta={A}.

Therefore d_A=1 and, from R1, d_Xj=d_X'j. Define
  x_j=d_Xj-2 >=0 integer.
For every element e, conservation of R2_e gives
  sum_{j in I(e)} d_Xj = 7,
hence
  sum_{j in I(e)} x_j = 1.                         (*)
Thus each x_j incident to any element is in {0,1}; every 3-set is incident to three elements, so every x_j is binary. Equation (*) says each element belongs to exactly one set with x_j=1. Hence {S_j:x_j=1} is an exact cover.

Therefore RX3C <=p SUBSET-ATOMIC, proving NP-hardness. Together with the known NP upper bound, SUBSET-ATOMIC is NP-complete.

## Strong NP-hardness
The reduction is from the NP-complete combinatorial problem RX3C and uses only the constant stoichiometric coefficients 1 and 7. Thus the hardness is not created by large binary-encoded coefficients; under the standard numeric-encoding convention this yields strong NP-hardness. Together with membership in NP, SUBSET-ATOMIC is strongly NP-complete even for this restricted reaction form.

## Critical dependencies / red-team targets
1. The direct twin-exclusion argument must be checked under arbitrary multi-atom Delta; F03 deliberately no longer depends on F01.
2. R1 is a legal reaction and conservation indeed forces equality of the scalar singleton decompositions.
3. RX3C preprocessing for uncovered elements must preserve polynomial reduction semantics.
4. Primitive-atomic atom-occurrence in the YES case is automatic from d_A={A}; no extra molecular-occurrence requirement exists in the journal definition.
5. Check whether empty/product restrictions or reaction conventions exclude isomerizations; Doty–Zhu explicitly discuss isomerization reactions, so R1 is within their CRN syntax.
6. Full forward-citation novelty audit remains required.
