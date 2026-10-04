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

## 2026-10-04 (research/run-2026-10-04-2030-psl046; owner-directed finish run)
- Audited the complete F01 reduction line by line against the certificate semantics and coupling architecture.
- Hostile referee verdict: **SURVIVES_WITH_FIXES**. Two write-up issues fixed: (1) threshold-infimum witness; (2) global omega product-law proof rewritten blockwise to avoid conditioning sibling independence on latent xi.
- Refreshed novelty search through 2026: no rigorous lower-bound collision found; Oberly–Wierman 2024 explicitly state the 0.556 lower bound had not improved since 1996 while improving the upper bound.
- Added `literature/NOVELTY_AUDIT_2026-10-04.md` and private `manuscript/NOTE_draft.md`.
- F01 / opportunity promoted 5 → 7, label `INDEPENDENTLY_VERIFIED_CANDIDATE`.
- Next: human probabilist + primary-source/citation-chain review; A6 is an optional larger-gain extension.
- No public disclosure or contact.
