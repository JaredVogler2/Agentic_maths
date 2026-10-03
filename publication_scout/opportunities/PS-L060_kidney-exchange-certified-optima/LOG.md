# PS-L060 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-03 (run claude/jolly-faraday-7qhvlh, deep-dive agent)
- Did: created the folder. Read S1 (arXiv:2504.04091v2) in full text; downloaded the 180 instance graphs (Glasgow
  DOI 10.5525/gla.researchdata.1878) and S3's code README/reader; queried the S1 results app over its websocket for
  all 432 groups (number solved optimally) and for LP value/gap on 5 groups; forward-citation search via Semantic
  Scholar (OpenAlex rate-limited, GitHub search blocked); arXiv listing to 2026-09-17; found and inspected S5
  (Petris et al., IJOC 2025 BPC, results xlsx). Wrote an independent PIEF/CF-CYCLE + PIEF-CHAIN HiGHS solver with an
  exact integer-arithmetic LP dual bound, a definition-level checker, negative controls, and a CP-SAT second exact
  computation. Pilot on group (500, 0.10|R|, 4, 8, weighted) instances 0 and 1.
- Found: F01 census (296-371 weighted instances open, 0 unweighted, all at |R| >= 500, 25 groups solved by no method);
  F02 reproduction (50/50 optimal, means match S1 within rounding; 42/50 LP-certified; CP-SAT 20/20 agree; checker
  84/84; negative controls 9/9); F03 pilot (instance 0: HiGHS-claimed optimum 24,000, certified interval
  [24,000, 24,025]; instance 1: certified interval [26,576, 26,802], time limit). Documentation discrepancies in S1/S2 (weight range, README key name).
- Decision: PARK (track-P gate fails on comparative advantage); re-open conditions in deep_dive §5.
- Compute: about 1 CPU-hour total (single core; a short overlap of two single-thread jobs).
- Commits / CI: none by this agent (orchestrator commits).
- Next: only if re-opened: per-instance status from S1 (owner decision) or an exact MIP proof-log toolchain.

## 2026-10-03 (red team)
- Did: ran the red-team and independent-replicator role (§9.4) on F01-F03. All new code is in `red_team/replication/`
  and none of it reuses this folder's code:
  - census re-count by two routes, plus a check against the 80 weighted margins of S1 Table 10;
  - own loader and checker;
  - own exact upper bound: an integer dual with an exact cycle check, plus a walk dynamic program for chains;
  - SCIP MIP (a different solver), run with relative gap 0;
  - 26 negative controls and boundary tests, including brute force on a tiny instance;
  - about 25 minutes of novelty search (web, Manlove publication page, Semantic Scholar, OpenAlex, arXiv API,
    thesis search).
- Found:
  - F01 replicated exactly: [296, 371], 25 groups in which nothing was solved, 80 of 80 Table 10 margins agree.
  - F02 replicated: 80/80 solutions feasible; 42/50 optima certified by the red-team exact bound; SCIP agrees on the
    other 8/8; group sums equal.
  - One F02 sub-claim REFUTED and corrected in FINDING.md: the published interval [429.695, 429.805] admits 429.7
    *and* 429.8, so the sum 4297 is not pinned by published data alone.
  - F03 primals and certified intervals [24,000, 24,025] and [26,576, 26,802] replicated.
  - No literature collision found.
- No label downgraded. Ladder level stays 2. PARK decision endorsed.
- Self-found pitfall: OR-Tools' default relative MIP gap of 1e-4 made SCIP report a false "OPTIMAL" (10,651 vs
  10,652); re-run with gap 0.
- Report: `red_team/REDTEAM_2026-10-03.md`. Compute: about 10 CPU-minutes, single core.
