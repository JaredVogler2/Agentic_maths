# PS-L079 deep dive: certified exact-AC optima for DNR benchmarks, and an audit of published loss values

Date: 2026-10-03 · Run: claude/jolly-faraday-03q2px · Author: deep-dive agent (Claude)

## 1. Frozen statement
Distribution-network reconfiguration for loss minimisation on the standard radial test systems (33-bus Baran-Wu,
69-bus, 84-bus TPC, 119-bus, 136-bus, ...): choose a spanning tree of the switch graph (all buses energised, radial)
minimising active losses under the exact AC power-flow equations (constant-power loads, slack voltage fixed) with stated
voltage limits. A *result* is (a) a certified optimum: an AC-feasible incumbent with rigorous loss enclosure plus a
rigorous lower bound for every other configuration (and every AC solution), and (b) an audit of published "optimal"
values against the certified numbers for a pinned data variant. Data variant pinned here: MATPOWER case33bw.m
(sha256 b40831ee..., `work/data/`), slack 1.0 p.u., no line limits.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | partly | Baran & Wu 1989 (data source, not read); Morton & Mareels 2000 (via S1 only; UNVERIFIED_FROM_MEMORY details) | brute-force enumeration of all 50,751 trees of the 33-bus is old (F01) |
| strongest current work | partly | Khodabakhsh et al. arXiv:1711.03517 (full text, 2026-10-03); Gallego et al. 2022/2023 MILP (abstract via scout) | 33-bus optimum {7,9,14,32,37} 139.552 kW agreed by brute force, Benders, submodular, greedy; MILP "global" only for linearised model |
| papers citing the strongest work | no | - | next gate (Semantic Scholar citing list of S1, Jabr 2012) |
| exact equations / distinctive numbers | yes | "50751", "139.55", 69-bus "14, 57, 61, 69, 70" (WebSearch) | Thapar thesis/BEEI (snippet) reproduce 139.6 kW; 69-bus values conflict (S3) |
| equivalent formulations / older terminology | partly | "branch exchange", "brute-force", "spanning tree", MISOCP/convex models (Jabr 2012, Taylor-Hover 2012; bibliographic only) | MISOCP with SOC exactness may already certify 33/69/119 optima: NOT checked |
| recent preprints (24 months) | partly | arXiv 2409.09460 (title), 2412.14583 (title), 2406.11332 (title) | none read; none appeared to claim interval-certified exact-AC optima |
| theses / dissertations | partly | Thapar exhaustive-search thesis (snippet) | float exhaustive search on 33-bus |
| code and data repositories | yes | MATPOWER case33bw.m / case69.m (full); pandapower wheel listing | case69 in MATPOWER has NO tie lines; no open 69-bus tie-line data found |
| author pages / errata | no | - | - |
| negative results | partly | S1: DNR strongly NP-hard (simplified model) | larger systems (119/136/417/880) need B&B, not enumeration |
| source that poses the question verbatim | yes | S1 footnote 3: "we also believe that there are inconsistencies regarding the parameters of the network in the literature" | data-variant inconsistency acknowledged in print |
| competition (last 24 months) | partly | scout record (2026-10-02) + 2026-10-03 searches | steady MILP/MISOCP/metaheuristic stream; no certified-benchmark/audit paper found |
| "assume it is already solved" | partly | S1 and S3 read in full; Mahdavi 2021 review (snippet only) | the 33-bus optimum is settled folklore; certification "for all AC solutions" not seen |

Openness label: `PARTIAL_PRIOR_ART` (33-bus enumeration known) / `OPENNESS_UNCONFIRMED` for the residual question
(rigorous exact-AC certificates + audit across 33-136 bus), because the MISOCP literature was not read.

## 3. Feasibility pilot
Code under `work/A1_enum33/` and `verification/`; total compute about 4 CPU-minutes, 1 core.
* Enumeration: 435,897 5-subsets tested; 50,751 spanning trees = matrix-tree determinant (exact). 3 s.
* Float load flows: BFS (26 s) and polar NR (63 s) on all trees; agreement 2.1e-7 kW on 44,635 common trees; top-10 identical.
* Certificate (`verification/certify.py`, 8 s): Brouwer enclosure of the winner's AC solution
  [139.551347167774, 139.551347274333] kW, Vmin >= 0.93782; branch-flow lower bound valid for all AC solutions excludes
  all 50,750 other trees. Winner LB 139.551347221053 kW. Unique optimum certified (F03). Gap to runner-up 0.427 kW.
* By-products: 6,071 trees with no AC solution (certified, F04); no tree admits min|V| >= 0.95 (certified, F04).
* Audit pilot: Gautam et al. 139.1 kW for the optimal configuration is below the certified value for MATPOWER data (F05).
* 69-bus: matrix-tree count 407,924 with UNVERIFIED tie end points (11-43, 13-21, 15-46, 50-59, 27-65)
  (`work/A2_count69/count69.log`); enumeration (15.0M subsets, about 2 min) plus the LB filter is feasible in minutes
  once tie-line impedances are pinned to a citable source. Not run.

## 4. Scores (0-5)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 2 | 33-bus optimum known since 2000 (F01); only the rigorous all-solution certificate and the audit are possibly new, MISOCP literature unread |
| Significance | 2 | benchmark hygiene for a crowded applied field; S1 footnote 3 shows the community knows of data inconsistencies, but nobody posed "certify" as a question |
| Agent comparative advantage | 4 | the pipeline (enumerate/B&B + rigorous enclosure + monotone LB) ran end to end in about 1 h; an audit of dozens of papers is tedium |
| Verification strength | 5 | ball-arithmetic certificate, matrix-tree count, two float solvers, 4/4 negative controls, seconds to re-check |
| Compute feasibility | 4 | 33-bus 8 s; 69-bus about 408k trees, minutes; 119/136-bus need a tree B&B using the same LB (untested) |
| Data accessibility | 3 | 33-bus pinned; 69-bus ties, 84/119/136 data provenance not pinned (blocker) |
| Time to first falsifiable result | 5 | achieved in this run |
| Path to minimum publishable unit | 3 | "certified DNR benchmark suite + audit" (data paper / EPSR letter) if 69/84/119/136 certify and >= 5 published inconsistencies are documented |
| Prior-art saturation risk (5 = low) | 2 | very crowded field; MISOCP papers may already claim exact global optima |
| Venue fit | 3 | IEEE Access, EPSR, Data in Brief / Scientific Data style |
| Reproducibility | 5 | one command per step, minutes, standard Python + python-flint |
| Human-expert dependency (5 = low) | 4 | power-systems reviewer needed only for data-variant judgement |

Lead class (§5.1): unreproduced/fragile computational claims + clear metric. Track-P gates: advantage 4 >= 3,
verification 5 >= 3: pass. EV per run: modest; P(novel and publishable) about 0.3 given the unread MISOCP prior art.

## 5. Decision
Gates: safety PASS (benign engineering benchmarks); data ethics PASS (public test data); IP: none claimed; licenses:
MATPOWER BSD-3.

**Decision: KEEP_SCOUTING** (one more work block). The method works and certifies the 33-bus instantly, but the 33-bus
answer is folklore and the decisive novelty question (do MISOCP papers already certify 33-136-bus optima under exact
AC?) is open. Next gate (one block): (1) read Jabr-Singh-Pal 2012 / Taylor-Hover 2012 results and the citing list of S1;
(2) pin 69-bus tie data (and 84-bus TPC, 119-bus) from a citable open source; (3) run enumeration + certificate on
69-bus and a tree branch-and-bound with the monotone LB on 119-bus.

Pre-registered kill criteria (2026-10-03):
* K1: a published work (any year) already gives exact-AC global optima with a gap certificate (e.g. tight MISOCP +
  exactness check) for the 33, 69 and 119-bus systems, AND an audit/catalogue of published values exists -> KILL
  (or PARK as a track-O data release only).
* K2: citable data for at least three of {69, 84, 119, 136} cannot be pinned within one work block -> PARK.
* K3: the LB-based tree branch-and-bound does not certify the 119-bus within 4 CPU-hours -> scope reduces to <= 84
  buses; if that leaves no publishable unit, KILL.
* K4: fewer than 3 published "optimal" values are found inconsistent with certified optima for their own stated data
  -> the audit angle is dropped (benchmark release only, track O).

## 6. Final decision after red team (finalizer, 2026-10-03 22:21 UTC run claude/jolly-faraday-03q2px)
Red-team verdict: SURVIVES_WITH_CORRECTIONS (`red_team/RED_TEAM_2026-10-03.md`). A blind re-implementation (different
existence method, Krawczyk on the bus-injection equations; separately coded LB) reproduced the tree set, the
certificate, the 6,071 infeasibility certificates and the 0.941287133 voltage bound; no computational claim broke.
Corrections applied: F01 adds arXiv:2511.22957 (2026 brute-force confirmation, full text); F02/F03 state the
3,226-vs-12,613 comparison convention; F03 cites the radial load-flow existence literature (Chiang-Baran 1990; Wang et
al. 2016) and takes the intersected interval [139.551347221053, 139.551347231650] kW; F04 states that BFS fails on 6,116
trees (6,071 + 45 at the iteration cap); F05 allows a reporting/solver error and records the negative data-variant attack;
new F06 records that K1 is still unresolved (Hijazi-Thiebaux 2014 unread: PDF behind "request a copy").
Prior-art audit update for §2: "strongest current work" now includes arXiv:2511.22957 (full text) and Hijazi-Thiebaux
2014 (abstract). Novelty opportunity score stays 2; prior-art saturation risk stays 2.

**Final decision: KEEP_SCOUTING; status parked; ladder level 1, interpreted as openness of the narrowed residual
question only (rigorous all-solution certificates for a 33-136-bus suite), still OPENNESS_UNCONFIRMED pending K1.** No
level advance: the 33-bus certificate is a certified verification of a twice-confirmed known optimum, so it does not
count as level 2-5 progress on the residual. K1-K4 unchanged, none triggered yet. Next gate: as in `STATUS.md`.
