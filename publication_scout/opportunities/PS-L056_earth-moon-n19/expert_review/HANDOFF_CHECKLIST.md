# PS-L056 handoff checklist

Terminal target: `EXPERT_REVIEW_READY`.

## AUTONOMOUS — theorem and proof

- [x] Headline claim frozen exactly.
- [x] Complete proof tree written in `manuscript/MANUSCRIPT.md`.
- [x] Fresh independent whole-chain reconstruction completed.
- [x] t=12 repaired proof audited.
- [x] t=15 repaired proof audited, including W2-k3.
- [x] t=11 finite leaf has two different exact encodings plus DRAT verification metadata.
- [x] t=16 finite leaf has independent core generation and independent final-base/attachment checks.
- [x] External through-18 dependency pinned to an immutable commit and its formalization boundary documented.
- [x] External alpha<=2 dependency pinned to arXiv/Zenodo version and its formal trust boundary documented.

## AUTONOMOUS — novelty

- [x] Fresh 2026-10-05 substantive web/preprint/code search completed.
- [x] Strongest adjacent current results compared by claim, not just keyword.
- [x] Claim wording limited to “apparently new; specialist bibliographic confirmation required.”
- [ ] MathSciNet/zbMATH specialist check — **HUMAN GATE**, not autonomously available.

## AUTONOMOUS — reproducibility

- [x] Exact local dependency manifest created.
- [x] Standard-library reviewer-sized checker created.
- [x] Five negative controls included.
- [x] One-command publication gate created.
- [x] Dedicated GitHub Actions workflow created.
- [ ] Large gzip SHA-256 entries finalized from clean CI output.
- [ ] Final clean-checkout publication workflow green.
- [ ] Exact green Actions run ID recorded in packet.
- [ ] Frozen green commit recorded.

## AUTONOMOUS — paper/handoff

- [x] Submission-style manuscript drafted.
- [x] Limitations and trust boundary explicit.
- [x] Reproducibility statement included.
- [x] AI-use disclosure draft included.
- [x] Expert review packet created.
- [x] 10 falsification questions supplied.
- [x] Suggested reviewers identified from the actual literature.
- [x] Outreach text drafted but **not sent**.
- [ ] Opportunity status/card/index updated to level 11 after final green CI.
- [ ] PR merged to main after final green CI.

## HUMAN-ONLY gates after terminal state

- [ ] Independent expert mathematical review.
- [ ] Specialist bibliographic review, including MathSciNet/zbMATH.
- [ ] Preferably an independent human computational audit or full reproduction.
- [ ] Authorship and AI-disclosure decision.
- [ ] Venue/submission decision.
- [ ] Owner authorization for any reviewer contact or public release.

Nothing in this checklist authorizes external contact or public disclosure.
