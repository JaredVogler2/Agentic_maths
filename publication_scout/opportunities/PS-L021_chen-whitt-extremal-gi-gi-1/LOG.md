# PS-L021 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-02 (daily discovery run; agent session, no commits by this session)
- Did: created the folder; read the 2022 correction in full, the 2021-04-04 preprint (display (1), Sect. 2), the 2020
  Algorithms paper and the PEIS paper; Semantic Scholar citation list of the 2021 paper (15 records); web searches.
  Froze the claim (STATUS.md). Reproduced the correction's Lemma 5 counterexample. A1: float screens (seeds 1–3) +
  exact grid searches + rationalisation; A2: steady-state lattice iteration, rigorous enclosures (ss_certify.py),
  Spitzer cross-check; A3: n = 1 proof sketch, mechanism, stationarity test. Verification scripts, Monte Carlo,
  smoothing bound, verify_publication.sh, manifest.
- Found: display (1) line 1 fails for k = 2, 3, 4 at n = 2, 3 (exact; F01) and at n = ∞ (upper k = 2, 3, 4, lower
  k = 2; F02); n = 1 holds (F03); nulls in F04. The k = 2 counterexample uses two-point F and G only. No published
  counterexample to Theorems 1–3 found in what was read; key sources unread (published paper, working papers, thesis).
- Stopped early: steady-state two-point screen (ss_screen.py) after 64 cases to free CPU.
- Commits / CI: none by this session (orchestrator commits). Gate run locally: verification/verify_publication.out.
- Next: obtain the published Theorems 1–3 and the working papers (human access may be needed); test lines 2–3 of (1);
  second rigorous steady-state implementation; smoothing for C3/S1; consider an expert-review packet.

## 2026-10-03 (daily discovery run; agent session, no commits by this session)
- Did: found the author-hosted PDFs through the Wayback copy of Whitt's paper index. Read in full: the published
  QUESTA 97 paper (Theorems 1 and 3, Sect. 1.1, 2.1, 2.2, 4), the correction, the cumulants WP (2022), the 2021b
  and two-point WPs, the published QUESTA 101 restatement, and Yan Chen's 2022 thesis. Also checked Páles–Szostok 2025
  and the Semantic Scholar/OpenAlex citers (OpenAlex was partly rate-limited). Wrote
  literature/HYPOTHESIS_MATCH_2026-10-03.md (counterexample × hypothesis table with quotes; kill criteria applied).
  Exact checks in work/A4_hypothesis_match/.
- Found:
  * All of C1–C4 and S1–S3 satisfy every stated hypothesis. Published Theorem 1 is steady-state only; the transient
    claims are in Theorem 3 and the QUESTA 101 display (1). Kill (a) is not triggered.
  * No prior k >= 2 counterexample was found. Kill (b) is not triggered.
  * F05: at n = ∞ the k >= 2 cumulants are always ordered, so moment failure needs mean failure (proof draft; exact
    swap-lemma check 60/60).
  * F06: Theorem 3 as stated is already contradicted by the k = 1 failures.
  * F07: every transient violation co-occurs with a mean violation (5 exact, 119 float, 0 "pure").
  * Negative for novelty: the k >= 2 failures are tied to the known mean failures, which narrows the margin.
- Level 5 → 6 (mechanism stated, hypotheses matched). Compute used: about 2 CPU-minutes.
- Commits / CI: none by this session.
- Next: search for a transient pure higher-moment counterexample (or an impossibility proof); human check of F05 and
  the hypothesis match; Google Scholar/MathSciNet check (owner).

- 2026-10-03 (bootstrap import, PS-L032/PS-L040 agent): copied PS-A02 files absent from this folder (`ACTIVE_PROJECTS/PS-A02_chen_whitt/`, `RED_TEAM/PS-A02_replication/`; branch `origin/claude/relaxed-euler-glw42o` @ `2d1b607c`) into `work/imported_PS-A02/` with a README; reference only, not re-run (no PARI/GP), not reconciled with F01–F07.
