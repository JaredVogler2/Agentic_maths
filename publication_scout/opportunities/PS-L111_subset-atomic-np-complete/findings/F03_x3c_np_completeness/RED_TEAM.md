# Hostile audit — F03 X3C reduction

Verdict: **SURVIVES INTERNAL ADVERSARIAL REVIEW**, subject to external bibliography/expert review.

1. **Could an unintended atom X_j or X'_j rescue a NO instance?** No. F01 reduces any witness to a singleton witness. R1 gives equality of the two singleton decomposition counts. If either twin is the atom its count is 1; the other is not the atom yet also has count 1, violating the >=2 molecular-size axiom.
2. **Could Delta have several atoms and evade the twin argument?** F01 is exactly what closes this loophole: every nonempty subset of a valid atom set is itself a valid atom set, so choose any one atom and obtain a singleton witness.
3. **Does the element equation encode exact cover rather than merely fractional/multicover?** With A=1, d_Xj>=2 integer. Set x_j=d_Xj-2. Each element equation is sum incident x_j=1. Nonnegative integrality makes every incident x_j binary and exactly one selected per element. Since every S_j is a 3-set, selected sets are pairwise disjoint on U and cover U.
4. **Unused set species?** Every X_j corresponds to a 3-set and therefore appears in three element reactions; no unconstrained set variable exists.
5. **Uncovered elements?** Such X3C instances are immediate NO and can be mapped to a fixed NO CRN, or the reduction can be stated on the standard restricted X3C promise that every element occurs at least once.
6. **Atom usage?** In the constructed YES witness every X_j and X'_j contains 2 or 3 copies of A, so A appears in molecular species.
7. **Reaction legality?** Both reaction types have nonempty reactant and product complexes; stoichiometries are nonnegative integers. Isomerizations are explicitly part of the source paper's CRN discussion.
8. **Certificate size?** YES witness entries are only 1,2,3. Reduction coefficients are <=2m+1.
9. **Novelty collision search (2026-10-04):** targeted searches for SUBSET-ATOMIC NP-complete / Conjecture 26 / singleton subset atomicity returned the Doty-Zhu source and restatements, not a later proof. This is encouraging, not a substitute for specialist forward-citation review.

F03 no longer depends on F01: the twin gadget excludes its species directly even when the starting atom set has multiple atoms. F01 remains a separate structural theorem.
