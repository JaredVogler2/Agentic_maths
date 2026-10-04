# PS-L073 Water network design benchmarks: certified bounds for foss_poly_1, pescara, modena

**Status:** parked · **Track(s):** P, O · **Ladder level:** 2 · **Label:** `PARTIAL_PRIOR_ART` · **Portfolio role:** none

## The question
Can the least-cost pipe-sizing instances of Bragalli et al. (2012) that Tasseff et al. (arXiv:2010.03422) left open
(foss_poly_1, pescara, modena; also balerma) be closed or given tighter certified lower bounds?

## Why it matters
Benchmark closures matter to the MINLP/global-optimization community and, indirectly, to water utilities' design tools.

## Why an agent can win here (§5)
Weakly: verifying a design is cheap (about 1 s with an independent 50-digit hydraulic solve), but closing instances
needs strong global B&B (days of Gurobi on 36 cores left 4-34% gaps). See `lead.md`.

## Where things stand
- pescara is already closed in MINLPLib's definition: primal = SCIP dual = 1,837,440.41 (F01, `PARTIAL_PRIOR_ART`).
  Tasseff's pescara UB 1,798,252.52 is below that, so the instance definitions differ.
- foss_poly_1 (LB 27,269.65 / UB 28,462.34) and modena (LB 2,206,914.89 / re-checked UB 2,580,379.53) remain open
  as of 2026-10-04 (web-search level).
- Independent checker reproduces 8 published feasible designs (F02, `REPRODUCED_BASELINE`).
- The MINLPLib fosspoly1 points below 29,100 fail the head bounds by 5-7 m despite absolute infeasibility ≤ 8e-7; a
  2026 preprint's fosspoly1 UB 27,051 (tolerance 1e-5) lies below Tasseff's LB (F03, `OBSERVED_PATTERN`).
- OA/MICP pilot in HiGHS is far too slow (F04).

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | `PARTIAL_PRIOR_ART` | pescara closed in MINLPLib; foss_poly_1 and modena open; bound table |
| F02 | `REPRODUCED_BASELINE` | independent checker confirms 8 reference designs (shamir 419,000, hanoi 6,109,620.9, ...) |
| F03 | `OBSERVED_PATTERN` | absolute-tolerance artefacts give sub-lower-bound fosspoly1 "solutions" |
| F04 | `EXPERIMENTAL_SIGNAL` | HiGHS OA pilot: shamir bound 383,000 → 418,000 in 16 MILPs (419,000 not reached); fosspoly1 bound 25,670.64 |

## Next gate
Parked (deep_dive.md §5). Reopen triggers: a stronger solver route, or the owner choosing the benchmark-audit reframe.

## Owner tasks (≤10 min each)
1. Check the MINLPLib changelog/news for when and by whom the waternd_pescara dual bound 1,837,440.41 was added.
2. Open https://iwaponline.com/wst/article/92/12/1767/110469 (403 here): does it report bounds on pescara/modena/fossolo?
3. Google Scholar forward search of Tasseff et al. 2020 and Raghunathan 2013 (OpenAlex budget exhausted here).
4. Optional: decide whether to raise the S2 sub-lower-bound fosspoly1 observation with its authors (public contact
   is an owner decision, §3.4).
