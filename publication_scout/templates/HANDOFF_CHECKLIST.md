# <PS-Lnnn> autonomous handoff checklist

Lives in `expert_review/HANDOFF_CHECKLIST.md`. Every checked box cites its evidence.

## AUTONOMOUS
### Claim and dependency
- [ ] Headline claim frozen; optional stronger results separated (C2)
- [ ] Exact computational dependency frozen with hashes in `verification/` (C4)
- [ ] Specification with pseudocode and a definition-level checker in `verification/` (C5)
### Verification
- [ ] Cross-implementation checks; negative controls rejected (C6)
- [ ] Structural, threshold and hidden-assumption audits (C3, C6)
- [ ] Stress tests beyond the base range (C6)
- [ ] Independent reconstruction from the definitions (C8)
- [ ] One-command clean-checkout gate green in CI (C6, C7)
### Review, novelty and manuscript
- [ ] Hostile red-team pass in `red_team/`; every finding fixed or dispositioned (C3)
- [ ] Statement-fidelity check: the frozen claim answers the source's question as worded; Lean statement reviewed if any
  (§9.6, §11)
- [ ] Fresh prior-art audit by substance; novelty matrix updated; novelty class recorded (C9, §10)
- [ ] Harvest done: every separable contribution recorded as a finding, headline first (C0)
- [ ] Manuscript in `manuscript/` consistent, with claim types marked (C10)
- [ ] Expert packet complete (C11); author-readiness brief (§3.6); venue fit (§14)
### External review package and outreach readiness
- [ ] One claim-specific review-package manifest exists; it is allow-list based and records the frozen scientific commit
- [ ] Review guide and research-provenance note are complete and conservative
- [ ] External package excludes unrelated research, internal prompts, private contact data, credentials and invention material
- [ ] Researcher-discovery profile created from the frozen claim and canonical prior literature
- [ ] 8–20 plausible reviewers/collaborators researched where the field supports that many
- [ ] Every selected contact has topical-fit evidence plus a current public professional email source URL/date; no guessed/data-broker address
- [ ] Candidate ranking validated; historical/stale contacts held for reverification
- [ ] Global contact ledger explicitly cleared the selected candidates
- [ ] First wave of 3–5 selected (or documented reason fewer qualified candidates exist); one-recipient Titan queue ready once package URL/mail transport are live
- [ ] Per-opportunity outreach state created
- [ ] Outreach is permitted by `publication_scout/HUMAN_HANDOFF_POLICY.md`; any project-specific blocker is recorded

### Freeze
- [ ] Commit SHA and CI run recorded; tag created or handed to the owner (C12)
- [ ] If this package shares technical content with an `INVENTION_CANDIDATE`: the filing-sequence question is under
  "Action needed" (§2.1)
### Track I only (skip for track P or O)
- [ ] Employment-IP scope recorded in `HUMAN_INPUT.md` and covering this field (§3.5)
- [ ] Opportunity brief or verbatim owner seed; conception memo with the owner's verbatim, dated answers, made before
  implementation (§9.3)
- [ ] Provenance class recorded for every disclosure element (§3.6)
- [ ] Patent prior-art search by classification code (§12 step 10)
- [ ] Eligibility self-check, including the negative test (§9.3)
- [ ] Benchmark against the closest prior art, ablations and operating-condition sweeps (§11)
- [ ] `invention/INVENTION_DISCLOSURE.md` complete, with the sufficiency checklist, the filing sequence and a dated
  legal currency check (§13)
- [ ] `invention/DISCLOSURE_LOG.md` reads "none public"
### Track O only
- [ ] License proposed and recorded for the owner's release decision (with the licenses of any third-party code or
  data included); tests and metadata complete
- [ ] No content shared with an `INVENTION_CANDIDATE`, or the owner's filing-sequence decision recorded (§2.1)

## HUMAN / EXTERNAL ONLY
- [ ] Independent expert review that tries to falsify the claim
- [ ] Specialist bibliographic review (MathSciNet, zbMATH or the field's databases)
- [ ] Independent human check of the computational part (ideally)
- [ ] Authorship and AI-disclosure decision; venue and submission decision
- [ ] Track I: patent attorney, inventorship, employment-IP check, filing decision
- [ ] Track O: release decision, including the license (a release is a public disclosure)

## Handoff condition
When every AUTONOMOUS box that applies to the track is checked: `EXPERT_REVIEW_READY` (track P),
`INVENTION_DISCLOSURE_READY` (track I) or `RELEASE_READY` (track O). That is not solved, not published, not peer
reviewed, not a patentability opinion and not priority-confirmed.
