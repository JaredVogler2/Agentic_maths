# The complexity of subset-atomic chemical reaction networks

## Abstract
Doty and Zhu proved that SUBSET-ATOMIC belongs to NP and that SUBSET-FIXED-ATOMIC is strongly NP-complete, and conjectured that unrestricted SUBSET-ATOMIC is NP-complete. We resolve the conjecture. A two-species isomerization gadget excludes an encoding species from every possible atom set without fixing its molecular decomposition count. Reducing MONOTONE-1-IN-3-SAT, we introduce a distinguished species A and, for every Boolean variable v_j, twin species X_j,X'_j with reaction X_j -> X'_j. Each clause (v_i,v_j,v_k) contributes 7A -> X_i+X_j+X_k. Any subset-atomic decomposition is forced to use the unique atom set {A}; after subtracting the mandatory molecular baseline two, reaction conservation is exactly the one-in-three Boolean constraint. All stoichiometric coefficients are constant. Consequently SUBSET-ATOMIC is strongly NP-complete.

A separate structural lemma shows that any subset-atomic witness can also be collapsed to any nonempty subset of its atom set, but the hardness reduction does not depend on that lemma.

## 1. Definitions
We use Doty–Zhu's journal Definitions 3 and 6. A CRN C=(Lambda,R) is subset-Delta-atomic for nonempty Delta subseteq Lambda when:
1. every species S has a nonzero integer decomposition d_S in N^Delta;
2. every reaction conserves each atom coordinate;
3. each atom A in Delta has d_A=e_A;
4. each nonatom S notin Delta has ||d_S||_1>=2.

Primitive atomicity additionally states that every atom occurs in the decomposition of some species. In the subset-atomic setting this is automatic from d_A=e_A; no separate molecular-occurrence assumption is needed.

## 2. A twin-exclusion gadget
**Lemma 1 (twin exclusion).** Suppose C contains X->X'. If C is subset atomic with respect to Delta and this reaction forces d_X=d_X', then neither X nor X' may belong to Delta.

**Proof.** If X in Delta, d_X=e_X. Conservation gives d_X'=e_X. If X' notin Delta, then ||d_X'||_1=1, violating the molecular lower bound. If X' in Delta, Definition 6 requires d_X'=e_X', distinct from e_X. Contradiction. Exchange X and X' for the other direction. □

For an isomerization X->X', conservation does force equality d_X=d_X' componentwise, so the lemma applies directly.

## 3. Reduction
Doty and Zhu's Section 5.2 uses MONOTONE-1-IN-3-SAT as an NP-complete source problem. Given variables v_1,...,v_n and monotone clauses C_t=(v_i OR v_j OR v_k), construct
  Lambda={A} union {X_j,X'_j : j=1,...,n}.

For each variable:
  X_j -> X'_j.                                      (1)

For each clause:
  7A -> X_i+X_j+X_k.                               (2)

The product is a multiset, so repeated variable occurrences are represented by the corresponding stoichiometric multiplicity. This construction is linear in the formula size and all coefficients are bounded by 7.

### Lemma 2 (completeness)
If phi is a one-in-three satisfying assignment, take Delta={A}, d_A=1, and assign both twins count 3 when v_j is true and 2 when false. Equation (1) is conserved. Every clause has product count 3+2+2=7, so (2) is conserved. Every nonatom has size at least two. Hence the CRN is subset atomic.

### Lemma 3 (soundness)
Suppose the constructed CRN is subset atomic for some nonempty Delta. Lemma 1 excludes every X_j and X'_j from Delta. Since A is the only species left, Delta={A}.

Write d_j=d_Xj=d_X'j and x_j=d_j-2>=0. Clause conservation yields
  d_i+d_j+d_k=7,
so
  x_i+x_j+x_k=1.
Thus each variable occurring in a clause has x_j in {0,1}; assign v_j=x_j. Variables absent from all clauses may be assigned arbitrarily. Each clause has exactly one true variable, so the original formula is one-in-three satisfiable. □

### Theorem 4
SUBSET-ATOMIC is NP-hard. Doty and Zhu prove SUBSET-ATOMIC is in NP. Therefore SUBSET-ATOMIC is NP-complete.

### Corollary 5 (strong NP-completeness)
All numerical reaction coefficients in the reduction are bounded by the constant 7. Doty and Zhu use the same constant-coefficient criterion, under their "reasonable and concise" encoding convention, to infer strong NP-hardness for SUBSET-FIXED-ATOMIC. The identical encoding argument applies here. Thus SUBSET-ATOMIC is strongly NP-complete.

## 4. Separate structural result
If a network is subset atomic for atom set Delta, it remains subset atomic for every nonempty Delta' subseteq Delta after mapping each removed atom to two copies of one retained atom. Hence every subset-atomic network admits a singleton-atom witness. This result removes atom-set cardinality as a source of algorithmic indeterminacy, but Theorem 4 does not depend on it.

## 5. Verification and novelty gates
- Journal Definition 6 and Conjecture 26 were re-read directly from the Natural Computing version.
- The reduction has an independent MILP falsification implementation that enumerates *all atom sets* for every monotone formula on <=4 variables and a deterministic sample on 5 variables.
- Earlier X3C/RX3C formulations are superseded by the direct MONOTONE-1-IN-3-SAT reduction.
- Current targeted web searches found the original conjecture and later works citing the paper but no published resolution. A specialist forward-citation audit remains required before external submission.
- Independent expert proof reproduction is still required before EXPERT_REVIEW_READY.
