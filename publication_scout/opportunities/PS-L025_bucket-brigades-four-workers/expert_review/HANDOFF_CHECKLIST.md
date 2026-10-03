# PS-L025 autonomous handoff checklist

Track P. Written 2026-10-03, run `claude/jolly-faraday-ajtslt`, from `publication_scout/templates/HANDOFF_CHECKLIST.md`.
Every checked box cites its evidence (file at commit, or Actions run ID). Unless stated otherwise, "@fb14b7b" means the
file as it stands in commit `fb14b7b05a5f66ac6c2f740d78891a5040545412` (manifest files verified hash-identical in the
working tree on 2026-10-03 with `sha256sum -c verification/manifest.sha256`: 8/8 OK). All evidence below was produced
by AI agents of one model family: it is correlated, not independent.

## AUTONOMOUS
### Claim and dependency
- [x] Headline claim frozen; optional stronger results separated (C2). Evidence: `manuscript/THEOREM_A_WRITEUP.md`
  @fb14b7b §1 (Theorem A), §8A (Theorem A′), with Theorem B (n ≥ 5) marked conditional and not claimed (§10, §11);
  F02 (certified cycles) kept separate (`findings/F02…/FINDING.md`); frozen claim table in
  `literature/NOVELTY_REAUDIT_2026-10-03.md` §0 @fb14b7b.
- [x] Exact computational dependency frozen with hashes in `verification/` (C4). Evidence:
  `verification/manifest.sha256` @fb14b7b (8 files); gate stage S5 "8/8 files hash-identical" in Actions run
  37140337785 (head fb14b7b, conclusion success).
- [x] Specification with pseudocode and a definition-level checker in `verification/` (C5). Evidence:
  `verification/SPEC.md` and `verification/check_minimal.py` (stdlib only: `random, sys, fractions, itertools`) @fb14b7b;
  stage S3 (`CHECK_MINIMAL PASS`, M1–M6 counts asserted) in run 37140337785.
### Verification
- [x] Cross-implementation checks; negative controls rejected (C6). Evidence: run 37140337785 stages S1 (sympy
  certificates C0–C7, C4T, C5N, C5T; 26 asserted counts), S2 (`verify_all.py` with independent event simulator
  `event_sim.py`), S3 (stdlib checker), S4 ("10 controls rejected"); local log
  `verification/logs/verify_publication_20261003.log` @fb14b7b.
- [x] Structural, threshold and hidden-assumption audits (C3, C6). Evidence: write-up @fb14b7b §5 "Where strictness is
  used" (each inequality per step); `red_team/REFEREE_F07_2026-10-03.md` @fb14b7b (step-by-step table of the inequality
  each lemma uses, checked on the tie faces β = 0, γ = 0); certificate C4T (70 tie-face certificates, exactly 4 predicted
  vanishing gaps) and C1 branch-logic caveat (write-up §3) in run 37140337785; `red_team/STATEMENT_FIDELITY_2026-10-03.md`
  @fb14b7b (model/quantifier audit). No separate file named "audit"; the evidence is these reports.
- [x] Stress tests beyond the base range (C6). Evidence: C5N (40 near-tie speed vectors, ratios 1 + 10⁻⁶ … , 160 orbits)
  and C5T (21 tie vectors) in run 37140337785; `red_team/REFEREE_F07_2026-10-03.md` + `red_team/F07_referee/*.out`
  @fb14b7b (33 vectors, 3300 random + 502 engineered starts, all 94 slow orbits resolved exactly up to about 26,000
  resets, 0 failures).
- [x] Independent reconstruction from the definitions (C8). Evidence: `red_team/C8_BLIND_RECONSTRUCTION_2026-10-03.md`
  and `red_team/C8_blind/` @fb14b7b (blind agent did not read the proof; own map and code; verdict NO_GAP). Same model
  family: correlated.
- [x] One-command clean-checkout gate green in CI (C6, C7). Evidence: `verification/verify_publication.sh` and
  `.github/workflows/ps-l025-publication.yml` @fb14b7b; Actions run **37140337785** on fb14b7b: `success` (read with
  `gh run view` on 2026-10-03; log ends `PASS`; artifact 11279974517 `ps-l025-verification-fb14b7b…`, expires
  2027-01-01). Earlier run 37138664416 on 5238dbc also `success`.
### Review, novelty and manuscript
- [x] Hostile red-team pass in `red_team/`; every finding fixed or dispositioned (C3). **Ticked 2026-10-03 (ajtslt):** dispositions of m1–m6 recorded in `red_team/REFEREE_F07_DISPOSITIONS_2026-10-03.md` @7f5cc87; package critic issues in `red_team/PACKAGE_CRITIC_2026-10-03.md` (fixed or listed as non-blocking). Earlier text: Red-team passes
  exist @fb14b7b (`REDTEAM_2026-10-03.md`; `REFEREE_WRITEUP_2026-10-03.md`, whose 10 issues are fixed per the write-up
  change log; `REFEREE_F07_2026-10-03.md`, verdict NO_GAP, 0 fatal, 0 major). But the six minor issues m1–m6 of the F07
  referee have **no recorded disposition** anywhere in the folder. Proposed dispositions (for the orchestrator to accept
  and record):
  - m1 (state r_1 ≥ r_2 ≥ r_3 ≥ 1 in Lemmas 2, 3): partly done (write-up line 72 now "In Sections 3–8"); rest is
    wording, defer to the post-review revision (the write-up is frozen by the manifest).
  - m2 (C5T sentence "slow convergence near ties is expected" is inaccurate: slowness occurs near v_2 = v_4 or
    v_1 = v_4): wording error in the frozen write-up §8A; corrected in `manuscript/MANUSCRIPT.md` §6; defer write-up fix.
  - m3 (clarify P_Z as an affine map in §8A step 5): wording; defer.
  - m4, m5 (v_2 = v_3 = v_4 sketch; v_1 = v_2 observations): scope suggestions, recorded as non-claims in
    `manuscript/MANUSCRIPT.md` §6 item 5; candidate future work.
  - m6 (records): `findings/F07…/FINDING.md` still says "Not yet refereed separately" although its label line cites the
    referee; F05 caveat superseded. Record-keeping fix needed outside this task's paths.
- [x] Statement-fidelity check: the frozen claim answers the source's question as worded; Lean statement reviewed if
  any (§9.6, §11). Evidence: `red_team/STATEMENT_FIDELITY_2026-10-03.md` @fb14b7b, verdict FAITHFUL_WITH_QUALIFIERS;
  its required edits 2–4 and recommended edits 1, 5 are visible in the write-up @fb14b7b (lines 7–9, 72, 113, 587,
  644–650). No Lean formalisation exists.
- [x] Fresh prior-art audit by substance; novelty matrix updated; novelty class recorded (C9, §10). Evidence:
  `literature/NOVELTY_REAUDIT_2026-10-03.md` @fb14b7b (371 citers screened, zbMATH, Crossref, HAL, arXiv, Lim thesis;
  matrix §4; Theorem A/F06/A′/F05 APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW; no PRIOR_ART_COLLISION).
- [x] Harvest done: every separable contribution recorded as a finding, headline first (C0). Evidence:
  `findings/F01`–`F07` @fb14b7b (headline F03/F06/F07 = Theorem A package; F02 certified cycles; F04 local stability;
  F05 tie family).
- [x] Manuscript in `manuscript/` consistent, with claim types marked (C10). **Ticked:** committed @7f5cc87; PS-L025 gate green on that commit (run 37147070264).
  `manuscript/MANUSCRIPT.md` was written in this run (tags PROVED / COMPUTER-VERIFIED (exact) / OBSERVED on every claim;
  logical structure in §4; limitations, reproducibility, availability, AI-use draft). It is uncommitted; tick after the
  orchestrator commits it, citing that commit.
- [x] Expert packet complete (C11); author-readiness brief (§3.6); venue fit (§14). **Ticked:** committed @7f5cc87 (run 37147070264 green).
  `expert_review/EXPERT_REVIEW_PACKET.md` (all 10 C11 items, 10 questions, 7 suggested experts, draft email NOT SENT),
  `expert_review/AUTHOR_BRIEF.md`, `expert_review/VENUE_FIT.md` written in this run, uncommitted.
### Freeze
- [x] Commit SHA and CI run recorded; tag created or handed to the owner (C12). **Ticked:** verified artifact fb14b7b (run 37140337785); metadata commit 7f5cc87 (run 37147070264, manifest unchanged 8/8); tag handed to the owner below. Earlier note: unticked by the package critic
  (`red_team/PACKAGE_CRITIC_2026-10-03.md`, issue K1):** the SHA and run are real and re-checked with `gh`, but the
  record and the tag hand-off cited below live only in uncommitted files, the same reason C10/C11 are unticked; tick at
  the commit that adds them. Evidence: verified-artifact commit
  `fb14b7b05a5f66ac6c2f740d78891a5040545412`, run 37140337785 `success` (gh, 2026-10-03), recorded in
  `EXPERT_REVIEW_PACKET.md` §6–§7. Tag **not created** (git operations not permitted in this run); handed to the owner
  as a human action (below). The packet/manuscript files are post-freeze metadata, not in the manifest; any later
  commit touching the PS-L025 folder re-triggers the path-filtered workflow.
- [x] If this package shares technical content with an `INVENTION_CANDIDATE`: n/a. Evidence: track P only, "no invention
  element" (`publication_scout/CONTRIBUTION_LOG.md`, entries for runs v7iv3b and ajtslt).
### Track I only — not applicable (track P)
### Track O only — not applicable (track P)

## HUMAN / EXTERNAL ONLY (all open)
- [ ] Independent expert review that tries to falsify the claim (packet §10–§12; suggested first reader: F. Meunier,
  corresponding author of [S1]; outreach email drafted, NOT SENT, needs owner authorisation).
- [ ] Specialist bibliographic review (MathSciNet, zbMATH cited-by, Google Scholar, OpenAlex citing lists), including
  the sources the re-audit could not reach (`literature/NOVELTY_REAUDIT_2026-10-03.md` §5): OpenAlex cited-by of
  W2164129489 / W2099795393; Google Scholar "cited by" for BBE99 and arXiv:2604.17127; zbMATH `rf:1014.90027` and
  MathSciNet; Mînzu & Bratcu 2000 (Galati Annals); Bratcu & Dolgui 2009 IJPR and 2005 JIM survey; Bratcu–Mînzu 2001
  (IFAC) and Bratcu–Henrioud–Mînzu 2001 (ISATP); Armbruster 2004 chapter; Peters 2004; Hirotani et al. 2006 C&IE and
  2011; Hong 2010 TAMU thesis and SMU etd_coll/761; Armbruster–Gel–Murakami 2007 EJOR; optionally ask the ADLM authors
  whether n = 4 is in preparation.
- [ ] Independent human check of the computational part (ideally): run `verify_publication.sh`; hand-expand the
  identities of write-up §4, §5, §7.
- [ ] Authorship and AI-disclosure decision (draft disclosure in `manuscript/MANUSCRIPT.md` §9; the human author must
  actually verify before signing).
- [ ] Venue and submission decision (`expert_review/VENUE_FIT.md`); preprint = public disclosure.
- [ ] Create and push the tag:
  `git tag ps-l025-expert-review-v1 fb14b7b05a5f66ac6c2f740d78891a5040545412 && git push origin ps-l025-expert-review-v1`

## Handoff condition
**Met 2026-10-03 (run claude/jolly-faraday-ajtslt): `EXPERT_REVIEW_READY` (track P).** Verified artifact commit fb14b7b05a5f (gate run 37140337785); package metadata commit 7f5cc87fa7bbf05b8c9877bae5c2734c7c1f5db1 (gate run 37147070264, same manifest). Earlier state: four AUTONOMOUS boxes are open (red-team dispositions m1–m6; manuscript and packet awaiting a commit;
C12 record awaiting the same commit). The package critic's issue list is `red_team/PACKAGE_CRITIC_2026-10-03.md`. When
the orchestrator records the m1–m6 dispositions and commits the new files (and CI on that commit is green or the commit
is declared metadata-only), the state is `EXPERT_REVIEW_READY` (track P). That is not solved, not published, not peer
reviewed, not formally established and not priority-confirmed.
