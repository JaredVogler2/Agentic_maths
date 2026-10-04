# PS-L071 autonomous handoff checklist

Lives in `expert_review/HANDOFF_CHECKLIST.md`. Every checked box cites its evidence. Created 2026-10-03
(claude/jolly-faraday-tnc5k0, Part C steps C4–C6). Headline: F05 (certified K4 instance, all b_ik > 0, all 20
equilibria real); secondary: F08 (integer family, sampled N).

## AUTONOMOUS
### Claim and dependency
- [ ] Headline claim frozen; optional stronger results separated (C2) — partial: the claim is stated exactly in
  `verification/SPEC.md` §1 and F05 FINDING.md; F08 kept secondary (sampled N only). A formal C2 pass (manuscript-level
  wording) is still to do.
- [x] Exact computational dependency frozen with hashes in `verification/` (C4) — `verification/manifest.sha256`
  (17 files: parameter files, recorded outputs, checkers, SPEC, control inputs); stage S1 of the gate checks hashes,
  the count and filename ↔ parameter consistency (recorded outputs were computed for exactly the frozen parameters).
- [x] Specification with pseudocode and a definition-level checker in `verification/` (C5) — `verification/SPEC.md`,
  `verification/minimal_checker.py` (standard library only; no project imports); F09.
### Verification
- [x] Cross-implementation checks; negative controls rejected (C6) — gate stages S3 (sympy/flint Groebner+Sturm,
  Krawczyk + arb) and S4 (16/18/16/14-real controls reported exactly; b12 mutation gives 10, not 20; dropped-GB and
  perturbed-RUR tampering rejected); local run `verification/verify_publication_local_2026-10-03.log`.
- [ ] Structural, threshold and hidden-assumption audits (C3, C6) — partial: S5 checks the dropped 4th equation
  identity, coupling positivity and F08 file = formula; the C3 hostile proof-architecture pass (written argument) is
  still to do (the F05 claim is a finite computation; the F08 blow-up mechanism is not yet rigorous).
- [x] Stress tests beyond the base range (C6) — S6: F08 formula rebuilt at N = 17 (18 real, control), 18 and 30
  (20 real).
- [ ] Independent reconstruction from the definitions (C8) — earlier red team (`red_team/REDTEAM_2026-10-03b_A3.md`:
  Singular, PARI, msolve from the JSON only) counts toward it; the stdlib checker is a further reconstruction by a
  different agent, but C8 asks for a fresh agent that also tries to falsify each step: not yet done for F08.
- [ ] One-command clean-checkout gate green in CI (C6, C7) — `verification/verify_publication.sh` passes locally
  (2026-10-03); workflow `.github/workflows/ps-l071-publication.yml` written; green CI on GitHub NOT yet observed
  (orchestrator pushes and checks).
### Review, novelty and manuscript
- [x] Hostile red-team pass in `red_team/`; every finding fixed or dispositioned (C3) — for F05:
  `red_team/REDTEAM_2026-10-03b_A3.md`, `REDTEAM_2026-10-03b_NOV.md`; F08 not yet separately red-teamed.
- [x] Statement-fidelity check: the frozen claim answers the source's question as worded — `red_team/STATEMENT_FIDELITY_2026-10-03.md`
  (answers the NNA-survey question and BB Q5.1 as paraphrased by Coss et al.; not the zero-injection variant).
- [ ] Fresh prior-art audit by substance; novelty matrix updated; novelty class recorded (C9, §10) — audit
  `literature/NOVELTY_AUDIT_2026-10-03b.md` exists; MathSciNet/zbMATH/TPWRS 2023 remain human gates (T1/T2/T4).
- [ ] Harvest done: every separable contribution recorded as a finding, headline first (C0)
- [ ] Manuscript in `manuscript/` consistent, with claim types marked (C10)
- [ ] Expert packet complete (C11); author-readiness brief (§3.6); venue fit (§14)
### Freeze
- [ ] Commit SHA and CI run recorded; tag created or handed to the owner (C12)
- [ ] If this package shares technical content with an `INVENTION_CANDIDATE`: n/a (track P only)

## HUMAN / EXTERNAL ONLY
- [ ] Independent expert review that tries to falsify the claim
- [ ] Specialist bibliographic review (MathSciNet, zbMATH or the field's databases) — owner tasks T1, T2, T4
- [ ] Independent human check of the computational part (ideally) — `verification/minimal_checker.py` is sized for it
  (~600 lines, standard library, ~2 minutes on one core for F05)
- [ ] Authorship and AI-disclosure decision; venue and submission decision

## Handoff condition
When every AUTONOMOUS box that applies to the track is checked: `EXPERT_REVIEW_READY` (track P). Not reached.
That is not solved, not published, not peer reviewed and not priority-confirmed.
