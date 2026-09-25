# P02 yield gate: mining for almost-septuples (SG1)

Run 2026-09-25 on branch `claude/optimistic-babbage-asvdof`, in two attempts: attempt 1 from 10:30:20 UTC until a VM
restart at about 10:43:40, and attempt 2 from 13:02:59 to 13:45:30 UTC, continuing attempt 1's state. The
verification and the analysis were done afterwards, by 14:00. Conventions follow `research/P02_FROZEN_STATEMENT.md`.

Labels:
* `VERIFIED_FINITE_RESULT`: an exact finite computation. The miner's coverage claims are also conditional on (A1)–(A3)
  of `src/p02/EXTEND_README.md`.
* `EXPERIMENTAL_SIGNAL`: a rate, a heuristic or an extrapolation.

Every number below is recomputed from the stored files by the scripts in `results/P02/yield_gate/` (section 10).

## 0. Summary

**No septuple candidate appeared.** No 7-set was flagged by either miner search, by the generators' pair scans or by
the clique search, and `results/P02/candidates/` does not exist.

| step | what ran | result |
|---|---|---|
| 1. generators (10 min each, resumed) | `dkms_fast`, `order3`, `gibbs_irr` | 574 new sextuples, all of DKMS/order-3 type; `gibbs_irr` gave 0; no almost-septuple in any pair scan |
| 2. miner `main` (45 min, `--resume`) | 4,473 level-0 units, 99.96% certified | 0 new sextuples, 0 new almost-septuples, 0 flagged |
| 2b. targeted miner `typeab` (35 min) | 2,199 units, seeded with the type-A/B configurations, radii ×4 (level 0) and ×8 (level 1), 100% certified | 0 new sextuples, 0 new almost-septuples, 0 flagged. Its whole level-0 neighbourhood was closed |
| 3. clique search | 15,679 values, 109,114 signed edges | the 2,224 K6 are exactly the corpus sextuples; **0 K7** |
| 4. verification | both verifiers | every stored sextuple (2,224), seed line (2,373) and almost-septuple (5) as expected; corpus audit: 37,494 certificates, 0 failures |

Yield in one line: the gate spent 1.51 CPU-hours. The miners processed 6,672 units, all but two certified. They
found nothing beyond what was already known: no new sextuple, no new almost-septuple, no quintuple with three or more extensions,
no quadruple with a second compatible pair. The generators added 574 sextuples of a self-limiting type. Enlarging the
radius 4–8× on the same curves (852 units) found 0 new extensions.

**Recommendation (section 9): stop mining and move the effort to the families route.** Keep the miner only as a
cheap certified back-end for configurations that the families route produces.

## 1. What ran

| step | command (from the repository root, all under `nice -n 5`) | wall | CPU s | exit |
|---|---|---|---|---|
| dkms generator | `python3 -u -m src.p02.generators run dkms --name dkms_fast --max-effort 1 --no-isogeny-search --budget-seconds 600 --unit-timeout 120` | 10:30:20–10:40:30 | 345.1 | 0 (budget) |
| order3 generator | `python3 -u -m src.p02.generators run order3 --budget-seconds 600 --unit-timeout 120` | 10:30:20–10:40:30 | 427.8 | 0 (budget) |
| gibbs generator | `python3 -u -m src.p02.generators run gibbs --name gibbs_irr --quad-mode coset_irregular --budget-seconds 600 --unit-timeout 120` (attempt 1, a new run), then the same with `--budget-seconds 410` (attempt 2, resumed at unit 37) | 10:40:30–10:43:40, 13:02:59–13:09:59 | 546.1 | killed by the restart; then 0 (budget) |
| miner `main` | `python3 -u -m src.p02.miner --search-id main --resume --seeds results/P02/seeds results/P02/clique/new_sextuples.jsonl --budget-seconds 2700` (attempt 1), then `... --search-id main --resume --seeds results/P02/seeds --budget-seconds 2510` (attempt 2) | 10:40:30–10:43:40, 13:02:59–13:45:00 (2,711 s) | 2,331.2 | killed by the restart (last checkpoint 10:43:17); then 0 (budget) |
| miner `typeab` | `python3 -u -m src.p02.miner --search-id typeab --seeds results/P02/yield_gate/seeds_typeab.jsonl --no-known-seeds --r5 600 --r4 480 --growth 2 --max-level 3 --budget-seconds 2100` | 13:09:59–13:45:00 (2,101 s) | 1,758.8 | 0 (budget) |
| clique | `python3 -u -m src.p02.clique` | 13:45:00–13:45:30 | 17.7 | 0 |
| **total** | | | **5,420.7 = 1.51 CPU-h** | |

Notes on the table:
* The driver was `results/P02/yield_gate/gate_driver.py` in attempt 1 and `gate_driver2.py` in attempt 2. It ran
  at most two heavy processes at a time, and every budget carried over the restart: the wall time already used was
  subtracted.
* The clique file passed in attempt 1 (`results/P02/clique/new_sextuples.jsonl`) did not exist, so it had no effect.
* CPU comes from `wait4()` rusage at exit for attempt 2's processes. Attempt 1's processes that were killed have only
  10-second `/proc` samples, which undercount by up to 10 s each. For the two generator runs, the figure is the
  generator's own end event.
* The 1-minute load average during attempt 2 had median 3.8 (range 0.6–5.7). Another agent's P4 census job ran on one
  CPU throughout.
* Verification, audit and analysis took about 30 CPU-s more.
* All runs used committed code: git `8684daf` in attempt 1, `1ed2223` in attempt 2, with no modified code files
  (`runs.jsonl`); PARI 2.15.4 and cypari2 2.2.0.
* The code hashes (miner.py `f0d9f6d2…`, corpus.py `dd81ba57…`, clique.py `9ef3695d…`, extend.py `c395c228…`, mw.py
  `e081738a…`, generators.py `694e1677…`) are the same in both attempts (`pre_gate_snapshot.json`,
  `attempt2_start_snapshot.json`).
* The restart lost the miner units between the checkpoint at 10:43:17 and the kill, and gibbs_irr's unit in progress.
  `--resume` redid them.

## 2. Generators (step 1)

| run | units this gate | range covered | new sextuples | CPU s | sextuples per CPU-min (first run) | largest element (median / max digits) |
|---|---|---|---|---|---|---|
| `dkms_fast` (dkms, max effort 1, no isogeny search) | 2,130 (706 repeated hubs) | t of height 41 → 72 | 222 | 345.1 | 38.6 (133) | 49 / 131 |
| `order3` | 2,581 | Kubert u of height 66 → 80; 176 hubs used | 352 | 427.8 | 49.4 (134) | 22 / 126 |
| `gibbs_irr` (gibbs, coset_irregular) | 110 base triples in 2 invocations | triples of naive height 3 → 16 (88 regular); 228 irregular quintuples | **0** | 546.1 | 0 | – |

* Every written line passed both verifiers before it was written, and passed them again in step 4.
* The pair scans (sextuples sharing five elements, against each other and against `known.py`) found **no
  almost-septuple**: every `*.pairs.jsonl` is empty.
* None of the 574 new sextuples is in `known.py`. They are DKMS 3-cycles: the published DKMS 2017 mechanism,
  `src/p02/GENERATORS_README.md` §2.
* Yield per CPU-minute fell to 29–37% of the first runs'. The generators work outward in height:
  * dkms_fast was at t-height 41–72. Of its 1,424 new hubs, 911 had an uncertified rank and 403 a certified rank 0;
    155 hubs gave the 222 sextuples;
  * order3 was at u-height 66–80.
* `gibbs_irr`: every one of its 228 quintuples had a certified census at B = 100, on curves of rank 1 (117), 2 (105)
  or 3 (6), 5,361 points in all. They found **no sixth element**. This is `VERIFIED_FINITE_RESULT` on the chosen
  curves, and matches the empty `gibbs` and `gibbs_coset` runs of the build.
* The default-settings `dkms` run was not extended; `dkms_fast` is the setting the generators' README recommends for
  seeding.

## 3. Miner search `main` (step 2)

The configuration is unchanged since the search was created: r5 150, r4 120, growth 2, max level 3, effort0-first
triple rule, saturation 1000, known seeds. All seed lines of the step-1 runs were read in attempt 1's polls (2,373
seed lines in all). This put the corpus from 1,626 to 2,200 sextuples before the restart.

| | Q5 | Q4 | total |
|---|---|---|---|
| units (all level 0) | 1,392 | 3,081 | **4,473** (602 in attempt 1: units 3,018–3,619; 3,871 in attempt 2) |
| certified | 1,392 (100%) | 3,079 (99.94%) | 99.96% |
| per wall-hour in the mix | 1,849 | 4,092 | **5,940** (6,908 per CPU-hour) |
| per unit-hour (unit time only) | 5,089 | 6,628 | |
| seconds per unit: mean / median / p99 / max | 0.71 / 0.48 / 3.0 / 41.4 | 0.54 / 0.23 / 1.0 / 284.7 | |
| \|X\| histogram | {0: 198, 1: 1,194} | {2: 703, 3: 1,783, 4: 594, 5: 1} | |
| chosen curve's rank | 1–5 | 1–9 (mode 4) | |
| found by the unit or its joins | 0 sextuples, 0 almost-septuples, 0 flagged | 0 sextuples, 0 almost-septuples, 0 flagged, 0 triangles | **nothing new** |

**Rate trend.**
* The rate fell during the run: about 13.8k units/h in the first minutes of attempt 2, about 5k/h at the end. Mean
  s/unit rose from 0.19 to 0.60 (Q4) and from 0.42 to 0.75 (Q5).
* The queue is ordered by naive height, so later units carry larger numbers and new, harder curves.
* 99.6% of unit time is Mordell–Weil data: 2,640 of 2,658 s. Enumeration took 9.8 s for 320k points.
* Nine units over 30 s took 40% of the unit time (1,058 s). They are:
  * two **uncertified** Q4 units, `main:6162` (174 s) and `main:7350` (285 s). On every triple of these quadruples,
    `ellrank` gives equal bounds but one independent point is missing: the documented "some curves stay uncertified"
    case of the extension engine. These units make no coverage claim;
  * rank-5/6 Mordell–Weil builds of up to 179 s.

**After the gate**, 7,491 units are done in total. The queue holds 51,173 units: 43,682 still at level 0 (27,789 Q4,
15,893 Q5) and 7,491 re-queued at level 1. Over its whole life (7,491 units) the search itself has found **one**
sextuple, in the smoke run (section 7), and **no almost-septuple** besides the five of `known.py`. Those five were
derived by joins at initialisation.

## 4. Targeted search `typeab` (step 2b)

**Why.** `research/P02_STRUCTURE.md` shows three things:
* all five known almost-septuples are of type A (seed 2, DKP a, DKP b) or type B (seeds 1 and 3);
* each contains a twin-d quintuple (§0, §4);
* the DKMS/order-3 seeds that dominate `main` are self-limiting: the natural extension returns an element already
  present (frozen statement §4; `GENERATORS_README.md` §7).

`main` also works at level 0 in height order, so it would reach larger radii on these configurations only after
43,682 more units. So the census does suggest a separate search seeded with the type-A/B configurations only.

**Seeds** (`results/P02/yield_gate/build_typeab_seeds.py` → `seeds_typeab.jsonl`, 118 lines, SHA-256 `7cc8b51d…`,
manifest `seeds_typeab_manifest.json`):
* the 5 almost-septuples of `known.py`, as `almost_septuple` lines;
* the 26 **P4 sextuples** of the families census. The P4 sextuple is the six-element core shared by seeds 1 and 2
  (`research/P02_FAMILIES.md` §0 item 1, §3.4). 24 of them are not in `known.py`; the other 2 are seed 1 + x and
  seed 2 + x. The census file was read from the families step's scratch directory; its path and SHA-256 are in the
  manifest, and every set was re-checked exactly;
* Gibbs 1999 and Gibbs-6 + {e1, e2}, the "pattern" sextuples of STRUCTURE §3.1;
* the two multi-extension quadruples, Gibbs-6 and DKP-5;
* the one sextuple the miner found in the smoke run;
* 82 distinct **twin-d quintuples** T′ ∪ {d₊(T′), d₋(T′)}. They come from all 5,065 Diophantine triples of naive
  height ≤ 60, of which 97 are twin-d.

The run used `--no-known-seeds` and radii 600 / 480 at level 0 (4× `main`), 1,200 / 960 at level 1. The engine
settings were those of `main`, so a unit processed by both searches runs on the same curve.

| | Q5 | Q4 | total |
|---|---|---|---|
| units | 1,323 (L0 1,083, L1 240) | 876 (L0 529, L1 347) | **2,199**: all 1,612 level-0 units (queue exhausted at 13:34:16), then 587 of 1,612 level-1 units |
| certified | 100% | 100% | 100% |
| per wall-hour in the mix | 2,267 | 1,501 | **3,769** (4,501 per CPU-hour) |
| time | Mordell–Weil 1,158 s, enumeration 264 s | Mordell–Weil 75 s, enumeration 599 s | 9.84 M points; max unit 39.6 s |
| \|X\| histogram | {0: 973, 1: 342, 2: 8} | {2: 13, 3: 432, 4: 389, 5: 36, 6: 6} | |
| found | the 5 known almost-septuple quintuples (\|X\| = 2; three of them again at level 1) | 1 sextuple new to this search, already in the corpus (below) | **nothing new** |

* The one registered sextuple beyond the seeds came from unit `typeab:708`: the order3 seed with hub u = −64,
  {−33215/6624, −322/65, −339416/121095, 635385465/6917175776, 17152/94185, 4148109225/21080505824}, stored in the
  corpus since the smoke run. The quadruple {−33215/6624, −322/65, −339416/121095, 17152/94185} therefore carries two
  compatible pairs: that seed and the smoke run's miner-found sextuple. The smoke run found it the same way, in the Q4
  unit `main:1874` on this quadruple, which has the same two edges.
* Twin-d quintuples:
  * 81 of the 82 have **no sixth element** up to ĥ ≤ 1,200 on their chosen curves (certified; ranks 1–3);
  * one, from T′ = {−44/3, −60/11, −9/44}, has exactly one: x = −4420/3993, which completes one of the P4 seed
    sextuples.
* The P4 sextuples' 919 descendant units (Q5 \|X\| ≤ 2, Q4 \|X\| ≤ 6) contain no almost-septuple other than seeds 1
  and 2.
* The Q5 units made from Q4 + x (`expand_q4`) were 813 units, 785 of them with \|X\| = 0, and took 1,176 s: 56% of
  the search's unit time.
* Every extension that `typeab` found has canonical height ĥ ≤ 83.4 on its curve (3,452 extensions; 99% below 48),
  against radii of 480–1,200.

**Larger radii add nothing** (`radius_gain.py` → `radius_gain.json`, `VERIFIED_FINITE_RESULT` conditional on
(A1)–(A3)). 852 unit keys were processed at two radii, by `main` and `typeab` or at two levels of `typeab`, always on
the same curve.

| comparison | units | extensions gained | edges (low → high radius) | points (low → high) | unit seconds (low → high) |
|---|---|---|---|---|---|
| Q4, radius 120 → 480 | 74 | 0 | 83 → 83 | 22,192 → 533,673 | 13 → 43 |
| Q4, 120 → 960 | 95 | 0 | 112 → 112 | 24,717 → 1,854,283 | 18 → 189 |
| Q4, 480 → 960 | 252 | 0 | 252 → 252 | 732,858 → 2,975,344 | 78 → 296 |
| Q5, 150 → 600 | 191 | 0 | – | 25,658 → 323,490 | 150 → 99 |
| Q5, 150 → 1,200 | 44 | 0 | – | 11,347 → 589,005 | 18 → 68 |
| Q5, 600 → 1,200 | 196 | 0 | – | 237,396 → 755,845 | 72 → 89 |

* In every pair the two extension sets nest exactly: the high-radius set, cut at the low radius, equals the
  low-radius set. There were 0 inconsistencies, so two independent runs confirm each other's coverage.
* Unit seconds include the Mordell–Weil data. The effort-0 `ellrank` data are cached on disk across runs, so seconds
  are not comparable between rows; the point counts are.
* In `main` the extensions fill its whole ball: ĥ up to 119.5 at radius 120. This is because DKMS/order-3 seeds
  contain elements of large height, whose own 3-cycle partners are the extensions. For the type-A/B configurations
  the extensions are concentrated below ĥ ≈ 40–80.

**After the gate**, 2,199 units are done; 1,612 are queued (1,025 at level 1, 587 at level 2).

## 5. Clique search (step 3)

Run `corpus-20260925T134520Z-24065-a730a0` (exit 0; `results/P02/clique/report.json`):
* The graph has 15,679 distinct absolute values (31,358 signed vertices). 6,332 of them were new and were tested
  incrementally in 12.7 s.
* It has 109,114 signed edges, 20 of them zero-square.
* There are 4,448 maximal cliques of size ≥ 6, all of size 6.
* The K6 are 2,224 sets, **exactly the 2,224 corpus sextuples**: 0 new K6, 0 rejected.
* **0 K7.**

## 6. Verification (step 4)

`results/P02/yield_gate/verify_gate2.py` → `verify/verify_summary.json`. Verifier A is `verifiers/p02_verify.py`
(SHA-256 `4d0c6c5e…`). Verifier B was built with
`gcc -O2 -std=c99 -o …/p02_verify_B verifiers/p02_verify.c -lgmp` (source `ce279b79…`, binary `1bac868d…`).

| objects | certificates | expected | both verifiers |
|---|---|---|---|
| every almost-septuple of the corpus (5), as Q + [x, y] | 5 (stream) + full outputs under default, `--strict`, `--positive` | REJECT, NOT_SQUARE at exactly (6, 7) | 5/5 as expected, in every mode |
| every corpus sextuple | 2,224, default and `--strict` | ACCEPT | 2,224 ACCEPT from A and B in both modes; no zero square |
| every seed-file sextuple (dkms 201, dkms_fast 526, order3 1,646) | 2,373, default and `--strict` | ACCEPT | all ACCEPT from A and B in both modes |
| the 29 `sextuple` lines of `seeds_typeab.jsonl` (its almost-septuple lines are covered by the corpus rows) | 29, `--strict` | ACCEPT | all ACCEPT |
| random sample of stored sextuples (seed 20260925) | 60, full outputs saved | ACCEPT | 60/60 |
| the miner-found sextuple (smoke run) | 1, full outputs | ACCEPT | yes |
| the 12 largest quadruple graphs | base, base + [x], every pair [x, y] | pair accepted iff an edge | 12/12 |

In addition, `python3 -m src.p02.corpus --audit` re-verified every stored record with both verifiers: 37,494
certificates, 0 failures, 0 unverified records. `--summary` reports 0 anomalies and 0 flagged 7-sets. The full
outputs are in `results/P02/yield_gate/verify/objects/`.

## 7. Objects

**Septuple candidates: none.**

**New almost-septuples: none.** The corpus still holds exactly the five of `known.py`: seeds 1–3 and DKP a/b, the
7-sets matching `known.known_almost_septuples()` up to sign. So no novelty comparison is needed. Both searches
re-derived all five, and step 4 re-verified them.

**New sextuples.** The corpus grew from 1,626 to 2,224 during the gate (+598, all verified by both verifiers):
* 574 generator seeds (dkms_fast 222, order3 352), read by `main`;
* 24 P4 sextuples from the families census, read by `typeab`.

**None was found by a miner.** All 598 are outside `known.py`, but they come from published or already-documented
constructions (DKMS order-3; the P4 census of `P02_FAMILIES.md`). The only sextuple a miner has ever found is from the
smoke run, before the gate:

{−33215/6624, −322/65, −339416/121095, −43173/25760, 17152/94185, 46805/235872}

It is not in `known.py`, has 4 regular quadruples and 1 regular quintuple, and is re-verified in step 4. The gate
explains where it comes from (section 4, `typeab:708`).

**Quintuples with ≥ 3 extensions: none.** The `quintuples_multi` store is empty. No Q5 unit of either search had
\|X\| ≥ 3; the only Q5 units with \|X\| = 2 are the five known almost-septuple quintuples.

**Largest quadruple extension graphs.** These are the 4,338 stored graphs with \|X\| ≥ 3 (2,735 of them stored
during the gate: 2,378 by `main`, 357 by `typeab`).

| quadruple | \|X\| | edges | in `known.py` | certified radius |
|---|---|---|---|---|
| Gibbs-6 {81/1400, 5696/4725, 2875/168, 4928/3} (up to sign) | 6 | 1 | yes (Gibbs 2016) | 960 in this gate (curve of rank 5) |
| {243/560, 1100/63, 7820/567, 95/112} ⊂ seed 1 | 6 | 2 (a path through 1147/5040) | no | 960 in this gate (rank 4) |
| {51200/693, 497/990, 551/3080, 9163/92160} ⊂ DKP configuration | 6 | 2 (a path through 11825/2016) | no | 960 in this gate (rank 4) |
| DKP-5 {11825/2016, 51200/693, 9163/92160, 497/990} | 5 | 3 (the ladder) | yes | 960 in this gate (rank 4) |

* All four were first stored before the gate, at radius 120.
* The gate re-certified the same extension sets at radius 480 and 960: there is no seventh extension with ĥ ≤ 960 on
  those curves.
* The two quadruples outside `known.py` each have one further extension that is neither an element of the known
  configuration nor e±(Q4). In the orientation shown in the table, these are 1353429/59030480 (ĥ 22.7) and
  588302393/4312440 (ĥ 21.6) respectively.
* Six extensions equals Gibbs's count. The frozen statement §6 asks for *more* than six, so these are not a record.
* The largest graphs stored **during** the gate have \|X\| = 5: five quadruples, four of them in the P4
  neighbourhoods of `typeab`.

**How close anything came to a triangle.** A triangle in a quadruple graph would be a septuple. A path of two edges
x–y, x–z with y·z + 1 not a square is an almost-septuple (Q4 + x; y, z). Over all 4,338 stored graphs:
* the largest number of edges among any three extensions is **2**, in 24 graphs (25 paths);
* all 25 paths are the five known almost-septuples, five sub-quadruples each (`gate_summary2.json`,
  `qg_2paths_summary`);
* every other graph has at most one edge among any three extensions.

Every graph stored during the gate has exactly one edge, the pair of its parent sextuple, so no quadruple gained a
second compatible pair. The missing pairs y·z + 1 of the 25 paths are square residues at 23–29 of about 57 small
primes, as a random non-square would be. Nothing is numerically "almost" a square.

## 8. CPU used

| | CPU s | share |
|---|---|---|
| generators (dkms_fast 345.1, order3 427.8, gibbs_irr 546.1) | 1,319.0 | 24% |
| miner `main` | 2,331.2 | 43% |
| miner `typeab` | 1,758.8 | 32% |
| clique search | 17.7 | 0.3% |
| **gate total** | **5,420.7 (1.51 CPU-h)** | |

Verification (about 10 s), the corpus audit (6 s) and the analysis scripts (about 15 s) are extra.

## 9. Recommendation

**Stop mining, and move the effort to the families route.** The evidence:
1. **No yield of the target object.**
   * The 6,672 miner units of this gate (all but two certified; 1.14 CPU-h) found no new almost-septuple, sextuple,
     3-extension quintuple or second compatible pair. Neither did 7,491 units over the life of `main`, nor 9,690 miner units in
     all (about 1.4 CPU-h), apart from the smoke run's one sextuple.
   * The one-sided 95% upper bound on the almost-septuple rate is 3/9,690 ≈ 3·10⁻⁴ per unit, about 2 per CPU-hour
     (`EXPERIMENTAL_SIGNAL`).
   * A septuple needs one more square on top of an almost-septuple. Nothing in these objects makes that square
     likely (`P02_STRUCTURE.md` §5: it lies in no relation).
2. **Radius is not the bottleneck.**
   * Enlarging the radius 4–8× on the same curves found 0 new extensions in 852 units, at up to 75× the points.
   * The type-A/B neighbourhoods have all their extensions below ĥ ≈ 83.
   * This agrees with the SG2 censuses (seeds 1 and 2 are complete to ĥ ≤ 4000: `EXTEND_README.md`).
3. **The seed families are exhausted or self-limiting.**
   * dkms/order3 produce DKMS 3-cycles. Their quintuples have one sixth element: every Q5 unit of `main` in the gate
     had \|X\| ≤ 1. No almost-septuple arises among the 2,373 generator sextuples, or between them and the rest of
     the corpus (the miner's joins).
   * gibbs produced nothing in any mode: 529 + 101 + 228 certified quintuples.
   * The type-A/B seeds (known objects, P4 census, twin-d quintuples) were closed at level 0 by `typeab` with nothing
     new.

**Expected yield per CPU-hour if scaled anyway** (`EXPERIMENTAL_SIGNAL`, from this gate):

| source | units per CPU-h | sextuples per CPU-h | almost-septuples per CPU-h |
|---|---|---|---|
| `dkms_fast` generator (t-height 41–72) | 22,000 t-values (14,900 hubs) | 2,300 of DKMS type, falling with height (8,000 in its first run) | 0 in 526 records |
| `order3` generator (u-height 66–80) | 21,700 curves | 3,000 of DKMS type, falling (8,000 at first) | 0 in 1,646 records |
| `gibbs` generator, any mode | 700 triples | 0 | 0 |
| miner `main`, level 0 | 6,900 on average in the gate, about 5,000 at its end and falling; the 43,682 remaining level-0 units are about 6–9 CPU-h | about 0.9 found by the miner (1 event in 7,491 units; 95% interval 0.02–5) | 0 observed (upper bound above) |
| targeted search (`typeab` style, radii 480–1,200) | 4,500 | 0 new in 2,199 units | 0 observed |

**What to do instead, in order:**
1. **DKP a/b surfaces** (`P02_FAMILIES.md` §7; `P02_STRUCTURE.md` §7 item 1). These are self-squaring (k = 0): every
   rational point is an almost-septuple, and a septuple is one square condition on a surface known to have rational
   points. The open task is to compute the slices ρ = const or p = const modulo primes, bound their genera by the
   discriminant method of FAMILIES §4.2, and look for a genus-0 or genus-1 fibration.
2. **A dedicated type-A hub search** (STRUCTURE §7 item 3). Enumerate pairs (u, v) of coset points on a rank-4 hub
   curve E_T, set x = x(P_v ± R) and y = x(P_u ± R), and test u·v+1, u·x+1, v·y+1 (and x·y+1) exactly.
   * This is a different algorithm from the miner. The miner meets a type-A object only when five of its seven
     elements already sit in one registered sextuple.
   * The obvious hubs are the rank-4 hubs of seed 2 and DKP a/b (STRUCTURE §2.1). The P4 census gives more.
3. **Seed 3's 3-fold** (dimV 3, k 4, δ_Q 1), and the unseen self-squaring classes with a regular hub (STRUCTURE §6.2,
   §7 item 5).

**Keep the miner as a certified back-end.** Put every configuration the families route produces into a separate search:
* a seed file of `sextuple`, `almost_septuple`, `quintuple` and `quadruple` lines;
* `--max-level 0` and the default radii, which suffice by item 2;
* then rerun `python3 -m src.p02.clique`.

This costs 0.3–1 s per unit, 100% certified, and gives each configuration's complete extension graph up to the
radius.

If any further CPU goes to mining, spend it only on such targeted seeds, with three changes:
* `--unit-timeout 60`: nine Mordell–Weil outliers took 40% of `main`'s time;
* `--no-expand-q4`: the Q4 + x quintuples took 56% of `typeab`'s time for nothing;
* no deeper levels.

Do not continue `main`'s DKMS-dominated queue or the generators for this purpose.

## 10. State left, commands to continue, files

Both searches stopped on their budgets at a checkpoint, with no lock held. Each can be resumed from the repository
root:

```
# main: 7,491 units done, 51,173 queued (43,682 at level 0, 7,491 at level 1); params stored at creation
nice -n 5 python3 -u -m src.p02.miner --search-id main --resume --seeds results/P02/seeds --budget-seconds N
# typeab: 2,199 units done, 1,612 queued (1,025 at level 1, 587 at level 2)
nice -n 5 python3 -u -m src.p02.miner --search-id typeab --resume --seeds results/P02/yield_gate/seeds_typeab.jsonl --budget-seconds N
python3 -m src.p02.miner --search-id main --status        # or --search-id typeab
nice -n 5 python3 -m src.p02.clique                         # after any miner run
```

After a VM restart, the same `--resume` command continues exactly (`MINER_README.md`). The generator runs resume with
their own commands (`GENERATORS_README.md` §4). Reproduce this report's numbers with:

```
python3 results/P02/yield_gate/analyze_gate2.py      # -> gate_summary2.json
python3 results/P02/yield_gate/radius_gain.py        # -> radius_gain.json
python3 results/P02/yield_gate/verify_gate2.py       # -> verify/ (both verifiers)
python3 -m src.p02.corpus --audit
```

Files in `results/P02/yield_gate/`:
* the drivers `gate_driver.py` (attempt 1) and `gate_driver2.py` (attempt 2);
* `progress.json` (steps, attempts, exit codes, CPU, load samples) and `progress_attempt1_final.json`;
* `pre_gate_snapshot.json` and `attempt2_start_snapshot.json`;
* `cpu_sampler.py` and `cpu_samples.json` (attempt 1);
* `build_typeab_seeds.py`, `seeds_typeab.jsonl`, `seeds_typeab_manifest.json` and the start marker
  `seeds_typeab.READY`;
* `analyze_gate2.py` → `gate_summary2.json`, `radius_gain.py` → `radius_gain.json`, and `verify_gate2.py` →
  `verify/`;
* `logs/`, with one log per process and `driver.log`.

`analyze_gate.py`, `gate_summary.json` and `verify_gate.py` are attempt 1's. `gate_summary.json` is a partial summary
written before the restart, and `verify_gate.py` never ran; `gate_summary2.json` and `verify_gate2.py` supersede
them.

The gate's processes also wrote these shared outputs:
* the ledger (`results/P02/ledger.jsonl`, 9,690 lines in all);
* `runs.jsonl`;
* the corpus stores;
* the clique cache;
* `miner_state/{main,typeab,curves.jsonl,rank0_cache.jsonl}`;
* the generators' files in `results/P02/seeds/`.

Nothing was committed, and no source file was changed.

## 11. Caveats

* Coverage claims are per unit and per curve, conditional on (A1) rank certified, (A2) saturation only below 1000 (and
  at 2), and (A3) PARI heights. The two uncertified `main` units make none.
* The upper bounds and yields are for this machine, these seed families and these heights. They say nothing about
  configurations outside the explored neighbourhoods.
* The P4 sextuples were taken from the families step's scratch files (SHA-256 in the manifest). The families
  document still lists `results/P02/families/p4_census.json`, which does not exist yet. Every set was re-checked
  exactly and by both verifiers here.
* Novelty is relative to `src/p02/known.py` only. As the frozen statement §6 requires, a web-enabled prior-art check
  is needed before calling any object new, including the two six-extension quadruples and the P4 sextuples.
