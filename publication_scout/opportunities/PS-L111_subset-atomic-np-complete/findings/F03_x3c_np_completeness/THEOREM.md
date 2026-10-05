# F03 — Unrestricted SUBSET-ATOMIC is strongly NP-complete (candidate proof)

**Status:** candidate resolution of Doty–Zhu Conjecture 5.9 / journal Conjecture 7.2. Internally derived 2026-10-05; requires independent expert and forward-citation review before public claim.

## Theorem
SUBSET-ATOMIC is strongly NP-complete. NP-hardness already holds for CRNs whose reactions are only:

1. twin-species isomerizations `X_i -> X'_i`; and
2. clause reactions `7 A -> X_i + X_j + X_k`.

Membership in NP is Doty–Zhu, Corollary 5.4.

## Reduction from Monotone-1-in-3-SAT
Use exactly the NP-complete language defined by Doty–Zhu in Section 5.2: a monotone 3-CNF over variables `v_1,...,v_n`, asking whether each clause can have exactly one true variable. The degenerate input with no variables is decidable immediately and can be mapped to a fixed YES or NO CRN as appropriate; hence assume n>=1 without loss of NP-hardness.

Create species
`
Lambda = {A} union {X_i, X'_i : i=1,...,n}.
`

For each variable `v_i`, add the isomerization
`
X_i -> X'_i.                                      (R1_i)
`

For each clause `(v_i OR v_j OR v_k)`, add
`
7 A -> X_i + X_j + X_k.                           (R2_c)
`

The construction is polynomial and every stoichiometric coefficient is either 1 or 7.

### Completeness
Assume a 1-in-3 satisfying assignment phi. Choose atom set `Delta={A}` and define scalar A-counts
`
d_A = 1,
d_Xi = d_X'i = 3  if phi(v_i)=True,
d_Xi = d_X'i = 2  if phi(v_i)=False.
`
Every nonatom has at least two atoms. Because n>=1, the twin species are molecules containing A, so the journal's molecular atom-use condition is satisfied. Each R1_i conserves atom count. Each clause has exactly one true variable, so every R2_c has product atom count
`
3 + 2 + 2 = 7,
`
equal to the reactant count. Hence the constructed CRN is subset atomic.

### Soundness
Assume the constructed CRN is subset atomic with respect to an arbitrary nonempty atom set Delta.

No twin species can be an atom. Suppose `X_i in Delta`. Then subset atomicity requires `d_Xi=e_Xi`. Conservation of R1_i forces `d_X'i=e_Xi`.

- If `X'_i notin Delta`, then `||d_X'i||_1=1`, contradicting the requirement that every nonatom have decomposition size at least 2.
- If `X'_i in Delta`, subset atomicity instead requires `d_X'i=e_X'i`, a different unit vector.

Thus `X_i notin Delta`; the symmetric argument excludes `X'_i`. Since Delta is nonempty and A is the only remaining species,
`
Delta={A}.
`

Therefore all decompositions are scalar A-counts with `d_A=1` and `d_Xi=d_X'i>=2`. Define
`
x_i = d_Xi - 2 in Z_{≥0}.
`
For each clause reaction R2_c,
`
d_Xi + d_Xj + d_Xk = 7,
`
so
`
x_i + x_j + x_k = 1.                              (*)
`
Nonnegative integrality implies exactly one of `x_i,x_j,x_k` equals 1 and the other two equal 0. Define `phi(v_i)=True` iff `x_i=1`; variables absent from all clauses, if any, may be assigned arbitrarily. Equation (*) makes phi a 1-in-3 satisfying assignment.

Thus
`
Monotone-1-in-3-SAT <=p SUBSET-ATOMIC.
`

Together with Doty–Zhu's NP upper bound, SUBSET-ATOMIC is NP-complete.

## Strong NP-completeness
Doty–Zhu use the same Monotone-1-in-3-SAT source to establish strong NP-hardness of SUBSET-FIXED-ATOMIC. Here the numerical data in the constructed unrestricted instance are even simpler: every reaction coefficient is the constant 1 or 7. Hence hardness cannot be due to large binary-encoded numerical parameters. Under the same reasonable concise encoding convention used in their Corollary 5.6, the reduction establishes strong NP-hardness; together with NP membership, SUBSET-ATOMIC is strongly NP-complete.

## Independence from F01
This proof does **not** require the singleton-collapse theorem F01. The twin reaction excludes both twin species directly from any arbitrary multi-atom Delta. F01 therefore remains a separate structural result rather than a dependency of the complexity proof.

## Verification and remaining gates
- Internal hostile audit: SURVIVES after arbitrary-Delta re-derivation.
- Exhaustive formula-level falsification: every nonempty monotone 3-clause formula on n<=5 variables, 1,039 formulas total; 490 YES and 549 NO; zero mismatches.
- Earlier X3C/RX3C drafts are superseded by this reduction.
- Remaining: independent proof reproduction by a fresh reviewer, exhaustive forward-citation bibliography audit, and submission-level statement/notation check against the journal version.
