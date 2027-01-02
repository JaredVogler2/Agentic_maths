# STATUS

**Ladder:** 8 — NOVELTY_REAUDITED / candidate resolution of Doty–Zhu journal Conjecture 26

## Frozen claim
Unrestricted SUBSET-ATOMIC is NP-complete. Under the same concise numeric-encoding convention used by Doty–Zhu, the constant-bounded construction also yields strong NP-completeness.

Canonical finding: `findings/F04_monotone_1in3_np_completeness/`.

F04 reduces directly from the same MONOTONE-1-IN-3-SAT source used by Doty–Zhu. Twin reactions `X_i -> X'_i` exclude every twin from any arbitrary atom set. Since `A` is the only other species, every valid witness has `Delta={A}`. Each clause is represented by `7A -> X_i+X_j+X_k` (with stoichiometric multiplicity for repeated occurrences); after `x_i=d_Xi-2`, conservation is exactly the one-in-three equation.

## Verification completed
- journal Definition 3/6, Corollary 13, Section 5.2 source problem and Conjecture 26 checked directly;
- proof is independent of F01 singleton collapse;
- hostile arbitrary-Delta proof audit: SURVIVES;
- exhaustive standard-library check of all 1,042 clause families on 3–5 variables: 493 YES / 549 NO / zero mismatches;
- separate arbitrary-Delta MILP falsification route directly encodes the journal axioms rather than assuming the twin lemma;
- discovery-specific 2026 novelty re-audit across exact DOI/title/term search, semantic academic search, later citing literature and author-page review found no later resolution in the bounded audit;
- one-command publication verification and GitHub Actions workflow added.

## Definition fidelity
The journal primitive-atomic occurrence condition requires every atom to occur in the decomposition of some species. In subset atomicity the atom species itself has its required unit decomposition, so this condition is automatic; the journal problem does not add a separate requirement that an atom appear in a molecule.

## Superseded route
The historical X3C/RX3C F03 folder is retained only for provenance. F04 is the canonical proof.

## Packaging checkpoint — 2026-10-05

Non-CI publication packaging is complete: canonical manuscript, harvest, expert-review packet, venue-fit note, frozen manifest file set/generator, and SHA-256 review manifest. Historical F01/FPT drafts are marked superseded. This does not change the ladder: Level 9 still requires a green clean-checkout GitHub Actions run. The owner reports the current empty-step failures are likely due to exhausted GitHub Actions minutes/quota; treat them as quota-blocked/not executed rather than verifier failures. Independent human proof/priority review remains mandatory before external submission.

## Next gates
9. Clean-checkout GitHub Actions publication gate green.
10. Freeze bibliography, hashes, manuscript and review packet.
11. `EXPERT_REVIEW_READY` when autonomous packaging is complete; human specialist proof/priority review is then the next substantive step.

No public submission, priority claim, or external outreach is authorized by this status.


2026-10-04 top-50 pass 3: strengthened the parameterized result: SUBSET-ATOMIC is FPT parameterized by stoichiometric nullity k=dim_Q ker M, via singleton collapse, Smith/Hermite normal form, and fixed-dimensional ILP. Targeted web search found no direct parameterized/nullity treatment; specialist novelty audit remains required.
