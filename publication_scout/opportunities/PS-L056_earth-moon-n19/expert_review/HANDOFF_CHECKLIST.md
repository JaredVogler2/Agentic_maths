# PS-L056 autonomous handoff checklist

Track P. Terminal target: `EXPERT_REVIEW_READY`.

This checklist distinguishes **scientific readiness** from the final CI/freeze gate. Checked items have concrete repository evidence. Internal reviews are correlated AI verification, not independent human review.

## AUTONOMOUS

### Claim and dependency

- [x] Headline claim frozen; optional stronger claims excluded. Evidence: `manuscript/MANUSCRIPT.md`, scientific freeze `0cd567d7436bb31eacf0520ce93a6c3acb6ae28d`.
- [x] Exact local computational dependency frozen. Evidence: `verification/manifest.sha256`.
- [x] External theorem dependencies pinned and their trust boundaries stated. Evidence: manuscript §§1, 11; `verification/SPEC.md`; through-18 commit `47c8a9b928835365ae28e082f37263451a734805`; Szeider arXiv/Zenodo version.
- [x] Definition-level specification and compact checker exist. Evidence: `verification/SPEC.md`, `verification/chain_check.py`.

### Verification

- [x] Whole proof tree reconstructed from the definitions and attacked independently. Evidence: `red_team/ORDER19_CHAIN_AUDIT_2026-10-05.md`, verdict SURVIVES / no blocking logical gap.
- [x] Structural leaves (t=12,15) hostile-audited and repaired. Evidence: `red_team/T12_T15_AUDIT_2026-10-03.md`, `manuscript/T12_T15_PROOF_v2.md`, `verification/g4_check.py`.
- [x] Leaf (t=11) has complete finite coverage with different exact routes. Evidence: 299/299 primary UNSAT, 299/299 DRAT-verification records, 299 unique CEGAR cases, separate orbit checker.
- [x] Leaf (t=16) has complete final-base coverage and independent core/final-base checks. Evidence: 1,522 alpha-two + 42 alpha-three terminal bases, all zero extensions; 500,000-core SMS/geng agreement; referee report.
- [x] Cross-implementation checks and positive/negative controls exist. Evidence: findings F01/F02, referee reports, `verification/chain_check.py` (five gate-level corruption controls).
- [x] Structural/threshold/hidden-assumption audit done. Evidence: whole-chain audit §§1–9.
- [x] Reviewer-sized reconstruction path exists. Evidence: `verification/SPEC.md`, `chain_check.py`, review guide.
- [x] One-command clean-checkout gate and dedicated workflow exist. Evidence: `verification/verify_publication.sh`, `.github/workflows/ps-l056-publication.yml`.
- [ ] **Final clean-checkout GitHub Actions gate green. BLOCKED BY CURRENT ACTIONS INFRASTRUCTURE.** PR #198 runs 37251385205, 37251385303 and 37251385200, plus their retries, all failed before recording any job step or log. Contemporary unrelated workflows on PRs #194/#195/#197 show the same pre-step failure. Do not reinterpret this as mathematical failure or success.
- [ ] Exact successful Actions run ID recorded.
- [ ] Green tested commit recorded as the final verified package commit.

### Novelty and manuscript

- [x] Fresh prior-art audit by mathematical substance completed on 2026-10-05. Evidence: `literature/ORDER19_NOVELTY_AUDIT_2026-10-05.md`.
- [x] Novelty wording limited to “apparently new; specialist bibliographic confirmation required.”
- [x] Harvest completed; headline kept as one minimum publishable unit. Evidence: `HARVEST.md`.
- [x] Submission-style manuscript complete with limitations, reproducibility and AI-use draft. Evidence: `manuscript/MANUSCRIPT.md`.
- [x] Expert-review packet complete. Evidence: `expert_review/EXPERT_REVIEW_PACKET.md`.
- [x] Author-readiness and venue-fit briefs complete. Evidence: `AUTHOR_BRIEF.md`, `VENUE_FIT.md`.
- [x] Ten precise falsification questions supplied to reviewers.
- [x] Reviewer identity error corrected: the relevant thickness-two coauthor is Ellen Gethner.

### Review-package / reviewer discovery

- [x] Allow-list private review-package manifest created. Evidence: `REVIEW_PACKAGE_MANIFEST.json`.
- [x] Independent review guide and provenance note created. Evidence: `REVIEW_GUIDE.md`, `RESEARCH_PROVENANCE.md`.
- [x] 10 reviewer candidates researched from direct literature/current professional pages. Evidence: `RESEARCHER_CANDIDATES.json`.
- [x] Current public professional contact is verified for 6 candidates; historical contacts are explicitly non-sendable.
- [x] Global contact ledger checked: it currently has no prior contact rows; candidate dossiers record `ledger_status=clear`.
- [x] Diverse first wave of 5 staged. Evidence: `SELECTED_REVIEWERS.json`.
- [x] Stefan Szeider deliberately held for a second-wave dependency-interface review rather than counted as the first independent review.
- [x] Deceased candidate screened out: Hamilton records Debra Boutin died 2025-08-20; she is not in the dossier.
- [x] Outreach state is explicitly non-sendable. Evidence: `OUTREACH_STATE.json`.
- [ ] Private external review repository/URL built and verified — **post-terminal operational step; not needed to judge the mathematics, but required before any outreach**.
- [ ] One-recipient Titan queue files created — **not permitted yet because the result is not terminal and no private review URL exists**.

### Integration / freeze

- [x] Latest concurrent `main` work reconciled into the finish branch without dropping either history: merge commit `0cd567d7436bb31eacf0520ce93a6c3acb6ae28d`.
- [ ] Opportunity card/status/index promoted to level 11 — only after the publication gate genuinely executes and succeeds.
- [ ] Final PR merged to `main` — only after green gate and final metadata freeze.
- [ ] Review tag created or handed to owner — suggested `ps-l056-expert-review-v1`; do after green gate.

## HUMAN / EXTERNAL ONLY AFTER TERMINAL STATE

- [ ] Independent expert mathematical review that tries to falsify Theorem A.
- [ ] Specialist bibliographic review, especially MathSciNet/zbMATH and immediate pre-submission arXiv/GitHub refresh.
- [ ] Preferably an independent human reproduction of the computational leaves.
- [ ] Authorship and final AI-disclosure decision.
- [ ] Venue/submission decision.
- [ ] Authorization for public preprint/repository release.
- [ ] Any collaboration/corresponding-author commitment.

## Handoff condition

**Not yet met solely because the clean GitHub Actions gate has not been able to start a job.**

Scientifically and editorially, the package is at the expert-review boundary. Once a real clean run of
`.github/workflows/ps-l056-publication.yml` executes all steps and succeeds, record the run/SHA, update the opportunity to level 11 / `EXPERT_REVIEW_READY`, regenerate the index, merge PR #198, and hand the private review package to the selected reviewers under `HUMAN_HANDOFF_POLICY.md`.

`EXPERT_REVIEW_READY` will mean ready for independent scrutiny—not solved, published, peer reviewed, formally established, or priority-confirmed.
