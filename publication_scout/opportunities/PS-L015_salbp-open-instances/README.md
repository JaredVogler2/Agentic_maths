# PS-L015 Open SALBP-1 / SALBP-2 instances in the Otto et al. (2013) benchmark

**Status:** parked · **Track(s):** P · **Ladder level:** 2 · **Label:** `REPRODUCED_BASELINE` · **Portfolio role:** none

## The question
Prove optimality for the SALBP-1 Otto-1000 instances (and Kramer et al. 2017 n = 250/500/750 sets, SALBP-2 Otto
sets) that remain unproved.

## Why it matters
Benchmark closure in assembly-line balancing; publishable only with a new bounding method (lead record).

## Why an agent can win here (§5)
It cannot on present evidence: specialist BBR/BCP solvers, including the MIT-licensed PrecPack released 2026-09-15,
already target exactly these instances, and closures take hours to days per instance.

## Where things stand
- F01: about 175 of 525 Otto-1000 SALBP-1 instances have no published proof by any single reported method (best count
  350); per-instance list not reachable; PrecPack names Otto-1000 as its next target.
- F02: optima reproduced on 20 instances by CP-SAT and public BBR; independent checker; 83/83 negative controls.
- F03: the site's 2013 xlsx "open" flags are stale (e.g. 4 n=20 instances flagged open solve in < 0.5 s).
- F04: 20-minute BBR run on Otto instance_n=1000_26: no closure.
- Decision: PARK (deep_dive.md §5).

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | `OPEN_CONFIRMED_AS_OF_20261004` | at most ~175 Otto-1000 SALBP-1 instances unproved (aggregate counts, upper bound); two active competitors (PrecPack, ZIB 26-03 DIDP) |
| F02 | `REPRODUCED_BASELINE` | 16/16 common optima agree (CP-SAT, BBR); 40 assignments checked independently |
| F03 | `VERIFIED_FINITE_RESULT` | 2013 xlsx open flags are stale; 4 flagged n=20 instances closed (15, 13, 13, 14) |
| F04 | `INFEASIBLE_WITH_CURRENT_RESOURCES` | BBR on instance_n=1000_26: state space exhausted after 428 CPU-s; LB stays 515; checked UB 540 |

## Owner tasks (each <= 10 min)
1. Open https://github.com/Sunkanghong-Wang/PrecPack (blocked from sandbox) and check for per-instance result files
   for Otto-1000 / Kramer sets; drop them into `work/data_external/`.
2. Read the SALBP-2 BBR paper (doi:10.1016/j.cor.2024.106597; UPCommons copy returned 403) and note the exact
   solved counts and whether per-instance results are published.
3. Check whether Morrison et al. 2014 (EJOR 236(2):403) supplementary material lists per-instance Otto-1000 results
   (PrecPack App. C confirms an "official supplement" exists). Also read Pereira 2015 (IJPR 53(11):3327) for which of
   the 175 open instances got raised lower bounds, and check github.com/Kurorororo/didp-best-known-solutions.
4. Confirm the data license / terms of assembly-line-balancing.de (no license found on the page).

## Red team
2026-10-04: all findings survive; see `red_team/RED_TEAM_2026-10-04.md` (reproduce: `cd red_team && gcc -O2 -o ideal_dp ideal_dp.c && python3 rt_verify_n20.py && python3 rt_count_xlsx.py`).
