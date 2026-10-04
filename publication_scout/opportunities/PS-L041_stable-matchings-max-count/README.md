# PS-L041 Maximum number of stable matchings for small n (Knuth's problem, OEIS A357269)

**Status:** active · **Track(s):** P · **Ladder level:** 7 · **Label:** `INDEPENDENTLY_VERIFIED_CANDIDATE` · **Portfolio role:** exploratory (open §9.6 signal)

## The question
M(n) = maximum number of stable matchings of a stable marriage instance with n men and n women (complete strict
lists). Known exactly for n <= 5 (1, 2, 3, 10, 16; M(5) by Eilers' MiniZinc search, unpublished). Knuth 1976 research
problem; Gusfield-Irving 1989 Open Problem 1. Best published lower bounds (re-read 2026-10-03): 48, 81, 268, 365, 1000,
1690, 6472 for n = 6..12 (A357271 + Ong et al. 2025; the lead record's 71 and 330 were stale). A357271: "a(6), a(8),
a(10), a(12), and a(16) are also conjectured to be exact."

## Why it matters
Exact small values and good constructions are the data behind the asymptotic question (2.28^n lower vs 3.55^n upper);
the OEIS tables are the community's record of them.

## Why an agent can win here (§5)
Counting the stable matchings of an explicit instance takes milliseconds, so lower bounds are "discovery expensive,
verification cheap". Exact M(6) is blocked by scale (order-6 profile space ~1e13 times order 5).

## Where things stand
* **2026-10-04 — ladder 6 → 7.** The general F09 schedule-realisation proof was hostile-refereed and **SURVIVES_WITH_FIXES**; the classical reachability/downset dependency was bibliographically identified as the Irving–Leather / Gusfield–Irving rotation theorem rather than left as memory. A combined private note now isolates the publishable claim as new **lower bounds**, not exact maxima: 420 / 1855 / 9936 / 37622 at n = 9 / 11 / 13 / 15. The explicit counts remain stronger evidence than the mechanism proof because they were independently enumerated from the definition of stability by multiple solver engines.
* **2026-10-03 (v8tfe7) — current best certified lower bounds from this project:** M(7) ≥ 85 (F03), **M(9) ≥ 420,
  M(11) ≥ 1855, M(13) ≥ 9936, M(15) ≥ 37622** (F09, swap-schedule annealing; red team SURVIVES_WITH_FIXES), M(19) ≥ 666498
  (F06). Published bests: 81, 365, 1690, 7123, 27059, 637336. F06 is now a written theorem for all k (PROOF_DRAFT, red
  team SURVIVES). All record counts re-enumerated by third-party solvers (clingo, PySAT/CaDiCaL, Glucose) from
  definition-level encodings → ladder 5. Lower bounds only; AI-written encodings (correlated modelling step).
* **F06 (`CANDIDATE_CONSTRUCTION`, wave 2)**: an explicit "helix" family of odd-order instances whose rotation poset
  is H(2k^2; k, k+1) (rotation t covers t-k and t-k-1). Counts 3, 16, 81, 388, **1790**, **8048**, **35525**, 154684,
  **666498** for n = 3..19; bold = above the best published bound (1690, 7123, 27059 from Ong et al.; 637336 from
  A357271 at n = 19). It explains Ong's 81 and our 388 and contains M(3), M(5). Below A357271 at n = 17 and n >= 21.
  Recounted by three counters not used in the search; not yet red-teamed.
* F07: rotation-poset counter (about 50x faster); annealing at n = 11 also reached 1790; nothing at n = 13 by search.
* F08: generalised lags lose at even n; the family's growth rate is below 2.28, so it is a small-n phenomenon.
* **F03 (`CANDIDATE_CONSTRUCTION`)**: an order-7 instance with **85** stable matchings (published best 81); a second witness has 83.
* **F04 (`CANDIDATE_CONSTRUCTION`)**: an order-9 instance with **388** (published best 365), annealed from the
  published 365 instance.
* Both checked by an independent brute force over all perfect matchings and a rotation-lattice counter
  (`verification/check_claims.py`), plus the C search counter. Not yet red-teamed. AI-only, correlated evidence.
* F02: order 6, no instance above 48 by annealing, S3/Z6-invariant enumeration or a 600 s CP-SAT run (negative).
* F01: every published instance reproduced. F05: regular-group-invariant profiles enumerated for n <= 7.
* Decision (deep_dive.md): **GO** (small, for red team plus one follow-up run), M(6) line not reachable at this budget.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | REPRODUCED_BASELINE | published instances (48, 61, 81, 268, 365, 1690, 7123, 27059) recounted by two counters |
| F02 | OBSERVED_PATTERN | order 6: nothing above 48 found by three methods |
| F03 | CANDIDATE_CONSTRUCTION | order-7 instance with 85 stable matchings |
| F04 | CANDIDATE_CONSTRUCTION | order-9 instance with 388 stable matchings |
| F05 | OBSERVED_PATTERN | regular-group-invariant profiles: max 48 (S3), 28 (Z6); Z_p gives at most p (p = 3, 5, 7) |
| F06 | CANDIDATE_CONSTRUCTION | helix family: 1790 (n=11), 8048 (n=13), 35525 (n=15), 666498 (n=19), all above published |
| F07 | OBSERVED_PATTERN | fast rotation-poset counter; annealing n=11 -> 1733, 1790; n=13 no gain by search |
| F08 | OBSERVED_PATTERN | generalised lag schedules: even orders far below published; helix growth ~2.07 per order |

## Next gate
Level 8 is now the human/specialist bibliography gate: inspect the primary Irving–Leather / Gusfield–Irving theorem, Thurber 2002 and any current/unpublished Eilers/Biola lower-bound work; confirm no priority collision; then assemble the final expert-review packet. GitHub Actions are currently failing repository-wide before job startup, so a clean CI publication gate is also pending infrastructure recovery.

## Reproduce
`python3 verification/check_claims.py` (F03/F04), `python3 verification/check_helix.py` (F06) and `python3 verification/verify_all.py` (cross-checks, controls).
