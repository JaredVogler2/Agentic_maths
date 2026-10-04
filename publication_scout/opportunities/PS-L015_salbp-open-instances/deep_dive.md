# PS-L015 deep dive (2026-10-04, run claude/jolly-faraday-ydip6g)

## 1. Frozen statement
SALBP-1: given tasks 1..n with integer times t_i, a precedence DAG and cycle time c, assign every task to one station
k in {1,...,m} so that (i,j) arc implies station(i) <= station(j) and every station load is <= c; minimise m.
SALBP-2: given m, minimise c. Instances: Otto, Otto, Scholl (2013) SALBP-1 sets n in {20, 50, 50-permuted, 100, 1000}
(525 each; 5250 permuted) and the Kramer, Dell'Amico, Iori (2017) n in {250, 500, 750} sets; SALBP-2 versions as
used by Álvarez-Miranda, Pereira, Vilà (2024). A solution = proving optimality (matching certified lower bound and a
feasible assignment that passes an independent checker) for instances not previously proved optimal.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | Otto et al. 2013 data + Details xlsx (full_text, 2026-10-04) | 2013 per-instance LB/UB from SALOME (20-100 s): 339/525 Otto-1000 with LB<UB |
| strongest current work | yes | PrecPack arXiv:2609.17368 (full_text, 2026-10-04) | Otto-1000 SALBP-1: best published proof count 350/525 (BBR14 3600 s; Li et al. 2020 900 s); PrecPack 306 at 350 s; Otto-100: PrecPack 523/525 at 350 s |
| papers citing the strongest work | partial | PrecPack is 3 weeks old; citers of Morrison et al. 2014 not listed (OpenAlex budget exhausted) | none found |
| exact equations / distinctive numbers searched | yes | web search "Otto 1000 open instances", "350" proof counts; arXiv API newest 40 ALB papers | no 2024-2026 closure of Otto-1000 beyond 350 found |
| equivalent formulations / older terminology | yes | BPP-P (bin packing with precedence), BPP-GP (S1 covers both) | SALBP-1 = BPP-GP with t_ij = 0 |
| recent preprints (last 24 months) | yes | arXiv API listing to 2026-08-25 (titles) | only S1 targets this benchmark |
| theses / dissertations | no | not searched (time budget) | owner task |
| code and data repositories | partial | assembly-line-balancing.de (data, BBR code, full); PrecPack GitHub BLOCKED (403) | per-instance open list probably in PrecPack repo results; not reachable |
| author pages / errata | no | | |
| negative results that could rule out the idea | yes | S1 §4.3 | PrecPack is weaker than BBR14/Li at n=1000 (306 vs 350), showing the remaining ~175 are hard for all current methods |
| source that poses the question verbatim | yes | S1 §4.3.3: "identify the largest SALBP-I instances and Scholl BPP-P as areas for further improvement" | |
| competition (date checked 2026-10-04) | yes | S1 (Sept 2026), S4 (2024), S9 (2023) | active group (Baldacci/Wang/Wei/Xu) with public solver; Pereira/Álvarez-Miranda/Vilà group active on SALBP-1 and -2 |
| "assume it is already solved" | partial | S1 read in full; S4, S5, S6 not readable (paywall/403) | no evidence all closed; aggregated counts imply ~175 Otto-1000 SALBP-1 instances unproved by any single method |

Openness label: `OPEN_CONFIRMED_AS_OF_20261004` at the level of aggregate counts (about 175 of 525 Otto-1000 SALBP-1
instances; per-instance identity NOT established, because the only post-2013 per-instance results are in paywalled
supplements or the unreachable PrecPack repo). See F01.

## 3. Feasibility pilot
* A1 (`work/A1_checker_cpsat/`): independent SALBP-1 checker (from the definition) + CP-SAT model with station
  windows; 21 Otto instances (4 'open in 2013' n=20, 8 random n=20, 8 random n=100 plus check of 1); 1 worker, 30 s;
  every incumbent re-checked; mutated solutions as negative controls. See F02/F03.
* A3 (`work/A3_bbr_open_attempt/`): public BBR backtracking code (S3; patched MAX_N_TASKS 500 -> 1001, smaller hash)
  on Otto instance_n=1000_26 (2013: LB 515, UB 532), 1200 s limit, 1 core; stopped at 428 CPU-s (state space exhausted), LB 515 unchanged. See F04.

## 4. Scores
| # | criterion | score | evidence |
|---|---|---|---|
| 1 | Novelty opportunity | 2 | ~175 Otto-1000 instances are open per S1 Table 3, but no per-instance list is public to us and a 3-week-old open-source solver targets exactly this set. |
| 2 | Significance | 2 | Closing benchmark instances is an extra table entry unless backed by a new bounding method (lead record; S1 calls Otto-1000 "areas for further improvement", not an open question). |
| 3 | Agent comparative advantage | 1 | Specialist C++ BBR/BCP codes with years of tuning exist (S1 Table 1); our pilot CP-SAT model could not even close an n=100 instance (instance_n=100_430, gap 52..57 after 30 s). |
| 4 | Verification strength | 3 | Feasible assignments check trivially (F02), but optimality claims need BBR/LP-dual certificates that are not compact proofs. |
| 5 | Compute feasibility | 1 | BBR14 used 3600 s and memory limits per Otto-1000 instance (S1 App. C); our BBR attempt (1200 s budget) exhausted its 2e7-state space after 428 CPU-s with no LB progress on one instance (F04). |
| 6 | Data accessibility | 4 | Otto data downloaded (sha256 recorded); no explicit license, so not redistributed; Kramer sets not located. |
| 7 | Time to first falsifiable result | 2 | A single closure attempt takes hours; first-day run produced no closure (F04). |
| 8 | Path to MPU | 1 | Lead record: "pure closure without a method is unlikely to be publishable given PrecPack". |
| 9 | Prior-art saturation / competition | 1 | PrecPack (2026-09), R-BBR23, BBR14, Li et al. 2020, BCP22, SALBP-2 BBR 2024: crowded and active. |
| 10 | Venue fit | 2 | C&OR / EJOR / IJOC accept only with a methodological contribution. |
| 11 | Reproducibility | 4 | Public data and an MIT solver; our checker and scripts rerun in minutes. |
| 12 | Human-expert dependency | 3 | A new bounding method for SALBP would need OR expertise to position. |

Lead class (§5.1): benchmark closure in a crowded, actively engineered niche. Track-P gates: comparative advantage 1 < 3
-> FAIL. EV per run: P(correct and novel) low (needs new method), value low-moderate, P(terminal) very low on 4 CPUs;
lowest tier.

## 5. Decision
Gates: safety pass; data ethics n/a; IP pass; licenses: data no explicit license (do not redistribute), PrecPack MIT,
BBR code no license (used locally only, not committed).

High-ceiling test: does not hold (significance 2).

**PARK.** Reason: track-P gate fails (comparative advantage 1); active, better-equipped competitor released an MIT
solver three weeks ago; the remaining instances need days per instance on hardware we do not have; no per-instance open
list is reachable from this sandbox. Reopen only if (K-reopen) the owner obtains the PrecPack per-instance results and
a specific idea for a new lower bound (e.g. certified LP bound beating BINLB on the unproved Otto-1000 set) shows a gap
reduction on >= 5 of them in a pilot.
