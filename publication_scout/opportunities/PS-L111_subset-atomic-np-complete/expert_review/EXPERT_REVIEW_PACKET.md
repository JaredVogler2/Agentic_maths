# PS-L111 expert review packet — unrestricted SUBSET-ATOMIC

Date: 2026-10-05

Status: **proposed result pending independent human proof review and bibliographic confirmation.** It is not peer reviewed and no public priority claim is made.

## 1. Exact claim

The proposed headline result is:

> **Theorem.** Unrestricted SUBSET-ATOMIC, in the sense of Doty–Zhu's journal definition, is NP-complete.

The reduction uses only constant stoichiometric coefficients (maximum 7). Under the same concise numeric-encoding convention used by the source paper, the repository also records a strong-NP-completeness strengthening. Please treat that strengthening as encoding-qualified until checked independently.

## 2. Why the problem was open

Doty and Zhu prove:
- SUBSET-ATOMIC is in NP;
- SUBSET-FIXED-ATOMIC is strongly NP-complete;
- unrestricted SUBSET-ATOMIC is left as Conjecture 26.

The difficulty is that once the atom set is not supplied, a reduction designed for a fixed atom set may admit unintended atom choices.

## 3. New mechanism

For each Boolean variable v_j create twins X_j and X'_j with reaction

X_j -> X'_j.

Conservation gives equal molecular decompositions. If either twin were an atom, the other would be forced either to be a nonatom of molecular size one or a distinct atom with the wrong unit decomposition. Thus neither twin can belong to any valid atom set.

With a single additional species A, this forces the atom set to be exactly {A}.

Each monotone one-in-three clause is represented by

7A -> X_i + X_j + X_k.

Write d_j for the A-count of a twin pair and x_j=d_j-2. Conservation becomes

x_i+x_j+x_k=1,

so each clause has exactly one true variable. Conversely assign molecular count 3 to true variables and 2 to false variables.

## 4. Proof dependency

The NP-hardness proof is self-contained apart from:
- NP-completeness of the stated source problem;
- Doty–Zhu's published NP-membership result and definitions.

It does **not** depend on the project's earlier singleton-collapse theorem.

## 5. What we want the reviewer to attack

Please try to falsify the result rather than merely confirm it.

1. **Definition fidelity.** Does the network construction satisfy exactly the journal version of subset atomicity?
2. **Twin lemma.** Is there any admissible atom-set/decomposition case in which X or X' survives the isomerization?
3. **Clause equation.** Does 7A -> X_i+X_j+X_k yield exactly one-in-three after all molecular lower-bound constraints are applied?
4. **Source convention.** Is the precise MONOTONE-1-IN-3-SAT variant used here the same source problem intended by Doty–Zhu? If repeated variable occurrences are disallowed there, does anything in the proof need changing?
5. **Complexity.** Is the reduction polynomial under the source paper's input encoding?
6. **Strong hardness wording.** Does constant-bounded stoichiometry justify the strong-NP strengthening exactly as stated?
7. **Prior art.** Has Conjecture 26 been resolved since 2018 under different terminology?
8. **Related structural lemma.** If reviewing F01 as well, is the atom-set contraction argument valid under every clause of the journal definition?

A useful review identifies the first invalid inference, missing case, source mismatch or prior-art collision. If none is found, please record what was independently checked.

## 6. Evidence already in the repository

- journal statement/definition fidelity memo;
- hostile proof audit;
- exhaustive standard checker: 1,042 formulas, zero mismatches;
- separate arbitrary-Delta MILP checker;
- coefficient-6 negative control;
- targeted 2026 novelty re-audit;
- canonical manuscript.

These are correlated AI-generated checks, not a substitute for independent human review.

## 7. Current infrastructure caveat

The clean-checkout Actions workflow is present on main. PR #209 was created only to exercise it after installation.

Actions run 37279065049 was retried on 2026-10-05 and again did not execute any step; repository index run 37279064833 behaved the same way. The owner reports that the likely cause is exhaustion of the account's GitHub Actions minutes/quota. That is consistent with the empty-step jobs, but billing/quota state is not independently readable through the connector. These runs are therefore recorded as **quota-blocked / not executed**, not verifier failures. The internal ladder remains level 8 until a green clean-checkout run exists.

## 8. Recommended reading order

1. `manuscript/MANUSCRIPT.md`
2. `findings/F04_monotone_1in3_np_completeness/THEOREM.md`
3. `findings/F04_monotone_1in3_np_completeness/STATEMENT_FIDELITY.md`
4. `findings/F04_monotone_1in3_np_completeness/RED_TEAM.md`
5. `findings/F04_monotone_1in3_np_completeness/NOVELTY_AUDIT_20261005.md`
6. `verification/SPEC.md`
7. Optional: F01 singleton-collapse theorem and hostile audit.

## 9. Reproduction

From a clean checkout, once GitHub Actions is healthy:

```sh
bash publication_scout/opportunities/PS-L111_subset-atomic-np-complete/verification/verify_publication.sh
```

Expected end marker:

```
PS-L111 / F04 publication verification PASS
```

The final frozen review package should additionally check a SHA-256 manifest.

## 10. Known limitations

- no independent human specialist has yet checked the proof;
- no exhaustive MathSciNet/zbMATH/Scholar-equivalent forward-citation review has yet been completed by a domain specialist;
- the strong-NP strengthening needs an explicit source-encoding check;
- the clean-checkout CI run is currently blocked, likely by exhausted GitHub Actions minutes/quota as reported by the owner;
- all current proof, code and adversarial reviews are AI-assisted/correlated evidence.

## 11. Reviewer profile

The first reviewer should ideally be a theoretical computer scientist or molecular-computation/CRN researcher comfortable with reductions and Doty–Zhu's atomicity definitions. A second reviewer should focus on bibliography/priority rather than proof mechanics.

The source-paper authors and researchers who have cited/worked directly on atomic CRN complexity are natural candidates, but current affiliation and public professional contact information must be independently verified under the repository's researcher-discovery policy before any automated outreach.

## 12. Authorship / disclosure

Jared Vogler directed the research program and discovery workflow. AI systems contributed to exploration, proof drafting, verification code, adversarial review and manuscript drafting. No honorary authorship should be offered. Any collaborator/lead author must make a genuine scholarly contribution, and final AI-use disclosure must follow the target venue's policy.
