# Statement-fidelity check — Doty–Zhu Conjecture 26

**Source checked directly:** Doty & Zhu, *Computational complexity of atomic chemical reaction networks*, Natural Computing 17 (2018), 677–691, DOI 10.1007/s11047-018-9687-9.

## Source statement
Journal Definition 11 defines SUBSET-ATOMIC as the encodings of CRNs for which there exists a nonempty atom set Delta subseteq Lambda making the CRN subset-Delta-atomic. Corollary 13 proves SUBSET-ATOMIC is in NP. Section 7 states **Conjecture 26: SUBSET-ATOMIC is NP-complete** and identifies the choices of Delta and decomposition matrix D as two sources of indeterminacy.

Journal Definition 6 requires, for a nonempty Delta subseteq Lambda:
- primitive atomicity (componentwise atom conservation and nonzero integer decompositions);
- atom species decompose to their own unit vector;
- nonatom species have l1 decomposition size at least 2.

## Fidelity verdict
F04 addresses exactly the unrestricted language: Delta is *not* supplied by the reduction. The twin reactions force any valid Delta to equal {A}; clause reactions then encode the source formula. The result therefore proves NP-hardness of the exact decision problem left open in Conjecture 26. With the paper's Corollary 13, it proves NP-completeness.

The claimed strong-NP strengthening uses the same constant-coefficient reasoning the authors use for Corollary 15. It is a strengthening of Conjecture 26, not required to answer it.

## Corrections made during fidelity audit
An earlier internal draft incorrectly paraphrased primitive atom-occurrence as requiring each atom to occur in a *molecular* species. The journal only requires occurrence in some species; for subset atomicity this is automatic from an atom's own unit decomposition. F01 and the manuscript have been corrected. F04 never depended on the stronger condition.
