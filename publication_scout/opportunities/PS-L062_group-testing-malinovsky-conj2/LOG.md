# PS-L062 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-03 (claude/jolly-faraday-w0hui6)
- Did: created the folder from templates; read in full Malinovsky 2020 (arXiv v3) and Malinovsky-Skorniakov 2025
  (arXiv v1) and grepped the Malinovsky-Albert 2021 survey; ran citation checks (Semantic Scholar, Crossref) and web
  searches; wrote the novelty gate (deep_dive.md §1-2) before the main computation. Implemented an exact DP over all
  nested procedures (A), a GPTA evaluator with brute force over orders, a multiset DP (C) and an independent
  exhaustive simulator/verifier (B). About 25 CPU-minutes on one core.
- Found: baseline Table 1 (12 values), the Huffman bound and Yao-Hwang reproduced (F04). No violation for N<=6
  (5205 exact grid + 1400 exact random + 4950 float grid + 2000 float random instances) (F02). N=7: exact
  counterexample p=(3/10 x4, 3/8 x3), gap 567/320000, confirmed by B and C, robust to four readings of GPTA (F01);
  3432/6435 grid and 500/500 random N=7 instances and 60/60 random N=8 instances violate (float). OPT_nested = best
  adaptive pairwise procedure everywhere checked (F03). Paper inconsistency noted: Comment 1(e) quotes 3.8454 while
  Table 1 gives 3.8449 for the same orders.
- Commits / CI: none (orchestrator commits).
- Next: read the published TIT 2026 version, MCAP 2025 and the 2025 encyclopedia entry; statement-fidelity memo;
  red team and second-agent re-implementation; map the violation region at N=7 and try to prove N<=6.

## 2026-10-03 (claude/jolly-faraday-k2ueab)
- Did: workflow of three agents: blind Node.js replicator (no project code read), hostile red team + minimal-N scan
  (new C implementation, 1.75e8 exact instances at N <= 6, region proof at N = 7), statement-fidelity and novelty
  re-audit (all arXiv versions, MDSOAR copies, encyclopedia entry, Vilnius thesis). Orchestrator wrote the agents'
  reports to .md (subagents could not write .md files) and an independent SymPy check of the F05 bound.
- Found: F01 replicated exactly (label INDEPENDENTLY_VERIFIED_CANDIDATE); F05 family theorem (PROOF_DRAFT); F06
  pattern (OBSERVED_PATTERN); fidelity FAITHFUL_UNDER_LITERAL_READING_ONLY; no prior report. Level 3 -> 6.
- Next: correction-note draft (manuscript/), second rigorous positivity certificate for the 33 non-minimal orders,
  owner reads the IEEE TIT 2026 / ASMBI 2020 bodies.
- Level 6 -> 7 (same run): the finite headline F01 meets the §11 finite-claim minimums and the §9.6 fidelity check. Started the clean-checkout gate and correction-note draft (agents).

## 2026-10-03 — run claude/jolly-faraday-49ssgh
- F05: second, algorithmically different exact certificate (`verification/f05_bernstein_2026-10-03/`): Bernstein
  coefficients of Q_o strictly positive on [29289/100000, 38197/100000]^2 for 33/33 orders, Q_o ≡ 0 for LHLHLLH and
  HLLHLLH; 10/10 negative controls rejected; tree legality from 128 defect patterns. Corrected the FINDING's "> 0.28"
  claim: the true minimum is ≈ 0.0557. Adversarial red team (`red_team/F05_second_cert_redteam_2026-10-03/`): own GPTA
  simulator from Def. 1 re-read in arXiv v3, 70,000 exact spot evaluations, SURVIVES. F05 → INDEPENDENTLY_VERIFIED_CANDIDATE.
- Part C ahead of level 8: `verification/check_definition.py` (stdlib, 14 negative controls), `verify_publication.sh`
  (8 stages, manifest of 20 files, PASS last; 201 s locally), `.github/workflows/ps-l062-publication.yml`; C0
  `HARVEST.md`; correction-note draft `manuscript/note.md`; `expert_review/AUTHOR_BRIEF.md`.
- Level stays 7: level 8 needs the owner to read the published texts (IEEE/Wiley block the agent).
- CI: ps-l062-publication.yml green on `018335d5` (runs 37135385957 push, 37135434671 pull_request).
