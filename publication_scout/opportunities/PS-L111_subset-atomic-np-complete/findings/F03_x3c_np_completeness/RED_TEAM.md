# Hostile audit — F03 Monotone-1-in-3-SAT reduction

**Verdict:** SURVIVES INTERNAL ADVERSARIAL REVIEW after journal-definition correction.

1. **Arbitrary multi-atom escape?** No. For each twin reaction X_i -> X'_i, conservation requires d_Xi=d_X'i as vectors over Delta. If X_i were atomic, d_Xi=e_Xi. If X'_i were molecular, this forces forbidden l1-size 1; if X'_i were atomic, subset atomicity requires the distinct basis vector e_X'i. Symmetry excludes X'_i. Thus no twin is in Delta.
2. **Could Delta be empty?** No; subset atomicity requires a nonempty atom set. With all twins excluded, Delta={A}.
3. **Molecular atom-use condition?** Satisfied. Once Delta={A}, every twin is molecular and has d>=2, hence A occurs in molecular compositions. This matches the journal IP constraint sum_{S in Lambda\Delta} d_S(A)>=1.
4. **Clause correctness?** 7A -> X_i+X_j+X_k becomes d_i+d_j+d_k=7. With x_l=d_l-2>=0 integer, this is exactly x_i+x_j+x_k=1, hence exactly one x is 1.
5. **Global variable consistency?** A variable has one pair X_i,X'_i shared across every clause occurrence, so its x_i is global across the formula.
6. **Variables absent from clauses?** They do not affect satisfiability. Their twin counts may exceed 3, but the extracted Boolean assignment can set them arbitrarily; all variables appearing in a clause are forced to x_i in {0,1}.
7. **Repeated variables inside a clause?** State the reduction from the standard NP-complete monotone 1-in-3-SAT restriction with three distinct variables per clause; this is the convention used in standard hardness references. If desired, add a preprocessing sentence or explicit citation.
8. **Reaction legality?** Both reaction types are valid CRN reactions with nonnegative integer stoichiometry. The source paper explicitly uses reactions with three-product clauses and isomerization-style species transformations.
9. **Strong hardness wording?** The constructed numerical coefficients are constants 1 and 7. Use the same 'reasonable and concise encoding' convention as Doty-Zhu Corollary 5.6.
10. **Novelty:** current targeted searches recover the original conjecture and later restatements but no resolution. This is not yet a complete forward-citation audit.

The reduction is independent of F01. F01 should be reviewed separately as a structural theorem.
