# PS-L041 Maximum number of stable matchings for small n (Knuth's problem, OEIS A357269)

**Status:** active · **Track(s):** P · **Ladder level:** 3 · **Label:** `CANDIDATE_CONSTRUCTION` · **Portfolio role:** none (high-ceiling probe, 2026-10-03)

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

## Next gate
Red-team recount of F03/F04 and prior-art search for order-7 >= 85 / order-9 >= 388; done when a written red-team
report confirms or refutes both.

## Reproduce
`python3 verification/check_claims.py` (claims) and `python3 verification/verify_all.py` (cross-checks, controls).
