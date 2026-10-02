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
- [ ] Fresh prior-art audit by substance; novelty matrix updated (C9)
- [ ] Manuscript in `manuscript/` consistent, with claim types marked (C10)
- [ ] Expert packet complete (C11); author-readiness brief (§3.6); venue fit (§14)
### Freeze
- [ ] Commit SHA and CI run recorded; tag created or handed to the owner (C12)

## HUMAN / EXTERNAL ONLY
- [ ] Independent expert review that tries to falsify the claim
- [ ] Specialist bibliographic review (MathSciNet, zbMATH or the field's databases)
- [ ] Independent human check of the computational part (ideally)
- [ ] Authorship and AI-disclosure decision; venue and submission decision
- [ ] Track I: patent attorney, inventorship, employment-IP check, filing decision

## Handoff condition
When every AUTONOMOUS box is checked: EXPERT_REVIEW_READY. That is not solved, not published, not peer reviewed and
not priority-confirmed.
