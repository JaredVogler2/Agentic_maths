# PS-L055 autonomous handoff checklist

Lives in `expert_review/HANDOFF_CHECKLIST.md` (template: `publication_scout/templates/HANDOFF_CHECKLIST.md`). Every
checked box cites its evidence. Paths are relative to the opportunity folder unless they start with `research/`,
`results/` or `.github/`. Last updated 2026-10-03. Track P only, so the Track I and Track O sections are omitted.

## AUTONOMOUS
### Claim and dependency
- [x] Headline claim frozen; optional stronger results separated (C2). Theorem M as in
  `research/P05_MPS1_CONSTRUCTION_2026-10-02.md`, frozen at commit `aa1ff33` and hashed in
  `verification/manifest.sha256` (`verification/SPEC.md` §1). F02 (61t/65t), Theorem LB and the t = 1 case are kept
  outside the claim (`HARVEST.md`; `manuscript/theorem_m.md` §6 Remark 1, §9).
- [x] Exact computational dependency frozen with hashes in `verification/` (C4): `verification/manifest.sha256`,
  18 files (research document, SPEC, checkers, generator, 9 certificates). Count and filename ↔ t consistency are
  enforced by gate stage 1. The theorem itself has no computational dependency (manuscript §7).
- [x] Specification with pseudocode and a definition-level checker in `verification/` (C5): `verification/SPEC.md` §3
  and `verification/check_definition.py` (standard library only).
### Verification
- [x] Cross-implementation checks; negative controls rejected (C6). Gate stage 4: the C checker
  `red_team/replication_2026-10-03/irdcs_check.c` (102 objects, 24 mutations FAIL as required), the original generator
  (102 certificates) and the reconstruction to t ≤ 2000. Stage 5: 575 mutations rejected and 14 positive controls
  accepted (`verification/verify_publication_local_2026-10-03.log`; CI run 37133112965).
- [x] Structural, threshold and hidden-assumption audits (C3, C6). Gate stage 6 (`verification/audit_thresholds.py`):
  51 plan inequalities (3 tight); lemma-level audit over all admissible parameter pairs; inadmissible t rejected;
  8 of 8 off-by-one perturbations rejected.
- [x] Stress tests beyond the base range (C6). Gate stage 7: t = 10007, 20011, 50003, 100001, 100003. Outside the
  gate: every admissible t ≤ 10000 (`verification/reconstruct_2026-10-03/full_run_t5_10000.log`).
- [x] Independent reconstruction from the definitions (C8): `red_team/RECONSTRUCTION_2026-10-03.md`, written from the
  research document without project code; 3334 values of t PASS; 28/28 negative controls. Same-model caveat.
- [x] One-command clean-checkout gate green in CI (C6, C7): `verification/verify_publication.sh` and
  `.github/workflows/ps-l055-publication.yml` (Python pinned to 3.11.16). Actions run **37133112965** (pull_request)
  and **37133102441** (push), both success on commit `7b9dd28d9ddde2b7df1f7b49eb39a3c1fd10bd73`, confirmed with
  `gh run view` on 2026-10-03. Evidence artifact 11277558646.
### Review, novelty and manuscript
- [x] Hostile red-team pass in `red_team/`; every finding fixed or dispositioned (C3). Proof red-team:
  `research/P05_MPS1_REDTEAM_2026-10-02.md` (2 cosmetic items, fixed). Reconstruction:
  `red_team/RECONSTRUCTION_2026-10-03.md` §4 (3 cosmetic items: t ≥ 5 not sharp → manuscript Remark 1; absorber
  condition e + 1 ≤ K − 1 → stated in manuscript §3.4; irredundancy → manuscript §2 and SPEC D4). Source replications:
  `red_team/REPLICATION_2026-10-03_mps-quote-fidelity.md` and `red_team/REPLICATION_2026-10-03_mo499017-scope.md`.
  - [ ] Hostile referee pass on `manuscript/theorem_m.md` itself (written 2026-10-03; not yet attacked). **Open.**
- [x] Statement-fidelity check: the frozen claim answers the source's question as worded (§9.6, §11):
  `literature/STATEMENT_FIDELITY_2026-10-03.md` (4 primary formulations and Emanuel's quotation of the published
  version), re-checked by `red_team/REPLICATION_2026-10-03_mps-quote-fidelity.md`. No Lean statement exists. Residual:
  the published DM text (human gate below).
- [x] Fresh prior-art audit by substance; novelty matrix updated; novelty class recorded (C9, §10):
  `literature/PRIOR_ART_AUDIT_2026-10-03.md` §3. Verdict: no prior answer found; class "new result" if it survives
  review. Gaps O1–O3 are listed there.
- [x] Harvest done: every separable contribution recorded as a finding, headline first (C0): `HARVEST.md`;
  `findings/F01_*`, `findings/F02_*`.
- [x] Manuscript in `manuscript/` with claim types marked (C10): `manuscript/theorem_m.md`, with labels
  [proved]/[certified]/[observed], limitations (§9), reproducibility, data/code and a draft AI-use disclosure (§10).
  Consistency with the referee pass is still pending (open sub-item above).
- [x] Expert packet complete (C11); author-readiness brief (§3.6); venue fit (§14):
  `expert_review/EXPERT_REVIEW_PACKET.md` (sections 1–12, 8 falsification questions including the six standard
  ones, suggested experts, draft email marked NOT SENT), `expert_review/AUTHOR_BRIEF.md`, `expert_review/VENUE_FIT.md`.
  The venue policy fields are marked "to be checked on the venue's page".
### Freeze
- [ ] Commit SHA and CI run recorded; tag created or handed to the owner (C12). The SHA `7b9dd28` and runs
  37133112965 / 37133102441 are recorded in packet §6–§7, but **no tag has been created** and the post-manuscript
  commit has not been frozen. The tag command is in packet §7. **Open.**
- [x] Filing-sequence question: not applicable. This is track P only (`opportunity.json` "tracks": ["P"]), and no
  `INVENTION_CANDIDATE` shares content.

## HUMAN / EXTERNAL ONLY
- [ ] Owner creates the tag `ps-l055-expert-review-v1` at `7b9dd28` (command in packet §7), or authorizes a session to.
- [ ] Owner reads the published DM version of MPS 2009 §5 (doi:10.1016/j.disc.2009.02.002) and confirms the wording
  and number of Problem (1) (O1).
- [ ] Independent expert review that tries to falsify the claim (packet §10).
- [ ] Specialist bibliographic review: MathSciNet/zbMATH citations of MR2519179, Google Scholar citers of MPS 2009,
  Emanuel 2011/2012; GitHub-wide search for recent IRDCS repositories (O2, O3).
- [ ] Independent human check of the computational part (ideally: a short own checker on manuscript Appendix A).
- [ ] Authorship and AI-disclosure decision; venue and submission decision; whether and when to contact the suggested
  experts (draft email in packet §12; sending it is a disclosure).

## Handoff condition
When every AUTONOMOUS box that applies is checked, the status is `EXPERT_REVIEW_READY`. That is not solved, not
published, not peer reviewed and not priority-confirmed.

## Status (2026-10-03)
**Not yet EXPERT_REVIEW_READY.** Two autonomous items are open: the hostile referee pass on the manuscript, and the
C12 freeze (tag, plus recording the commit that contains the manuscript and packet). Everything else is checked with
the evidence cited.
