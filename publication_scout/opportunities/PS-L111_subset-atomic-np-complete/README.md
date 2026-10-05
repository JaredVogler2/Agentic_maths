# PS-L111 — Strong NP-completeness of unrestricted SUBSET-ATOMIC

**Field:** theoretical chemical reaction networks / computational complexity
**Track:** P
**Status:** active high-value signal
**Level:** 8 — NOVELTY_REAUDITED
**Canonical finding:** `findings/F04_monotone_1in3_np_completeness/`
**Canonical manuscript:** `manuscript/MANUSCRIPT.md`
**Expert-review packet:** `expert_review/EXPERT_REVIEW_PACKET.md`

Doty–Zhu prove SUBSET-ATOMIC is in NP and SUBSET-FIXED-ATOMIC is strongly NP-complete, then leave the unrestricted lower bound open as journal Conjecture 26.

## Candidate resolution
For every Boolean variable create twins `X_i,X'_i` and the isomerization `X_i -> X'_i`. Conservation forces equal decompositions; if either twin were an atom, the other would either be a nonatom of forbidden size 1 or a distinct atom required to have a different unit vector. Thus all twins are excluded from every possible atom set, forcing `Delta={A}`.

For each monotone 1-in-3 clause add `7A -> X_i+X_j+X_k`, preserving literal multiplicity if an index repeats. With `x_i=d_Xi-2`, conservation is exactly the one-in-three constraint. Conversely use molecular count 3 for true and 2 for false variables.

The construction is polynomial and has constant-bounded stoichiometry (maximum coefficient 7). Together with the published NP upper bound this gives NP-completeness and supports the strong-NP-completeness strengthening under the source paper's encoding convention.

## Verification
- exact journal statement and source problem checked;
- hostile proof audit survives;
- 1,042 exhaustive formula families checked with zero mismatch;
- separate arbitrary-Delta MILP checker directly encodes journal subset atomicity;
- bounded current novelty audit found no later resolution;
- publication CI gate installed; clean-checkout run is next.

F01 singleton collapse is a separate structural theorem and is not needed for F04.


## Publication packaging status — 2026-10-05

The canonical review package now includes `HARVEST.md`, `manuscript/MANUSCRIPT.md`, an expert-review packet, venue-fit note, and a frozen manifest file list plus SHA-256 manifest generator. Historical F01/FPT manuscript drafts are retained for provenance but are explicitly superseded by the F04 NP-completeness manuscript.

The ladder remains **Level 8**. PR #209's PS-L111 publication workflow was retried and again did not execute any step; the repository index workflow behaved the same way. The owner reports that the likely cause is exhausted **GitHub Actions minutes/quota**. That diagnosis is consistent with the empty-step jobs but is not independently visible through the connector. Treat the runs as **quota-blocked / not executed**, not as verifier failures. A green clean-checkout run is still required for Level 9. The review-package file set is now frozen in `verification/manifest.sha256`; any later change to a listed file must regenerate the manifest. A green clean-checkout Actions run is still required before Level 9.
