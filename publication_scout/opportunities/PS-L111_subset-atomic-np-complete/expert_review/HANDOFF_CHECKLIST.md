# PS-L111 expert-review handoff checklist

## C0 — contribution harvest
- [x] Headline: unrestricted SUBSET-ATOMIC NP-complete / candidate strong NP-complete — F04.
- [x] Secondary structural theorem: atom-set contraction / singleton-collapse — F01.
- [x] Contribution harvest recorded in `HARVEST.md`; F04 NP-completeness is the headline publication unit.
- [ ] Decide after expert review whether F01 belongs in the same short note or a separate lemma/appendix.

## C1 — source/state read
- [x] Doty–Zhu journal definitions, NP upper bound, fixed-atom hardness and Conjecture 26 re-read.
- [x] Current opportunity files and verification artifacts reviewed.
- [ ] Specialist citation-graph forward-citation review.

## C2 — headline frozen
- [x] Conservative headline: SUBSET-ATOMIC is NP-complete.
- [x] Strong-NP-complete strengthening clearly separable.

## C3 — hostile proof attack
- [x] RED_TEAM.md.
- [x] Definition correction recorded.
- [x] F04 made independent of F01.

## C4/C5 — computational dependency and checker
- [x] Proof has no computational dependency.
- [x] Supplementary definition-level SPEC.md.
- [x] Exhaustive standard-library finite checker.
- [x] Separate arbitrary-Delta MILP falsification implementation executed.
- [x] Review-package file set and SHA-256 manifest generator staged in `verification/manifest_files.txt` and `verification/make_manifest.py`.
- [x] Frozen SHA-256 review manifest prepared in `verification/manifest.sha256`; `verification/verify_publication.sh` checks it before the mathematical checkers. Any listed-file change requires regeneration.

## C6 — clean-checkout gate
- [x] One-command repository verification gate and CI workflow added.
- [ ] Clean-checkout CI run green on a commit where the workflow is already present on `main`.

## Novelty
- [x] Discovery-specific targeted audit.
- [ ] Exhaustive forward-citation audit / specialist bibliography review.
- [ ] Independent expert confirms no known result.

## Manuscript
- [x] Canonical submission-shaped NP-completeness manuscript: `manuscript/MANUSCRIPT.md`.
- [x] Expert-review packet complete: `expert_review/EXPERT_REVIEW_PACKET.md`.
- [x] Venue-fit routing note complete: `expert_review/VENUE_FIT.md`.
- [ ] Bibliography normalized and theorem numbering finalized.
- [ ] Human authorship / AI disclosure / venue decision.

## Current ladder
Level 8 is justified internally by the complete proof, statement-fidelity/adversarial checks, and discovery-specific novelty re-audit. Non-CI publication packaging and the review-package SHA-256 freeze were completed on 2026-10-05. The audit found no collision but is not a public priority certificate. Level 9 still waits on a green clean-checkout CI run; PR #209 was retried and again executed no workflow step. The owner reports the likely cause is exhausted GitHub Actions minutes/quota, so this is recorded as quota-blocked/not executed rather than a verifier failure. Independent human proof and citation review remains required before public submission.
