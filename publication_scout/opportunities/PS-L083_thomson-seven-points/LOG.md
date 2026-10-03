# PS-L083 log

Append-only. One dated entry for every run that touched this folder.

## 2026-10-03 (run claude/jolly-faraday-ajtslt, high-ceiling probe agent)
- Did: §8.5 probe. Created the folder. Froze the statement and read the intros of Schwartz 2301.05090v4 and
  1001.3702v5 and Kryvonos-Liehr-Taylor 2609.22077v1. Checked forward citations (Semantic Scholar) and ran web, arXiv
  and Wikipedia searches; read the READMEs of two GitHub repositories. Wrote the ball-arithmetic verifier and a float
  cross-check, a B&B prototype with a stratified Knuth tree-size estimator, and an interval-jet local convexity box.
- Found: F01, a public Lean 4 proof of the exact question (S4, 2026-09-27, AI-agent produced, unrefereed), with log
  and s = 2 also done (S6) → `PRIOR_ART_COLLISION`, killed. F02, the verifier reproduces E for N = 4-7 and certifies
  the PBP as a strict local minimum mod SO(3) (λ = 0.0092); the PBP is a saddle for s > 2. F03, brute B&B is
  infeasible: N = 4 needs about 1e6 boxes, N = 7 at least about 2e13.
- Compute: one core (two in parallel for one ~8-minute step); about 35 CPU-minutes in total.
- Blocked sources: GitHub REST API for the S4/S6 repositories (not enabled; READMEs read through raw URLs); OpenAlex
  (rate limit).
- Commits / CI: none (the orchestrator commits).
- Next: none; killed.
