# take2 session log

Append-only. One entry per research cycle step (Prompt2 §17, §23).

## 2026-09-26 — cycle 1 start
* Branch `claude/adoring-pascal-l81sep`, base commit `e2d848d` (= `main` with `Prompt2`).
* Environment: fresh cloud container, 4 shared CPUs, 15 GB RAM. Installed this session: python3 packages ortools 9.15,
  python-sat, networkx, sympy, gmpy2, numpy, scipy, pandas; apt packages `pari-gp` (CLI `gp`), `nauty` (tools
  prefixed `nauty-`), `cadical`. `cypari2` could not be installed (no PARI headers), so repository P02 code that
  imports cypari2 will not run here.
* Step 1 (workflow `wf_4ddef4f9-402`): audit of every existing repository problem (T2-R01 … T2-R06, T2-R07-R12),
  six external scouts, a pool/shortlist step, adversarial openness checks with feasibility pilots, a three-lens judge
  panel and a director synthesis. Outputs land in `take2/T2-R*/AUDIT.md`, `take2/SCOUTING/` and
  `take2/00_PROGRAM/PORTFOLIO.md`.
* 2026-09-26 ~03:10 UTC: workflow `wf_4ddef4f9-402` failed completely. All 17 agents stopped when the account hit its
  session usage limit (reset 05:00 UTC). No output files were written. Lesson: agents must write their reports
  incrementally, so that a limit cutoff keeps the work already done.
* 2026-09-26 06:22 UTC: PR #73 (take2 skeleton) was merged into `main`. The session branch was fast-forwarded to
  `main` at `86e592e`, which also brings in the other session's new P06 work.
* Coordination check (06:25 UTC, remote branch heads):
  * repository P06 is being worked on right now by branch `claude/optimistic-babbage-asvdof` (last push 06:24 UTC).
    take2 audits it read-only and does not duplicate it;
  * P03 (`claude/practical-noether-655iz3`) and P05 (`claude/optimistic-euler-em45dv`) have had no push since
    2026-09-24;
  * P02 was stopped at the user's request on 2026-09-26.
* 06:27 UTC: relaunched as wave A (workflow `wf_919d5904-b02`): 6 audits and 6 scouts, with incremental output.
  Wave B (pool, adversarial verification, judges, director) follows once wave A has been reviewed.
* 07:04 UTC: PR #75 merged; branch fast-forwarded to `main` (`f97d275`).
* 07:10–07:20 UTC: the wave A audit of T2-R05 proposed **S11**: an IRDCS of length n with every modulus >= 4 exists
  iff n >= 17. The orchestrator re-checked it with its own verifier and its own exhaustive enumeration
  (`take2/T2-R05_irdcs-min-modulus-3/independent_check/`): E(n) is valid for every n in [217, 20000]; every n in
  [17, 217] has an accepted certificate; n <= 16 was reproduced. Label: `PROOF_DRAFT`, conditional on (H).
* 07:25 UTC: assigned **T2-N01** (odd IRDCS for all large lengths; every modulus divisible by 2^k or k) and launched
  workflow `wf_fd58a2b8-389`, which runs two agents in parallel with wave A:
  * a hostile referee of T2-R05 (the Main Theorem chain and S11);
  * T2-N01 research (openness check, lane-lifting family system, CP-SAT bases).
* ~08:00 UTC: the account usage limit struck again (reset 11:20 UTC).
  * Wave A (`wf_919d5904-b02`) finished 5 of 12 agents:
    * audits T2-R05 and T2-R03 (PARKED) and T2-R04 (PARKED);
    * scouts `graphs` (8 candidates) and `numbertheory` (7 candidates).
    * The other 7 were cut off: audits T2-R01/R07-R12, T2-R02, T2-R06; scouts oeis, geometry-designs-codes,
      arxiv-conjectures, curated-lists.
  * Workflow `wf_fd58a2b8-389`:
    * The T2-R05 hostile referee finished: Main Theorem `NO_ERROR_FOUND`; S11 `MINOR_ISSUES`. The fixes are
      bookkeeping: pin (H4), fix the cert_m4 headers, and a few wording corrections.
    * The T2-N01 research agent was cut off. Before that it had written an openness check, tools, re-verification of
      Emanuel's odd IRDCS 83..101, and a new IRDCS of length 320 with every modulus divisible by 4. MathOverflow knows
      only 344, found by OpenAI Codex in Aug 2026.
* 11:29 UTC: the user reported the limit reset; resumed.
  * Workflow `wf_e28940fb-773` (wave A2) runs 4 scouts and 2 audit agents that continue from their partial files.
  * Workflow `wf_7d04e5d7-c53` runs two agents:
    * T2-N01 resume: odd IRDCS for lengths > 101; Emanuel's questions E1 and E4; divisible-by-4 below 320; lane
      theory.
    * T2-R05: (H4) manifest, referee housekeeping, and the LaTeX manuscript in `paper/`.
  * The orchestrator added:
    * a README for T2-R03, including the correction to got-p03 Lemma 1;
    * a queue column for the repository problems in the table of contents;
    * a preliminary `DASHBOARD.md` and `PUBLICATION_LEDGER.md`.
* 12:11 UTC: PR #77 merged; branch fast-forwarded to `main` (`c0e44d3`); follow-up PR #78 opened.
* 12:15 UTC: the orchestrator independently re-checked every T2-N01 certificate
  (`T2-N01_irdcs-odd-and-divisible-moduli/orchestrator_check/`). All accepted.
* ~12:30 UTC: research workflow `wf_7d04e5d7-c53` finished.
  * T2-N01:
    * odd IRDCS at the new lengths 102..106;
    * every modulus divisible by 4 at 35 lengths, 314..323 and 325..349 (MathOverflow knows only 344);
    * Lemma C (`PROOF_DRAFT`; the orchestrator re-derived it): divisible by 4 for all large n reduces to odd IRDCS
      for all large lengths;
    * Theorem A (`PROOF_DRAFT`, narrow): no-go for single-class lane-lifting systems;
    * no odd IRDCS of length <= 112 contains modulus 3 (SAT, no DRAT);
    * Emanuel's E2, read literally, fails in his own length-83 example.
  * T2-R05:
    * (H4) pinned, manifest `b714ca56…96eb`, reproduced two ways;
    * header-fixed `certs_m4_v2/`;
    * README updated;
    * first full LaTeX draft `paper/main.tex` plus `refs.bib`, a static LaTeX checker, a printed 30-line reference
      checker, and `PART_II_OUTLINE.md` for the three-hits material (a human decision).
  * The dashboard and publication ledger were updated.
* ~13:00 UTC: wave A2 (`wf_e28940fb-773`) finished; all 6 agents returned.
  * Scouts: oeis 6, geometry-designs-codes 6, arxiv-conjectures 6 and curated-lists 6 candidates. With wave A's
    graphs (8) and numbertheory (7), that is 39 raw candidates.
  * Audits:
    * T2-R01: PARKED (also a public FrontierMath target);
    * T2-R02: PARKED. One publishable nucleus, the order-4 / 19-21 note. The audit also found an over-generalisation
      in `P02_STRUCTURE.md` and stale counts in `P02_STATUS.md`;
    * T2-R06: OWNED_BY_OTHER_SESSION. The GPT track exists as three byte-identical copies;
    * T2-R07..R12: RETIRE.
  * The table of contents was updated.
* 13:05 UTC: wave B launched (workflow `wf_6d431534-361`): a pool clerk assigning T2-N02+ IDs, adversarial openness
  checks with feasibility pilots on a shortlist of 6, three judges and a director.
* 13:07 UTC: PR #78 merged; branch fast-forwarded to `main`.
* ~13:20 UTC: wave B (`wf_6d431534-361`) failed completely. The pool clerk hit the account usage limit (reset 16:20 UTC),
  so no shortlist was produced and the judges and director had nothing to work on.
* 16:24 UTC: the user reported the limit reset; resumed. To save agent budget for real work, the orchestrator ranked
  the 39 scouted candidates itself from the scouts' structured records.
  * Output: `SCOUTING/CANDIDATE_POOL.md` and `candidate_pool.json`, with permanent IDs T2-N02..T2-N40: 6 SHORTLIST,
    6 SCOUTING, 24 PARKED, 3 REJECTED.
  * The table of contents lists every T2-N problem.
* 16:27 UTC: wave B verification launched (workflow `wf_b9144ea9-f59`): a hostile openness check and a feasibility pilot
  for each of T2-N02..T2-N07. PR #82 opened.
* 16:41–17:33 UTC: PRs #82, #83, #85, #88, #90 and #91 were merged by the user as they came. After each merge the branch
  was fast-forwarded.
* ~18:00 UTC: wave B verification (`wf_b9144ea9-f59`) finished; all 6 agents returned.
  * T2-N02: ACTIVE. Colour-swap clause of Pham's Conjecture 3.1.4 refuted; growth law confirmed for |P| <= 8. The
    orchestrator re-derived the counterexample independently (`SCOUTING/pilots/T2-N02/orchestrator_check/`).
  * T2-N03: PARKED. The structural shortcut came from a misread theorem.
  * T2-N04: PARKED. Needs a structural exhaustive method.
  * T2-N05: SCOUTING. Certifying pipeline built; cheap routes fail.
  * T2-N06: PARKED. A bounded 3 CPU-hour annealing lottery was started in the background by the orchestrator
    (`SCOUTING/pilots/T2-N06/campaign_2026-09-26/`, 4 runs × 2700 s, seeds 101–104).
  * T2-N07: PARKED. Swept by the author and AI-assisted solvers.
* 18:05 UTC: `PORTFOLIO.md` written (director decision; the judge panel was lost to the usage limit).
  * ACTIVE: T2-R05, T2-N01, T2-N02.
  * T2-N02 folder created; table of contents, dashboard and ledger updated.
* 18:08 UTC: wave C launched:
  * `wf_6c68bac1-4c7`: T2-N02 note package plus a proof attempt;
  * `wf_09d20794-199`: T2-N01 DRAT certification of E1(3), odd lengths >= 107, divisible-by-4 at 324 and < 314.
