# Hostile referee audit — F04

**Verdict:** SURVIVES INTERNAL ADVERSARIAL REVIEW. This is not a substitute for an independent human expert.

## 1. Does the reduction solve the unrestricted problem rather than the fixed-atom variant?
Yes. Delta is not supplied. The proof begins from an arbitrary nonempty valid atom set Delta and derives Delta={A}. This is the exact missing step identified by Doty–Zhu.

## 2. Can both twins be atoms?
No. If X_j is atomic then d_Xj=e_Xj. Conservation of X_j->X'_j forces d_X'j=e_Xj. If X'_j is also atomic, Definition 6 instead requires d_X'j=e_X'j. The two basis vectors are distinct. If X'_j is not atomic, its l1 norm is 1 and violates the >=2 requirement. The same argument excludes X'_j first.

## 3. Can a different species besides A be an atom?
The constructed species set contains only A and the twins. Every twin is excluded. Nonemptiness of Delta therefore forces Delta={A}.

## 4. Does reaction conservation really impose equality of twin decompositions?
Yes. For the isomerization X_j->X'_j, componentwise atom conservation is exactly d_Xj=d_X'j.

## 5. Can clause molecular counts exceed 3 and still satisfy a clause?
No. Each nonatom count is an integer >=2 and three counts sum to 7. Therefore every participating count is in {2,3}, with exactly one 3.

## 6. Are Boolean variables globally consistent across clauses?
Yes. A variable has a single species pair and therefore one global d_Xj. Its truth value x_j=d_Xj-2 is shared by every clause in which it occurs.

## 7. What about variables absent from all clauses?
They are irrelevant to satisfiability. Their molecular counts can be any integer >=2; the Boolean assignment may choose them arbitrarily.

## 8. Does the proof rely on the singleton-collapse theorem F01?
No. F04 derives Delta={A} directly. A flaw in F01 would not affect F04.

## 9. Did the earlier mistaken "atom must occur in a molecule" paraphrase contaminate the proof?
No. F04 uses the actual journal conditions. Primitive atom occurrence is automatic because d_A=e_A. All affected internal prose was corrected.

## 10. Is the source problem appropriate?
Doty–Zhu themselves use MONOTONE-1-IN-3-SAT in Section 5.2 as an NP-complete source problem. The reduction therefore requires no extra complexity-theory source beyond the paper's own setup.

## 11. Is strong NP-hardness justified?
The reduction contains only constant-bounded coefficients (at most 7). The journal paper infers strong NP-hardness for its fixed-atom reduction from bounded coefficients under the same concise encoding convention. F04 has the same property. The headline can conservatively say NP-complete if a referee prefers avoiding the strengthening; the conjecture is resolved either way.

## 12. Could the reduction be empty or degenerate?
A formula with no clauses is a YES instance and maps to a trivially subset-atomic network with Delta={A}; ordinary NP-hardness reductions may restrict to formulas containing clauses. No soundness issue arises. Duplicate clauses likewise do not matter.

## 13. Independent computational attacks
- Exhaustive Boolean-vs-molecular equivalence over every distinct monotone 3-clause family on 3–5 variables: 1,042 formulas, zero mismatches.
- Separate MILP encoding of Definition 6 enumerated every nonempty atom set for all formulas through four variables plus 150 deterministic five-variable formulas; zero mismatches and no unintended atom-set rescue.

## Remaining external risks
1. A later publication may already resolve Conjecture 26 under different terminology.
2. A specialist may identify a definition nuance or encoding convention missed here.
3. The strong-NP-complete strengthening deserves a complexity-theory wording check even though ordinary NP-completeness is unaffected.

## 14. What if a clause repeats a variable?
No extra restriction is needed. Reaction products are multisets, so a clause such as (v_i,v_i,v_j) is encoded as 7A -> 2X_i+X_j. After x_l=d_Xl-2, conservation becomes 2x_i+x_j=1, exactly counting the three literal occurrences. This also preserves constant-bounded stoichiometry (maximum coefficient 7).
