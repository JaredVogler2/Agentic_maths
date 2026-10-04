# PS-L046 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-03 (automated workflow run; orchestrator commits)
- Did:
  - Created the folder from the templates.
  - Novelty gate: read vdBE 1996 in full via Ermakov's thesis; arXiv API (10+ queries); WebSearch; Riordan–Walters
    2007, Georgakopoulos–Panagiotis 2021 and Virchenko–Cherkashin 2025 read in part. OpenAlex and Semantic Scholar
    were rate-limited.
  - Reproduced vdBE exactly (A0).
  - Built the full-history growth-process comparison (A1), an exact-rational certificate (A2) and an exact-hull
    cross-check (A3).
  - Monte Carlo of p_c(L) (A4) and a gauge of the BBW route (A5).
  - Brute-force history verifier (`verification/`).
- Found:
  - F02: the vdBE method gives exactly 0.5560829132.
  - F01: certified p_c^site(Z^2) ≥ 0.556788 (proof draft).
  - F03: the single-parent method is capped at 0.5567881; L-route ceiling ≈ 0.576 (MC); exact BBW route infeasible
    (s ≈ 80 needed).
  - No post-1996 rigorous lower bound found (OPEN_CONFIRMED_AS_OF_20261003, with the caveat that the citation APIs
    were blocked).
- Commits / CI: none (orchestrator commits).
- Next: red-team the reduction lemma; forward-citation check; A6 multi-parent / adaptive exploration (K3: ≥ 0.5575
  within 3 work blocks).

## 2026-10-03 ~21:15 UTC (run claude/jolly-faraday-v8tfe7, orchestrator)
- Red team SURVIVES_WITH_FIXES (independent exact certificate). Level 3 → 4. Declared a §9.6 signal.
- Wave 2 launched: full reduction proof, self-contained exact box checker, fidelity memo.
- Wave 2 (~21:35 UTC): PROOF_reduction.md (Theorem A; fair processing order not needed; Fisher's inequality p_c(S)+p_c(S*) >= 1 = vdBE Thm 2.2 is the input), exact box file + stdlib checker PASS at 0.556788 and 0.556780, controls fail; FIDELITY.md. Level 4 → 5.

## 2026-10-04 owner-directed finish run
- Hostile-refereed F01 `PROOF_reduction.md` across 20 explicit failure modes: `SURVIVES_WITH_FIXES`; no theorem-breaking gap found.
- Promoted ladder 5 → 6. The adaptivity/tree-posterior, global iid coupling, cavity induction, and corner-reduction steps were explicitly challenged and survived.
- Added `verification/verify_publication.sh` and `.github/workflows/ps-l046-publication.yml`; level 7 is withheld until the clean CI execution is green.
- Novelty remains conditional: do not call the 0.556788 bound a record until forward-citation/specialist bibliography is closed. Human probabilist review remains required before external use.
