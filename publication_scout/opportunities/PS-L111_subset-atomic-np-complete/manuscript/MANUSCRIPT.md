# The complexity of subset-atomic chemical reaction networks

**Working manuscript — proposed result pending independent human proof review and bibliographic confirmation.**

## Abstract

Doty and Zhu proved that SUBSET-ATOMIC belongs to NP and that SUBSET-FIXED-ATOMIC is strongly NP-complete, while leaving the complexity of unrestricted SUBSET-ATOMIC open as Conjecture 26. We give a direct reduction from MONOTONE-1-IN-3-SAT. For every Boolean variable we introduce twin species linked by an isomerization. Conservation across the isomerization prevents either twin from belonging to any valid atom set, forcing the only possible atom species to be a distinguished species A. A clause is encoded by a reaction of the form 7A -> X_i + X_j + X_k. Subtracting the mandatory molecular baseline of two atoms from each variable species turns conservation into the one-in-three equation. The construction uses only constant stoichiometric coefficients. Together with the published NP upper bound, this gives NP-completeness of unrestricted SUBSET-ATOMIC and, under the same concise numeric-encoding convention used in the source paper, a strong-NP-completeness strengthening.

A separate structural lemma shows that any subset-atomic witness can be contracted to any nonempty subset of its atom set. The hardness proof does not depend on that lemma.

## 1. Problem and definitions

Let C=(Lambda,R) be a chemical reaction network. We use the subset-atomic definitions from the journal version of Doty and Zhu.

For a nonempty atom set Delta subseteq Lambda, every species S has a nonzero vector d_S in N^Delta. Reaction conservation requires every reaction to conserve each atom coordinate. For each atom A in Delta, d_A is the corresponding unit vector e_A. Every nonatom S notin Delta has total molecular size ||d_S||_1 >= 2.

The source paper proves SUBSET-ATOMIC is in NP and proves strong NP-completeness when Delta is supplied as part of the instance. It leaves the unrestricted problem as Conjecture 26.

The exact source wording, definition correspondence and caveats are recorded in:
- `findings/F04_monotone_1in3_np_completeness/STATEMENT_FIDELITY.md`;
- `findings/F04_monotone_1in3_np_completeness/NOVELTY_AUDIT_20261005.md`.

## 2. Twin exclusion

### Lemma 1 — twin exclusion

Suppose the network contains an isomerization X -> X'. In every subset-atomic witness, neither X nor X' can be an atom.

### Proof

Conservation across X -> X' gives d_X=d_X' coordinatewise.

Assume X is an atom. Then d_X=e_X. Hence d_X'=e_X. If X' is a nonatom, its molecular size is one, contradicting the requirement ||d_X'||_1>=2. If X' is also an atom, its decomposition is required to be its own distinct unit vector e_X', again a contradiction. The same argument with X and X' exchanged excludes X'. □

The point of the gadget is that it excludes a species from **every possible atom set** without prescribing that atom set in advance.

## 3. Reduction from MONOTONE-1-IN-3-SAT

Take an instance with variables v_1,...,v_n and monotone clauses. Construct the species set

Lambda = {A} union {X_j,X'_j : 1<=j<=n},

where A is a distinguished species.

For each variable add the isomerization

X_j -> X'_j.                                                    (1)

For each clause containing variables v_i,v_j,v_k add

7A -> X_i + X_j + X_k.                                         (2)

If a source convention permits repeated occurrences, the product side is interpreted with the corresponding stoichiometric multiplicity. The intended source-problem convention must be confirmed in final bibliography review; the reduction is already coded with multiplicity preservation.

The construction is polynomial in the formula size and every stoichiometric coefficient is at most 7.

## 4. Correctness

### Lemma 2 — completeness

If the Boolean formula has a one-in-three satisfying assignment, the constructed CRN is subset atomic.

### Proof

Choose Delta={A} and d_A=1. For every variable set

d_Xj=d_X'j=3 if v_j is true,
d_Xj=d_X'j=2 if v_j is false.

Every isomerization conserves atom count. Every clause has exactly one true variable, so its product count is 3+2+2=7 and reaction (2) conserves atom count. All nonatoms have molecular size at least two. □

### Lemma 3 — soundness

If the constructed CRN is subset atomic, the Boolean formula is one-in-three satisfiable.

### Proof

By Lemma 1, no X_j or X'_j can belong to the atom set. Since A is the only remaining species, every valid witness must have Delta={A}.

Write d_j=d_Xj=d_X'j and x_j=d_j-2. Then x_j is a nonnegative integer. Clause conservation gives

d_i+d_j+d_k=7,

and therefore

x_i+x_j+x_k=1.                                                  (3)

For each variable appearing in a clause, (3) forces x_j in {0,1}. Set v_j=true exactly when x_j=1. Equation (3) then says every clause has exactly one true variable. Variables absent from all clauses may be assigned arbitrarily. □

## 5. Complexity consequence

### Theorem 4 — NP-completeness

SUBSET-ATOMIC is NP-hard.

### Proof

The construction above is a polynomial-time many-one reduction from MONOTONE-1-IN-3-SAT, with Lemmas 2 and 3 establishing equivalence. □

Doty and Zhu prove SUBSET-ATOMIC belongs to NP. Therefore SUBSET-ATOMIC is NP-complete.

### Corollary 5 — strong NP-completeness, encoding-qualified

The reduction uses only constant stoichiometric coefficients, with maximum coefficient 7. Under the same reasonable/concise numeric-encoding convention used by Doty and Zhu for their strong-hardness discussion, the reduction is strongly NP-hard. Together with NP membership, this yields the corresponding strong-NP-completeness strengthening.

This corollary should retain its encoding qualifier until an independent specialist verifies the source convention.

## 6. Separate structural result

A separate result in this project states that if a CRN is subset atomic with respect to Delta, then it remains subset atomic with respect to every nonempty Delta' subseteq Delta after mapping removed atoms into multiple copies of one retained atom. In particular every subset-atomic CRN admits a singleton-atom witness.

This observation is not used in Theorem 4. Keeping the proofs independent is important: the NP-hardness result stands or falls on the twin-exclusion reduction, not on the atom-set contraction lemma.

## 7. Verification

The theorem is symbolic and does not depend on computation. Computation is used only as falsification support.

The current repository includes:
- a standard-library exhaustive checker covering 1,042 formula families with 493 satisfiable and 549 unsatisfiable cases and zero equivalence failures;
- a separate MILP implementation that directly enumerates candidate atom sets under the journal definition rather than preprocessing with Lemma 1;
- a negative control that changes the clause coefficient from 7 to 6 and is required to produce a mismatch;
- a one-command publication verification script.

The hostile proof audit and statement-fidelity audit are in the canonical F04 finding folder.

The clean-checkout GitHub Actions gate has not yet passed because the relevant jobs have repeatedly executed no workflow steps. The owner reports the likely cause is exhausted GitHub Actions minutes/quota. This is treated as a quota-blocked/non-executed CI gate, not as negative verification evidence.

## 8. Novelty status and limitations

A discovery-specific 2026 audit found the Doty–Zhu source paper and later literature using its atomicity framework, but found no later paper claiming unrestricted SUBSET-ATOMIC NP-hardness/NP-completeness.

This is **not** an exhaustive priority certificate. Before public submission:
1. a specialist should independently rederive the proof from the journal definition;
2. the forward citation graph of the 2018 source should be checked using specialist databases/current literature;
3. the exact MONOTONE-1-IN-3-SAT source convention should be confirmed;
4. the strong-NP wording should be checked against the source paper's encoding convention.

The result should be described externally as a proposed resolution pending independent review until those checks are complete.

## 9. Reproducibility

Canonical files:
- `findings/F04_monotone_1in3_np_completeness/THEOREM.md`
- `findings/F04_monotone_1in3_np_completeness/RED_TEAM.md`
- `findings/F04_monotone_1in3_np_completeness/STATEMENT_FIDELITY.md`
- `findings/F04_monotone_1in3_np_completeness/NOVELTY_AUDIT_20261005.md`
- `verification/SPEC.md`
- `verification/check_f04_monotone_equivalence.py`
- `verification/check_f04_arbitrary_delta_milp.py`
- `verification/verify_publication.sh`

The final review snapshot should include a SHA-256 manifest generated after the manuscript/package is frozen.

## 10. Provenance / AI disclosure draft

This research was developed in an AI-assisted workflow under the direction of Jared Vogler. AI systems contributed to mathematical exploration, proof drafting, adversarial review, code generation and manuscript drafting. As of this working version, the mathematical proof has not yet received independent human specialist review. Final authorship, acknowledgements and disclosure wording must follow actual scholarly contributions and the policy of the eventual venue.
