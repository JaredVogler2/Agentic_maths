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
