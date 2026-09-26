# P02 hub search: every sextuple, almost-septuple and septuple through a hub triple

Written 2026-09-26 (about 01:05 UTC) on branch `claude/optimistic-babbage-asvdof` by the RUN agent of the hub-search
workflow. It covers **every hub run**:
* campaign 1: 2026-09-25, 14:44–17:13 UTC, runs `tier01`, `corpus`, `deep`, `tier01u`, `order4`;
* campaign 2 (`s2`): 2026-09-25, 18:47–19:21 UTC, stopped by a container restart, then resumed and completed
  2026-09-26, 00:07–00:53 UTC, runs `s2_*`.

The tool is `src/p02/hub.py` and `src/p02/hubsieve.c`; its mathematics, coverage semantics and review are in
`src/p02/HUB_README.md`. It was built, adversarially reviewed and fixed before campaign 2. Conventions follow
`research/P02_FROZEN_STATEMENT.md`.

Labels:
* `VERIFIED_FINITE_RESULT`: an exact finite computation. The coverage claims are also conditional on (A1)–(A4) of §1.
* `EXPERIMENTAL_SIGNAL`: a rate, a trend or an extrapolation.

**No septuple candidate.**
* No hub graph has a K4.
* Nothing was saved under `results/P02/candidates/`, which does not exist.
* The only almost-septuples found are the five known ones.
* Campaign 2 found no sextuple that was not already in the corpus.

## 0. Summary

| | campaign 1 | campaign 2 | both |
|---|---|---|---|
| hub records (certified) | 988 (973) | 432 (432) | 1,420 (1,405) |
| distinct hubs (certified) | 977 (962) | 427 (427) | 1,284 (1,269) |
| coset points | 46,745,061 | 29,283,199 | 76,028,260 |
| point pairs sieved | 1.24·10¹² | 2.02·10¹² | 3.26·10¹² |
| edges: R / non-R | 40,160,031 / 2,326 | 25,753,426 / 1,034 | 65,913,457 / 3,360 |
| K3 records (distinct sextuples) | 1,101 (286) | 464 (161) | 1,565 (334) |
| K4 − e records (distinct almost-septuples) | 56 (5) | 54 (5) | 110 (5) |
| K4 (septuples) | **0** | **0** | **0** |
| quintuples with ≥ 3 sextuple extensions | 0 | 0 | 0 |
| CPU-hours | 2.58 | 1.96 | 4.54 |

1. **No septuple** (`VERIFIED_FINITE_RESULT`; conditional on (A1)–(A4); per hub curve). Take any of the 1,269 certified
   hubs T, with its best coverage radius r(T). No rational Diophantine septuple contains T with its other four elements
   of canonical height ≤ r(T) on E_T. In particular:
   * the 130 sub-triples of the five known almost-septuples are all certified, to best radius 332.5–7000 (median
     1290.0; campaign 1: 223.7–3000, median 839.6);
   * the four sub-triples of the DKP quadruple are certified to 3703.8, 3310.5, 1308.6 and 1276.6;
   * the 24 order-4 triples with generators are certified to height 50,000 (12 of rank 2) and 100,000 (12 of rank 1).
2. **No new almost-septuple.** The 110 K4 − e records are exactly the five known almost-septuples (Gibbs 2016 seeds 1–3,
   DKP a, DKP b). Each is found from exactly its 10 sub-triples inside Q, on every record of those hubs, and from no
   other hub. Their non-hub elements have ĥ ≤ 21 on every hub curve (§5).
3. **Sextuples.** There are 334 distinct sextuples: 21 `known.py`, 259 corpus, and 54 that were new to the corpus. All
   54 are DKMS 3-cycles found in campaign 1: members of a known family, not new mathematics. Campaign 2's 161 were all in
   the corpus already. Every one of the 983 breadth hubs lists exactly its parent corpus sextuples, no more and no fewer.
   No quintuple has three or more sextuple extensions.
4. **Where the structure is** (`EXPERIMENTAL_SIGNAL`, §8).
   * 99.995% of all edges are R-edges (regular quintuples).
   * Every non-R edge that lies in no sextuple of its hub has its larger end at ĥ < 46.
   * In the campaign-2 graph files, none of the 1.8·10¹² point pairs whose larger end has ĥ ≥ 50 is a non-R edge.
   * Deepening therefore adds nothing: the six most productive hubs, taken 2.2–2.5× beyond their campaign-1 radius,
     show exactly the same non-R edges, K3 and K4 − e (§3.4). So do all 120 tier-0 hubs rerun in campaign 2 (median
     radius gain 1.55×; 150 of 150 nesting checks consistent, §9).
5. **CPU.** Campaign 1 used 2.58 CPU-h. Campaign 2 used 1.96 CPU-h: 1.05 before the restart and 0.91 in the
   resumption. The total is 4.54 CPU-h (§10).
6. **Recommendation** (§11): **stop the hub search as a discovery tool.** Neither depth nor breadth over the corpus has
   yielded anything. Keep it as the certified back-end that lists everything through the sub-triples of any genuinely new
   configuration. The families route of `P02_YIELD_GATE.md` §9 should produce those configurations.

## 1. Method (summary of `src/p02/HUB_README.md` §1–§4)

A **hub** is a rational Diophantine triple T = {a, b, c}. Let E_T : y² = (ax+1)(bx+1)(cx+1) and S = (0, 1). A rational
x ≠ 0 extends T (ax+1, bx+1, cx+1 all squares, 0 counted as a square) iff x = x(P) for a point P of the coset
S + 2E_T(Q) (`mw.py` §1).

The **hub graph** has the values x(P) ∉ T ∪ {0} as vertices, and an edge {u, v} whenever uv + 1 is a rational square. Then:
* a **K3** {u, v, w} is exactly a sextuple T ∪ {u, v, w};
* a **K4 minus the edge {x, y}** is exactly an almost-septuple (Q; x, y) with T ⊂ Q. Here Q is T plus the other two
  vertices; 20 of the 21 conditions hold and only xy + 1 fails;
* a **K4** is exactly a septuple containing T.

An almost-septuple (Q; x, y) is seen from its 10 sub-triples T ⊂ Q and from no other hub: if T contains x, the other
extension y does not extend T.

**R-edges.** Let R = (1/abc, rst/abc) ∈ 2E_T(Q). The R-edges {x(P), x(P ± R)} are the regular quintuple extensions
T ∪ {u, e±(T ∪ {u})}. They are predicted from lattice coordinates, and every one must be confirmed by the exact test.
Every other edge ("non-R") is an irregular quintuple T ∪ {u, v}.

**Search.**
* `mw.TripleMW` computes the Mordell–Weil data: ellrank up to effort 3 plus the isogeny class, ellsaturation at primes
  < 1000, the φ-rank 2-saturation check, and the torsion.
* The coset points of canonical height ĥ ≤ B are enumerated completely: Fincke–Pohst on the height form, with every
  torsion translate. B comes from a point budget N and a height cap, or from a fixed height.
* The C sieve `hubsieve` keeps every pair whose test integer is 0 or a quadratic residue modulo 48 primes. It can keep
  too much, never too little. Every survivor is decided exactly (`gmpy2.is_square`).
* K3, K4 − e, K4 and the quintuples with ≥ 3 sextuple extensions are read off the graph.
* Every object is checked by **both** verifiers: `verifiers/p02_verify.py` in process, and `verifiers/p02_verify.c` in
  one `--stream` batch.

**Coverage** (`VERIFIED_FINITE_RESULT`, conditional). A hub is *certified* when three things hold:
* its rank is certified: the PARI 2-descent upper bound equals the number of independent points found;
* the enumeration is complete;
* the run-time (A2) check passes: R has lattice coordinates in ⟨G, E_tors⟩.

Then, under the four assumptions below, **every sextuple, septuple and almost-septuple (Q ⊃ T) whose non-hub elements
have ĥ ≤ radius on E_T is found**. The radius is per hub curve; heights on different curves are not comparable.
* (A1) the ranks from PARI's 2-descent are right;
* (A2) ⟨G, E_tors⟩ = E_T(Q). This is proved at primes < 1000 by ellsaturation and at 2 by the φ-rank; larger index
  primes are not excluded;
* (A3) PARI heights are accurate at 256 bits;
* (A4) the sieve is sound.

**Run-time checks on every hub** (`HUB_README.md` §3):
* every predicted R-pair is confirmed;
* 20,000 random pairs are decided exactly and compared with the sieve;
* every 64th point is re-tested against the triple conditions;
* the (A2) witness is recorded;
* every object is re-verified by both verifiers before it is stored.

## 2. What ran

All runs used the same settings:
* Bsat = 1000;
* ellrank effort ≤ 3 (≤ 5 for `order4`) plus the isogeny class;
* 48 sieve primes and one sieve thread;
* 20,000 random check pairs;
* 0 counted as a square (not `--strict`);
* corpus appends on.

The driver runs one hub process at a time, with a per-hub time limit and a session budget. Each run keeps its state in
`results/P02/hub/runs/<run>/`: `state.json`, one `hubs/<hub_id>.json` per hub, `hub_logs/` and `driver.log`.

### 2.1 Campaign 1 (2026-09-25, 14:44–17:13 UTC; `HUB_README.md` §7)

| run | hub list | parameters | outcome |
|---|---|---|---|
| `tier01` | `hubs_tier01_run.jsonl` (319 hubs): the 130 sub-triples of the 5 known almost-septuples (tier 0) and the sub-triples of the 21 `known.py` sextuples (tier 1). The run covered the 253 hubs whose rank was certified at effort 0, plus one uncertified hub; the other 65 went to `tier01u` | N = 5·10⁴, height cap 3000, 600 s per hub | 254 records, 253 certified |
| `corpus` | `hubs_corpus_run.jsonl`: the 378 sub-triples of the P4-census (type A/B) corpus sextuples, then the best 322 other corpus sub-triples by B_ref; certified rank 4–7 | N = 5·10⁴, cap 3000 | 700 records, all certified |
| `deep` | `hubs_deep.jsonl`: the type-A/B hubs and the twin-d hubs of the 5 almost-septuples (`P02_STRUCTURE.md` §2–4) | N = 2·10⁵, cap 6000, 1500 s per hub | 11 records, all certified |
| `tier01u` | `hubs_tier01u.jsonl`: the 65 tier-1 hubs not certified at effort 0 | N = 5·10⁴, cap 3000, 150 s per hub, 40 min | 29 tried: 20 records (8 certified) and 9 timed out; 36 never started |
| `order4` | `hubs_order4.jsonl`: the regular order-4 triples n = 2..8 (`structure.order4_family`) | height 3000, effort ≤ 5, 900 s per hub | 3 records (n = 2 certified, rank 0), 3 timed out, n = 8 not reached |

### 2.2 Campaign 2, `s2` (2026-09-25 18:47–19:21 UTC, then 2026-09-26 00:07–00:53 UTC)

`results/P02/hub/s2/make_lists.py` wrote the lists, deterministically from stored data. `results/P02/hub/s2/lane.py` ran
them in lanes: each lane is a sequence of driver runs with one hub process, and at most two lanes run at a time.

| list → run | hubs | what | parameters (all `--save-graph` except `corpus2`) |
|---|---|---|---|
| `t0_n75k`, `t0_n100k`, `t0_n125k`, `t0_n150k`, `t0_n200k` | 11, 26, 16, 38, 22 | the 119 tier-0 hubs not in `deep`. Each gets the largest point budget N ∈ {7.5, 10, 12.5, 15, 20}·10⁴ whose cost, predicted from its campaign-1 record (t = t_MW + a·N·B(N) + N²/5.6·10⁹, B ∝ N^{2/r}), is ≤ 35 s | N as named, height cap 12000, 300 s per hub |
| `t0_r3` | 6 | the rank-3 tier-0 hubs not in `deep` (capped at height 3000 in campaign 1) | N ≤ 4·10⁵, height cap 7000 |
| `miner_r3x`, `miner_r4` | 5, 9 | the sub-triples, not run before, of the one corpus sextuple found by a search rather than a generator: {−33215/6624, −322/65, −339416/121095, −43173/25760, 17152/94185, 46805/235872}. Rank 3 (without the R-of-order-3 hub `7baaf161b2fe92fc`) and rank 4 | rank 3: N ≤ 3·10⁵, cap 5000; rank 4: N = 10⁵, cap 12000 |
| `o4k` | 10 | the order-4 triples of certified rank 2 with generators. The list is `results/P02/order4/hubs_order4k.jsonl`, the one named in the resumption note; `s2_o4k` ran the same 10 hubs | height 50,000, 600 s per hub |
| `o4k1` | 12 | the order-4 triples of certified rank 1 whose generator the order-4 search found (`results/P02/order4/search/<id>.json`) | height 100,000, 600 s per hub |
| `o4k2` | 2 | the two certified rank-2 order-4 triples that the order-4 workflow added to `hubs_order4k.jsonl` at 2026-09-26 00:48 UTC (the list now has 12). This is the extra lane of the resumption note | as `o4k` |
| `deep2_r4`, `deep2_r5` | 2, 4 | the most productive hubs of rank 4–6 over all earlier records, by (K4 − e, K3, non-R edges). Chosen by `make_deep2.py --top 6`, run after `t0_n150k`: the four sub-triples of the DKP quadruple and two seed-1 hubs | rank 4: N = 3·10⁵; rank 5–6: N = 5·10⁵; cap 12000, 900 s per hub |
| `p4r3` | 97 | the certified rank-3 sub-triples of the 24 P4-census sextuples, never run before (campaign 1 used ranks 4–7) | N ≤ 2·10⁵, height cap 2500, budget 900 s: all 97 done |
| `corpus2` | 200 | the next corpus hubs after `corpus` in B_ref order: certified rank 5–7, R not of order 3 | as `corpus` (N = 5·10⁴, cap 3000), no graph files, budget 900 s: 172 done, 28 pending |

**Restart and resumption.**
* **Before the restart.** Lanes A (`o4k` → `t0_n200k` → `t0_n150k`) and B (`t0_n75k` → `t0_n100k` → `t0_n125k` →
  `t0_r3` → `miner_r3`) ran from 18:47 UTC.
* **The restart.** The container restarted at about 19:21 UTC and killed both lanes: `t0_n150k` had 11 of 38 hubs done,
  `miner_r3` 0 of 5. The phase-2 lanes (`o4k1`, `deep2_*`) had not started. Files persisted.
* **The resumption.** On 2026-09-26 at 00:07 UTC, `phase3.sh` resumed both runs; the driver repeated only the hub each
  had in flight. It ran the remaining planned steps in two lanes: E (`t0_n150k` → `make_deep2.py` → `deep2_r5`) and F
  (`miner_r3` → `miner_r4` → `o4k1` → `deep2_r4`).
* **Breadth.** `phase3b.sh` then spent the remaining CPU budget on two breadth steps: G (`p4r3`) and H (`corpus2`).
  `p4r3` was lane B's planned step and had never started; `corpus2` had been prepared but assigned to no lane.
* **The last order-4 hubs.** Lane I (`o4k2`, 00:51–00:53 UTC) ran the two hubs added to the order-4 list during the
  resumption.

## 3. Hubs processed

`results/P02/hub/s2/hub_table_all.tsv` has one row per record: run, hub, class, almost-septuple membership, rank and
bounds, regulator, torsion, certified, N, coverage radius, B enumerated, R and non-R edges, K3, K4 − e, K4, multi, maximum
degree and seconds. The full records are `results/P02/hub/runs/<run>/hubs/<hub_id>.json`, and
`results/P02/hub/s2/coverage_all.json` has the best certified radius of each distinct hub. `results/P02/hub/s2/report_all.py`
prints every table below.

### 3.1 Per run

The "certified radius" column is the canonical-height radius on the hub's own curve; "hub CPU s" sums the hub processes'
own timing.

| run | records | certified | ranks | points | pairs sieved | edges R / other | K3 | K4−e | K4 | multi | certified radius min / median / max | hub CPU s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `tier01` | 254 | 253 | 1: 5, 2: 1, 3: 37, 4: 100, 5: 79, 6: 27, 7: 5 | 10,103,721 | 2.4e+11 | 8,951,693 / 678 | 363 | 50 | 0 | 0 | 223.7 / 1412.2 / 3000.0 | 2165 |
| `tier01u` | 20 | 8 | 3: 3, 4: 14, 5: 2, 6: 1 | 299,022 | 4.2e+09 | 261,304 / 35 | 20 | 0 | 0 | 0 | 1858.7 / 3000.0 / 3000.0 | 1036 |
| `corpus` | 700 | 700 | 4: 180, 5: 202, 6: 213, 7: 105 | 34,982,212 | 8.74e+11 | 29,653,321 / 1576 | 701 | 0 | 0 | 0 | 238.9 / 543.6 / 3000.0 | 5280 |
| `deep` | 11 | 11 | 3: 5, 4: 5, 5: 1 | 1,360,103 | 1.23e+11 | 1,293,713 / 37 | 17 | 6 | 0 | 0 | 1136.0 / 3449.6 / 6000.0 | 725 |
| `order4` | 3 | 1 | 0: 3 | 3 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | n = 2: ∞ (rank 0) | 83 |
| `s2_corpus2` | 172 | 172 | 5: 59, 6: 82, 7: 31 | 8,600,000 | 2.15e+11 | 7,029,027 / 308 | 172 | 0 | 0 | 0 | 492.5 / 573.6 / 657.1 | 847 |
| `s2_deep2_r4` | 2 | 2 | 4: 2 | 600,000 | 9e+10 | 572,457 / 11 | 6 | 4 | 0 | 0 | 3310.5 / 3507.1 / 3703.8 | 330 |
| `s2_deep2_r5` | 4 | 4 | 5: 3, 6: 1 | 2,000,000 | 5e+11 | 1,808,107 / 26 | 10 | 6 | 0 | 0 | 669.0 / 1265.9 / 1308.6 | 400 |
| `s2_miner_r3` | 5 | 5 | 3: 5 | 179,789 | 3.44e+09 | 175,983 / 10 | 5 | 0 | 0 | 0 | 5000.0 / 5000.0 / 5000.0 | 118 |
| `s2_miner_r4` | 9 | 9 | 4: 9 | 900,000 | 4.5e+10 | 854,575 / 26 | 11 | 0 | 0 | 0 | 1471.1 / 1801.4 / 2025.2 | 209 |
| `s2_o4k` | 10 | 10 | 2: 10 | 97,922 | 6.63e+08 | 97,912 / 0 | 0 | 0 | 0 | 0 | 50000.0 / 50000.0 / 50000.0 | 968 |
| `s2_o4k1` | 12 | 12 | 1: 12 | 2,958 | 3.88e+05 | 2,944 / 0 | 0 | 0 | 0 | 0 | 100000.0 / 100000.0 / 100000.0 | 198 |
| `s2_o4k2` | 2 | 2 | 2: 2 | 8,434 | 1.85e+07 | 8,432 / 0 | 0 | 0 | 0 | 0 | 50000.0 / 50000.0 / 50000.0 | 72 |
| `s2_p4r3` | 97 | 97 | 3: 97 | 1,108,248 | 7.96e+09 | 1,063,963 / 244 | 97 | 0 | 0 | 0 | 2500.0 / 2500.0 / 2500.0 | 291 |
| `s2_t0_n100k` | 26 | 26 | 4: 25, 5: 1 | 2,600,000 | 1.3e+11 | 2,440,549 / 80 | 31 | 5 | 0 | 0 | 1250.7 / 1966.7 / 3221.0 | 783 |
| `s2_t0_n125k` | 16 | 16 | 4: 8, 5: 8 | 2,000,000 | 1.25e+11 | 1,836,991 / 51 | 20 | 4 | 0 | 0 | 999.3 / 1538.4 / 2538.4 | 454 |
| `s2_t0_n150k` | 38 | 38 | 5: 32, 6: 6 | 5,700,000 | 4.27e+11 | 5,063,186 / 131 | 55 | 17 | 0 | 0 | 502.6 / 1007.0 / 1381.2 | 878 |
| `s2_t0_n200k` | 22 | 22 | 5: 9, 6: 9, 7: 4 | 4,400,000 | 4.4e+11 | 3,772,508 / 94 | 34 | 12 | 0 | 0 | 332.5 / 575.6 / 966.5 | 591 |
| `s2_t0_n75k` | 11 | 11 | 4: 11 | 825,000 | 3.09e+10 | 772,376 / 40 | 17 | 6 | 0 | 0 | 1706.7 / 2070.6 / 3013.2 | 311 |
| `s2_t0_r3` | 6 | 6 | 3: 6 | 260,848 | 6.21e+09 | 254,416 / 13 | 6 | 0 | 0 | 0 | 7000.0 / 7000.0 / 7000.0 | 253 |
| **all** | **1420** | **1405** | | **76,028,260** | **3.26e+12** | **65,913,457 / 3360** | **1565** | **110** | **0** | **0** | | **15994** |

The `order4` records are n = 2, 3 and 4. n = 2 has certified rank 0, a finite coset and radius ∞. n = 3 and n = 4 are
uncertified: their bounds stay at [0, 2] and [1, 1] with no generator found.

### 3.2 Distinct hubs by class (best certified radius over all their records)

| class | distinct hubs | certified | ranks (certified) | regulator min / median / max | best radius min / median / max | gain over campaign 1 (median, hubs rerun in campaign 2) |
|---|---|---|---|---|---|---|
| tier 0 | 130 | 130 | 3: 11, 4: 49, 5: 51, 6: 15, 7: 4 | 4.98 / 140.04 / 68579.72 | 332.5 / 1290.0 / 7000.0 | 1.55× (120 hubs) |
| tier 1 | 144 | 131 | 1: 5, 2: 1, 3: 26, 4: 56, 5: 29, 6: 13, 7: 1 | 0.72 / 512.52 / 26701856.95 | 262.2 / 2739.5 / 3000.0 | – |
| corpus | 983 | 983 | 3: 102, 4: 189, 5: 261, 6: 295, 7: 136 | 1.21 / 745.20 / 1999998.06 | 238.9 / 586.4 / 5000.0 | – |
| order-4 | 27 | 25 | 0: 1, 1: 12, 2: 12 | 1.00 / 11.24 / 766.45 | 50000.0 / 100000.0 / ∞ | – |

The classes come from the hub lists' source tags:
* tier 0: a sub-triple of a known almost-septuple;
* tier 1: a sub-triple of a `known.py` sextuple, and not tier 0;
* corpus: a sub-triple of a corpus sextuple (`corpus`, `miner_*`, `p4r3`, `corpus2`);
* order-4: `order4`, `o4k`, `o4k1`, `o4k2`.

The 15 uncertified records are:
* the 12 `tier01u` records and 1 `tier01` record whose rank stayed uncertified at effort ≤ 3;
* the order-4 triples n = 3 and n = 4.

Every uncertified record states `NO COVERAGE CLAIM`.

### 3.3 Tier 0: the sub-triples of each known almost-septuple (best certified radius over all runs)

| almost-septuple | sub-triples inside Q (certified) | best radius, inside Q: min / median / max | sub-triples meeting x or y (certified) | best radius: min / median / max | ranks |
|---|---|---|---|---|---|
| seed 1 | 10 (10) | 669.0 / 1057.8 / 3449.6 | 20 (20) | 898.8 / 1815.2 / 6000.0 | r3: 2, r4: 12, r5: 15, r6: 1 |
| seed 2 | 10 (10) | 462.6 / 1395.5 / 3080.0 | 20 (20) | 332.5 / 1099.0 / 7000.0 | r3: 3, r4: 8, r5: 10, r6: 6, r7: 3 |
| seed 3 | 10 (10) | 527.7 / 1015.7 / 2538.4 | 20 (20) | 456.2 / 1485.1 / 3152.6 | r4: 12, r5: 11, r6: 6, r7: 1 |
| DKP a | 10 (10) | 437.8 / 1555.5 / 3703.8 | 20 (20) | 799.8 / 1886.6 / 7000.0 | r3: 4, r4: 12, r5: 13, r6: 1 |
| DKP b | 10 (10) | 888.7 / 1577.7 / 3703.8 | 20 (20) | 437.8 / 1772.0 / 7000.0 | r3: 3, r4: 14, r5: 11, r6: 2 |

Each object has 30 sub-triples: 10 inside Q, and 20 containing exactly one of x, y. The two DKP objects share the four
sub-triples of the DKP quadruple, so there are 130 distinct tier-0 hubs, and every one is certified. 120 of them were
rerun in campaign 2:
* the 119 not in `deep` ran in the `t0_*` runs, each at the point budget that costs about 35 s;
* `a2388335abc7cda8` ran in `deep2_r4`.

The other 10 hubs of `deep` stay at campaign 1's N = 2·10⁵ (radius 1136–6000). Every tier-0 hub, with every record, is
in Appendix A.

### 3.4 The deepened hubs (the most productive: K4 − e, then K3, then non-R edges)

| hub id | hub | r | Reg | records: radius (N) → non-R / K3 / K4 − e | seconds of the deepest |
|---|---|---|---|---|---|
| `4d9ae40f6c008d85` | {-11825/2016, -497/990, -9163/92160} | 4 | 49.7 | tier01: 1511.1 (50,000) → 6 / 3 / 2; s2_t0_n75k: 1851.0 (75,000) → 6 / 3 / 2; s2_deep2_r4: 3703.8 (300,000) → 6 / 3 / 2 | 178 |
| `a2388335abc7cda8` | {-51200/693, -11825/2016, -9163/92160} | 4 | 31.7 | tier01: 1350.9 (50,000) → 5 / 3 / 2; deep: 2703.4 (200,000) → 5 / 3 / 2; s2_deep2_r4: 3310.5 (300,000) → 5 / 3 / 2 | 152 |
| `db10d4ace3f9a9bc` | {-51200/693, -11825/2016, -497/990} | 5 | 91.8 | tier01: 508.2 (50,000) → 7 / 3 / 2; s2_t0_n150k: 788.8 (150,000) → 7 / 3 / 2; s2_deep2_r5: 1276.6 (500,000) → 7 / 3 / 2 | 132 |
| `79005b62566de852` | {-51200/693, -497/990, -9163/92160} | 5 | 103.8 | tier01: 521.2 (50,000) → 6 / 3 / 2; s2_t0_n200k: 906.8 (200,000) → 6 / 3 / 2; s2_deep2_r5: 1308.6 (500,000) → 6 / 3 / 2 | 91 |
| `70cbf09069e5b26b` | {-1100/63, -7820/567, -95/112} | 5 | 84.2 | tier01: 499.5 (50,000) → 7 / 2 / 1; s2_t0_n200k: 869.7 (200,000) → 7 / 2 / 1; s2_deep2_r5: 1255.1 (500,000) → 7 / 2 / 1 | 89 |
| `eaf606b57fd1fd1e` | {-7820/567, -95/112, -243/560} | 6 | 584.9 | tier01: 310.6 (50,000) → 6 / 2 / 1; s2_t0_n200k: 492.9 (200,000) → 6 / 2 / 1; s2_deep2_r5: 669.0 (500,000) → 6 / 2 / 1 | 88 |

These six hubs carry the most structure of all 1,284: the four sub-triples of the DKP quadruple (inside the Q of both
DKP almost-septuples) and two seed-1 hubs. Their radius grew 2.2–2.5-fold over campaign 1, with 6–10 times the points.
**The counts did not change**: the same non-R edges, K3 and K4 − e, all at ĥ < 25 (§8).

### 3.5 Order-4 hubs

* `o4k` and `o4k2` took the 12 rank-2 order-4 triples of `hubs_order4k.jsonl` to height 50,000. `o4k1` took the 12
  rank-1 order-4 triples with a generator to 100,000.
* Each hub graph is a union of R-4-cycles: there is no non-R edge and no K3, and nothing comes closer to a K4 than the
  4-cycles themselves. None of the cycles has a diagonal. So these hubs have no 4-cycle almost-septuple (20/21) and no
  septuple T ∪ {4-cycle} up to these heights.
* The order-4 search of `results/P02/order4/search/` had tested these cycles to radius 12,000 (rank 2) and 5,000
  (rank 1). Cut at those radii, the campaign-2 graphs contain exactly the cycles that search tested (§9). The hub search
  extends it 4.2-fold (rank 2) and 20-fold (rank 1) in height, and tests all pairs, not only the diagonals.
* At height 100,000 the elements reach about 87,000 digits, so more height is pointless. `P02_ORDER4.md` §5 proves the
  no-septuple statement outright for the triples whose curve G_T has rank 0.

### 3.6 Breadth: the miner sextuple, the rank-3 P4-census hubs, the next corpus hubs

| run | hubs | ranks | radius | K3 = parent corpus sextuples | non-R edges (inside the parents) | hub s |
|---|---|---|---|---|---|---|
| `corpus` (campaign 1) | 700 | 4–7 | 238.9–3000 | 701 = 701 | 1,576 (1,485) | 5280 |
| `s2_miner_r3` | 5 | 3 | 5000 | 5 = 5 | 10 (10) | 118 |
| `s2_miner_r4` | 9 | 4 | 1471–2025 | 11 = 11 | 26 (25) | 209 |
| `s2_p4r3` | 97 | 3 | 2500 | 97 = 97 | 244 (243) | 291 |
| `s2_corpus2` | 172 of 200 | 5–7 | 492.5–657.1 | 172 = 172 | 308 (293) | 847 |

On each of these 983 hubs the K3 are **exactly** the verified corpus sextuples containing the hub, compared through
canonical keys up to sign: no other sextuple, and no parent missing (`results/P02/hub/s2/parents_check.py` →
`parents_check.json`). There is no K4 − e. Two hubs of `miner_r4` meet two parents each: the miner sextuple and a sextuple of
the `order3` generator.

## 4. Septuples (K4): none

No hub graph of either campaign has a K4. No record lists a septuple candidate, and `results/P02/candidates/` does not
exist.

**Coverage statement** (`VERIFIED_FINITE_RESULT`, conditional on (A1)–(A4), per hub curve). Take any of the 1,269
certified hubs T, with its coverage radius r(T), the largest over its records. No rational Diophantine septuple contains T
with its other four elements all of canonical height ≤ r(T) on E_T. The radii are in §3 and in
`results/P02/hub/s2/coverage_all.json`. The strongest statements are:
* **Known almost-septuples.** All 30 sub-triples of each of the 5 known almost-septuples are certified, the 10 inside Q
  and the 20 meeting x or y. The smallest best radius is 332.5 and the median 1290.0. A septuple containing any three
  elements of one of these 7-sets must have its other four elements above that radius on the curve of those three.
* **The DKP quadruple** {11825/2016, 51200/693, 9163/92160, 497/990}. It has three sextuple extensions and lies in both
  DKP almost-septuples. Its four sub-triples are certified to radius 3703.8, 3310.5, 1308.6 and 1276.6 (ranks 4, 4, 5, 5).
* **The order-4 triples.** The 12 rank-2 triples of `hubs_order4k.jsonl` are certified to height 50,000, and the 12
  rank-1 triples with a generator to 100,000.

## 5. Almost-septuples (K4 − e): exactly the five known ones

| object | Q (as found, up to sign) | x | y | xy + 1 | hubs (records) | max ĥ of the 4 non-hub elements (min–max over hubs) | verifiers |
|---|---|---|---|---|---|---|---|
| seed 1 | {-1100/63, -7820/567, -243/560, -95/112, -1147/5040} | -38269/6480 | -196/45 | 1948081/72900 | 10 (22) | 12.99–16.63 | A REJECT [[6, 7]]; B REJECT [[6, 7]] |
| seed 2 | {-191840/273, -441/260, -425/1092, -480/91, -7657/420} | -13/105 | -43953/39605 | 225234/198025 | 10 (20) | 12.75–19.24 | A REJECT [[6, 7]]; B REJECT [[6, 7]] |
| seed 3 | {-7344/185, -4004/1665, -25900/690561, -216/185, -518/45} | -100/333 | -166600/37 | 16672321/12321 | 10 (20) | 17.33–20.94 | A REJECT [[6, 7]]; B REJECT [[6, 7]] |
| DKP a | {-51200/693, -11825/2016, -551/3080, -9163/92160, -497/990} | -17577/1760 | -10989/280 | 2514889/6400 | 10 (24) | 9.93–14.32 | A REJECT [[6, 7]]; B REJECT [[6, 7]] |
| DKP b | {-51200/693, -10989/280, -497/990, -9163/92160, -11825/2016} | -19035/9856 | -551/3080 | 8168953/6071296 | 10 (24) | 9.53–14.44 | A REJECT [[6, 7]]; B REJECT [[6, 7]] |

* **Comparison with the known objects.** Each object is identical, up to the sign of all seven elements, to an entry of
  `known.py` and of `P02_STRUCTURE.md` §2. Q, the pair {x, y} and xy + 1 all match; `known.py` records seed 1's
  1948081/72900 and seed 2's 225234/198025. Negating every element preserves every a_i·a_j + 1, and the canonical keys
  are sign-normalised, so the table shows them as found.
  * Seeds 1–3 are Gibbs 2016.
  * DKP a is the DKP quadruple + 551/3080, with x = 17577/1760 and y = 10989/280.
  * DKP b is the DKP quadruple + 10989/280, with x = 19035/9856 and y = 551/3080.
  * Every record has `known_as` set, and every object was in the corpus before the runs.
* **Where they were found.** Each is found on **exactly its 10 sub-triples T ⊂ Q**, on every record of those hubs, and
  on no other hub: 110 records in all, and no certified record of a hub inside some Q omits that Q's object.
  * There are 46 such hubs, because 4 hubs lie inside the Q of both DKP objects.
  * This is the Scope rule of §1: the 20 tier-0 hubs of an object that contain x or y show only the sextuple Q + x or
    Q + y.
* **Heights.** On every hub curve the four non-hub elements have ĥ between 9.5 and 20.9, so the objects sit deep inside
  every radius; the smallest radius is 332.5.
* **Certificates** (`results/P02/hub/s2/verify_all/certs_almost_septuple.jsonl`, one JSON line per object in the
  verifiers' `--stream` format). The 7-set is Q + [x, y]. Both verifiers, with and without `--strict`, give REJECT with
  NOT_SQUARE at exactly (6, 7).

## 6. Sextuples (K3)

There are 334 distinct sextuples over both campaigns: 21 `known.py`, 259 corpus (not `known.py`) and 54 new to the corpus.
All were verified by both verifiers in the runs and again in §9.

* **Campaign 1: 286 distinct sextuples.**
  * 21 are the `known.py` sextuples.
  * 211 are corpus sextuples outside `known.py`: the parents of the `corpus` hubs, and P4-census and order-3 sextuples.
  * 54 were new to the corpus. All 54 are **DKMS 3-cycles** on the rank-1 Z/2×Z/6 hubs T(t) of the family of the frozen
    statement §4. There R has order 3, so the K3 is {x(P), x(P + R), x(P + 2R)}. They are family members with larger d,
    not new mathematics. The 11 whose elements have ≤ 300 characters were appended to the corpus (source `hub`,
    2224 → 2235 sextuples). The other 43 stay in the per-hub JSON, with elements of up to about 1300 digits.
* **Campaign 2: 161 distinct sextuples, none new.** Every one was in the corpus before the run, and 9 are `known.py`
  sextuples.
  * The tier-0 hubs show the known sextuples through them: Q + x and Q + y of each almost-septuple, the DKP sextuples,
    and so on.
  * Every breadth hub (`miner_*`, `p4r3`, `corpus2`) lists exactly its parent corpus sextuples (§3.6).
  * 48 of the 161 were not seen in campaign 1. All 48 are parents of `corpus2` hubs, and all were in the corpus.
  * Campaign 2 appended nothing to the corpus and wrote no line to `results/P02/runs.jsonl`.

No quintuple has three or more sextuple extensions within a hub radius (`quintuple_multi` = 0 on every record).

## 7. How close did a hub come to a K4?

* **K4 − e** (20 of the 21 conditions): 110 records, which are the 5 distinct known objects of §5.
  * How far is the missing square from holding? Count the odd primes ℓ among the first 40 (ℓ ∤ num·den) at which xy + 1
    is a nonzero square mod ℓ. The counts are: seed 1 19 of 37, seed 2 20 of 35, seed 3 19 of 38, DKP a 13 of 37,
    DKP b 18 of 37.
  * A random non-square scores about half, so none of them is a local near-miss.
  * All five xy + 1 have a square denominator and a non-square numerator.
* **The densest 4-sets in the campaign-2 graphs** (`analyze_s2.py`, `closeness`; graph files of every campaign-2 run
  except `corpus2`):
  * 47 graphs contain a 4-set with 5 edges. Every such 4-set is one of the known K4 − e, because the graph search lists
    all of them;
  * in 213 graphs the densest 4-sets have 4 edges;
  * there are 43 paws (a K3 plus one edge) whose pendant edge is not an R-edge. Paws with an R pendant are automatic,
    since every vertex of a K3 has R-neighbours;
  * chordless 4-cycles occur only on the 24 order-4 hubs: 27,311 R-4-cycles. None has a diagonal, which would make a
    20/21 set; both diagonals would make a septuple.
* **Vertex degree.** The largest degree is 6: a quadruple T ∪ {u} with six quintuple extensions inside the ball. It
  occurs on 12 distinct hubs, which are exactly the sub-triples of the three known six-extension quadruples (Gibbs's and
  the two of the yield gate).
* **Isolated non-R edges.** These are irregular quintuples T ∪ {u, v} that lie in no sextuple of their hub.
  * The 3,360 non-R edges are 774 distinct quintuples, and 680 of those lie inside a sextuple of the hub. The remaining
    **94 (191 edges) are irregular quintuples in no sextuple**. 35 are in the corpus quadruple graphs, and 59 are in no
    store: 56 from campaign 1 and 3 new in campaign 2.
  * All 59 are accepted by both verifiers, with and without `--strict`
    (`results/P02/hub/s2/verify_all/isolated_quintuple_*.out`).
  * The keys are in `results/P02/hub/s2/summary_combined.json` → `all_runs.isolated_stored_nowhere_else_keys`.
  * The three new ones are {−2240/171, −1041029/204120, −190855/102152, −405405/766232, −59063381/257242230},
    {−6083/2990, −2216256/1299155, −79925/90376, 256184448/623694335, 6435/14536} and
    {−6971736792973/2772203648760, −130/63, −406102056536/346525456095, 2523465385/8800646504, 189/520} (up to sign).
  * They are byproducts, not target objects, and their novelty is only relative to the stores.

## 8. Edges vs height

An edge is binned by the canonical height, on the hub curve, of its **larger** end. "Point pairs" counts, summed over
hubs, the pairs of one hub's points whose larger end lies in the bin: every pair the sieve examined. The first three
tables come from the campaign-2 graph files (`<hub_id>.graph.json.gz`: every point with its height, every edge). Every
campaign-2 run has them except `corpus2`. The last table uses the per-record lists of non-R edges of both campaigns
(`edges.other_list`, complete on every record).

**Rank 3–7 hubs** (`t0_*`, `deep2_*`, `miner_*`, `p4r3`):

| ĥ of the larger end | points | R-edges | R-edges per point | non-R edges | point pairs | non-R edges per 10⁹ pairs |
|---|---|---|---|---|---|---|
| [0, 25) | 2,886 | 1,215 | 0.421 | 726 | 2.14·10⁴ | 3.4·10⁷ |
| [25, 50) | 11,508 | 7,233 | 0.629 | 0 | 6.68·10⁵ | 0 |
| [50, 100) | 60,829 | 43,728 | 0.719 | 0 | 2.98·10⁷ | 0 |
| [100, 200) | 381,287 | 298,440 | 0.783 | 0 | 1.94·10⁹ | 0 |
| [200, 400) | 2,526,264 | 2,110,322 | 0.835 | 0 | 1.12·10¹¹ | 0 |
| [400, 800) | 7,008,652 | 6,228,177 | 0.889 | 0 | 6.15·10¹¹ | 0 |
| [800, 1600) | 7,209,169 | 6,688,732 | 0.928 | 0 | 8.25·10¹¹ | 0 |
| [1600, 3200) | 3,008,375 | 2,880,622 | 0.958 | 0 | 2.19·10¹¹ | 0 |
| [3200, 6400) | 332,102 | 324,382 | 0.977 | 0 | 3.25·10¹⁰ | 0 |
| [6400, 12800) | 32,813 | 32,260 | 0.983 | 0 | 1.46·10⁹ | 0 |

Pairs with larger end at ĥ ≥ 50: **1.81·10¹², non-R edges among them: 0**.

**Order-4 hubs** (`o4k`, `o4k1`, `o4k2`; R of order 4):

| ĥ of the larger end | points | R-edges | non-R edges | point pairs |
|---|---|---|---|---|
| [0, 50) | 134 | 108 | 0 | 608 |
| [50, 800) | 1,824 | 1,824 | 0 | 1.77·10⁵ |
| [800, 6400) | 12,396 | 12,396 | 0 | 1.10·10⁷ |
| [6400, 102400) | 94,960 | 94,960 | 0 | 6.71·10⁸ |

**Relative to the hub's radius** (all campaign-2 graph files):

| ĥ / radius | points | R-edges | non-R edges | point pairs |
|---|---|---|---|---|
| [0.0, 0.1) | 151,284 | 124,570 | 726 | 6.99·10⁷ |
| [0.1, 0.2) | 435,656 | 375,629 | 0 | 1.0·10⁹ |
| [0.2, 0.3) | 776,964 | 682,917 | 0 | 5.01·10⁹ |
| [0.3, 0.4) | 1,172,483 | 1,042,227 | 0 | 1.59·10¹⁰ |
| [0.4, 0.5) | 1,619,337 | 1,451,308 | 0 | 3.96·10¹⁰ |
| [0.5, 0.6) | 2,116,934 | 1,908,963 | 0 | 8.42·10¹⁰ |
| [0.6, 0.7) | 2,663,679 | 2,413,700 | 0 | 1.61·10¹¹ |
| [0.7, 0.8) | 3,258,045 | 2,964,298 | 0 | 2.84·10¹¹ |
| [0.8, 0.9) | 3,900,034 | 3,560,254 | 0 | 4.71·10¹¹ |
| [0.9, 1.0) | 4,588,783 | 4,200,533 | 0 | 7.45·10¹¹ |

**All non-R edges of both campaigns, from the records' edge lists**, by the larger end's ĥ:

| | [0, 25) | [25, 50) | [50, 100) | [100, 200) | ≥ 200 | largest ĥ outside a K3 |
|---|---|---|---|---|---|---|
| campaign 1 (988 records), inside a K3 of the hub | 1,925 | 215 | 36 | 7 | 0 | |
| campaign 1, in no K3 of the hub | 120 | 23 | 0 | 0 | 0 | 45.4 |
| campaign 2 (432 records), inside a K3 of the hub | 895 | 91 | 0 | 0 | 0 | |
| campaign 2, in no K3 of the hub | 45 | 3 | 0 | 0 | 0 | 38.4 |

What the tables show (`VERIFIED_FINITE_RESULT` for the counts, `EXPERIMENTAL_SIGNAL` for the reading):
* **R-edges** grow with the points. Once a point is well inside the ball, both R-neighbours x(P ± R) are in it too, so
  the number of R-edges per point tends to 1 (0.98 in the outermost shells). Every point of an order-4 hub lies on an
  R-4-cycle.
* **Non-R edges** (irregular quintuples T ∪ {u, v}) are confined to low height.
  * In the campaign-2 graph files all 726 of them have their larger end at ĥ < 25, and every one lies in the innermost
    tenth of its ball.
  * `corpus2`, which has no graph files, has 94 in [25, 50), 91 of them inside the hub's parent sextuple.
  * In campaign 1 they reach ĥ ≈ 170, but above 50 only inside the sextuples of the 23 tier-1 hubs cut from the
    `known.py` family sextuples T(t) (frozen statement §4), whose elements have up to 38 digits.
  * The non-R edges that lie in no sextuple of their hub stop at ĥ = 45.4.
* **Why this bounds the objects.** Apart from the R-3-cycles of hubs with 3R = O (the DKMS family: 64 K3), every stored
  K3 has at least one non-R edge, and every K4 − e has at least three.
  * Take a K3 with a vertex w = x(P) of height H. Either an edge at w is non-R, or both edges at w are R-edges. In the
    second case the third edge {x(P − R), x(P + R)} is non-R, and √ĥ is a norm, so its ends have height
    ≥ (√H − √ĥ(R))².
  * Hence, in a ball with no non-R edge above height h₀, no K3, K4 − e or K4 has a vertex above (√h₀ + √ĥ(R))².
    On the tier-0 hubs ĥ(R) is 5.1–25.0 (median 11.2).
* **Consequence.** On these hubs the radius (332–7000) passed the last non-R edge (below 50) long ago. More radius buys
  more R-edges and nothing else.

## 9. Verification

**In the runs.** Every object was assembled with its hub and checked by both verifiers before it was stored:
`verifiers/p02_verify.py` in process, and `verifiers/p02_verify.c` (`gcc -O2 -std=c99 … -lgmp`) in one `--stream` batch
per hub. All 1,675 object records (1,565 K3 and 110 K4 − e) met their expected verdicts:
* every K3 got ACCEPT from both verifiers;
* every K4 − e got REJECT from both, with NOT_SQUARE at exactly the pair (6, 7), i.e. xy + 1;
* there was no K4 and no `quintuple_multi` to check.

**Independent re-verification** (`python3 results/P02/hub/s2/verify_s2.py --all-runs`, output in
`results/P02/hub/s2/verify_all/`). Every distinct object of every record of both campaigns (1,420 records) was rebuilt
from the stored records alone and checked again. The checks ran in separate processes, with and without `--strict`: by
`p02_verify.py`, and by `p02_verify.c` compiled afresh (into a new directory) with the frozen statement's command line.
* **334 distinct sextuples:** ACCEPT from both verifiers, default and `--strict` (334/334).
* **5 distinct almost-septuples:** REJECT from both, default and `--strict`, with the only non-square pair (6, 7) (5/5).
* No septuple and no `quintuple_multi` exist to check.
* Campaign 2 alone (`verify/`): 161/161 and 5/5.
* **The 59 isolated irregular quintuples stored nowhere else** (§7): ACCEPT from both, default and `--strict` (59/59).

**Run-time checks over all 1,420 records:**
* R-pairs: 65,913,457 predicted, and every one confirmed as an edge by the exact test.
* Random sample: 28,241,591 random pairs decided exactly (4,089 true); the sieve dropped none.
* Sieve: 2,454 false positives in 3.26·10¹² pairs.
* (A2): no violation. R has lattice coordinates in ⟨G, E_tors⟩ on every record.
* Enumerations: none incomplete.
* No object was omitted by the `max_objects` cap.
* Zero squares: 5 zero-square points (x = −1/t on five rank-1 family hubs of `tier01`) and no zero-square edge.

**Nesting.** For every campaign-2 hub with an earlier certified record, `analyze_s2.py` (`nesting_checks`) cut the
campaign-2 graph at the earlier radius and compared it with the earlier record: points, R-edges, non-R edges, K3 and
K4 − e. **All 150 comparisons agree exactly**:
* 125 against `tier01` and 1 against `deep`;
* 24 against the order-4 search, where the 4-cycles up to that search's radius are exactly the cycles it tested.

These are independent computations: different point budgets, and in campaign 1 earlier versions of `hub.py`.

## 10. CPU

| part | CPU s | CPU-h |
|---|---|---|
| campaign 1 (hub processes' own timing; `tier01`, `tier01u`, `corpus`, `deep`, `order4`) | 9,289 | 2.58 |
| campaign 2, phase 1 (2026-09-25 18:47–19:21; `cpu_log.jsonl`, 6 steps) | 3,505 | 0.97 |
| campaign 2, the two sessions killed by the restart (finished hubs' own timing) | 266 | 0.07 |
| campaign 2, phases 3 and 3b (2026-09-26 00:07–00:53; `cpu_log.jsonl`, 9 steps) | 3,288 | 0.91 |
| **total** | **16,348** | **4.54** |

Per campaign-2 step (`results/P02/hub/s2/cpu_log.jsonl`):

| UTC end | lane | step | run | exit | wall s | CPU s |
|---|---|---|---|---|---|---|
| 2026-09-25T18:53:34 | B | t0_n75k | `s2_t0_n75k` | 0 | 334 | 303 |
| 2026-09-25T19:04:11 | A | o4k | `s2_o4k` | 0 | 973 | 927 |
| 2026-09-25T19:07:41 | B | t0_n100k | `s2_t0_n100k` | 0 | 848 | 826 |
| 2026-09-25T19:15:50 | A | t0_n200k | `s2_t0_n200k` | 0 | 699 | 692 |
| 2026-09-25T19:16:02 | B | t0_n125k | `s2_t0_n125k` | 0 | 501 | 499 |
| 2026-09-25T19:20:20 | B | t0_r3 | `s2_t0_r3` | 0 | 258 | 258 |
| 2026-09-26T00:09:30 | F | miner_r3 | `s2_miner_r3` | 0 | 122 | 116 |
| 2026-09-26T00:13:21 | F | miner_r4 | `s2_miner_r4` | 0 | 231 | 215 |
| 2026-09-26T00:16:42 | F | o4k1 | `s2_o4k1` | 0 | 201 | 201 |
| 2026-09-26T00:19:07 | E | t0_n150k | `s2_t0_n150k` | 0 | 699 | 673 |
| 2026-09-26T00:24:55 | F | deep2_r4 | `s2_deep2_r4` | 0 | 343 | 333 |
| 2026-09-26T00:26:31 | E | deep2_r5 | `s2_deep2_r5` | 0 | 444 | 434 |
| 2026-09-26T00:32:03 | G | p4r3 | `s2_p4r3` | 0 | 328 | 332 |
| 2026-09-26T00:40:00 | H | corpus2 | `s2_corpus2` | 0 | 896 | 911 |
| 2026-09-26T00:52:50 | I | o4k2 | `s2_o4k2` | 0 | 73 | 73 |

* **How the parts are counted.**
  * Campaign 1 is counted by the hub processes' own timing (`timing.total_seconds`); the driver adds little.
  * Campaign 2 is counted by `lane.py`: the `getrusage(RUSAGE_CHILDREN)` delta of each step. This includes the driver,
    every hub process, hubsieve and the verifier processes. Summed hub timing is 6,705 s.
  * The two driver sessions killed by the restart never reached `cpu_log.jsonl`. Their finished hubs are counted by
    their own timing; the two hub attempts in flight (about 36 CPU-s) are not counted.
  * The analyses and re-verifications of this note took about 3 CPU-minutes more.
* Campaign 2's lanes ran under `nice -n 5`, next to one or two jobs of other agents (load 2–4.5 on 4 CPUs).
* **Where the hub time went**, over all records (campaign 2 alone in brackets):
  * enumeration 69.6% (73.3%): exact point arithmetic on rationals of about ĥ/2.3 digits;
  * MW data 11.0% (2.1%): campaign 1's share is larger because of the tier-1 and order-4 hubs that needed ellrank
    effort > 0;
  * C sieve 7.2% (9.8%): it grows as N², for example 35 s of the 143 s of a hub at N = 5·10⁵;
  * run-time checks 5.0% (7.2%), exact confirmation 3.2% (4.0%), residues 2.5% (2.3%), graph search 0.9% (0.8%) and
    verifiers 0.7% (0.5%).

## 11. Recommendation: stop the hub search as a discovery tool; keep it as a certified back-end

**Stop deepening** (`EXPERIMENTAL_SIGNAL`, from §8).
* Every object on the hub graphs needs a non-R edge, except the DKMS R-3-cycles.
* Every non-R edge that is not inside a sextuple has its larger end at ĥ < 46, and every K4 − e has its four non-hub
  elements at ĥ ≤ 21.
* Above ĥ = 50, the campaign-2 graphs hold 1.8·10¹² point pairs and not one non-R edge.
* Campaign 2 raised the radius of 120 tier-0 hubs (median ×1.55) and took the six most productive hubs to N = 3–5·10⁵.
  It found no new non-R edge, sextuple, almost-septuple or K4 beyond campaign 1's radii. The nesting checks reproduce
  the smaller balls exactly, and on every one of the 125 pairs (campaign-2 record, best campaign-1 record) the counts of
  non-R edges, K3, K4 − e and K4 are identical: the larger balls add only R-edges.
* Doubling the radius of a rank-r hub multiplies its points by about 2^{r/2}, and the cost per point grows with the
  height. So depth is the most expensive direction, and it is the one with no signal.

**Do not sweep the corpus either.**
* Breadth at modest radius found, on each hub, exactly its parent sextuple(s): 983 hubs, 986 K3 = 986 parents, no
  K4 − e, no new sextuple. The hubs were campaign 1's 700 `corpus` hubs, `corpus2`, `p4r3` and `miner_*`.
* The whole corpus hub list (43,419 sub-triples) would cost roughly 15–25 CPU-h at N = 5·10³, or 60–90 CPU-h at
  campaign 1's N = 5·10⁴ (5–7.5 s per hub).
* The only sextuples new to the corpus came from the self-limiting DKMS 3-cycle family (54, campaign 1).

**Expected yields if scaled anyway** (`EXPERIMENTAL_SIGNAL`; per CPU-hour of hub time, from the observed rates):

| direction | hubs per CPU-h | new K4 | new K4 − e | new sextuples | isolated irregular quintuples |
|---|---|---|---|---|---|
| deepen tier-0 hubs ×1.5 in radius (N = 0.75–4·10⁵) | ≈ 130 | 0 observed | 0 observed | 0 observed | 0 beyond the old radius |
| deepen the most productive hubs (N = 3–5·10⁵) | ≈ 30 | 0 observed | 0 observed | 0 observed | 0 beyond the old radius |
| new corpus hubs, N = 5·10⁴ (`corpus`, `corpus2`) | ≈ 480–730 | 0 observed (872 hubs) | 0 observed | 0 (parents only) | ≈ 45 (77 in 872 hubs; 35 of all 94 already in the quadruple graphs) |
| new rank-3 hubs at radius 2500–5000 (`p4r3`, `miner_r3x`) | ≈ 900–1,200 | 0 observed (102 hubs) | 0 observed | 0 (parents only) | 1 in 102 hubs |

With 0 events observed, the one-sided 95% upper bound on the rate of new almost-septuples is about 3/872 per new corpus
hub. A septuple needs one more square on top of an almost-septuple, and nothing observed here makes that square likely:
the local-square counts of the five xy + 1 are those of random non-squares (§7).

**Keep the hub search as the certified back-end** for configurations produced elsewhere, above all by the families route
(`P02_YIELD_GATE.md` §9 and `P02_STRUCTURE.md` §7). For each genuinely new quintuple, sextuple or almost-septuple, run
its sub-triples at N = 5·10⁴ (radius about 250–3000, 5–30 s per hub). That lists every sextuple, almost-septuple and
septuple through them up to a certified radius, far beyond where all the observed structure lives. Candidate inputs:
1. new points of the DKP a/b surfaces and of seed 3's 3-fold;
2. the 59 isolated irregular quintuples of §7 that lie in no store. Their sub-triples, other than the hub each was found
   on, have not been searched.

If CPU must go to the hub search itself, in this order:
1. `tier01u`: the 36 tier-1 hubs never started (sub-triples of `known.py` sextuples). This is about 1.5 CPU-h at 150 s
   per hub, and about 30% of them certify at effort ≤ 3.
2. The 28 pending hubs of `corpus2`, at the same parameters.
3. New sub-triples of type-A/B configurations, as the families route produces them.

Deepening comes last: `make_deep2.py --top 12` with N = 3–5·10⁵, 1.5–3 min per hub, and an expected yield of 0.

## 12. Commands: resume, extend, reproduce

Run everything from the repository root, under `nice -n 5`, with at most two drivers at a time; each driver runs one hub
process. Every run is restart-safe. After a VM restart the same command continues, repeating only the hub that was in
flight; the hub's lock and the parent-death signal guarantee that no two processes work on one hub.

**Resume what is unfinished**

```
nice -n 5 python3 -m src.p02.hub run --run-id s2_corpus2 --resume --budget-seconds 600    # the 28 pending corpus2 hubs
nice -n 5 python3 -m src.p02.hub run --run-id tier01u    --resume --budget-seconds 5400   # the 36 tier-1 hubs never started
nice -n 5 python3 -m src.p02.hub run --run-id tier01u    --resume --retry-failed          # + the 9 that timed out at 150 s
python3 -m src.p02.hub status --run-id s2_corpus2                                           # progress of one run
```

`order4` still has n = 8 pending and 3 hubs timed out (`--resume --retry-failed`). The order-4 workflow
(`P02_ORDER4.md`, `results/P02/order4/`) has since superseded that run.

The lanes, as they were run (each script resumes every step it contains; `touch results/P02/hub/s2/STOP` stops the lanes
before their next step):

```
setsid nohup bash results/P02/hub/s2/phase3.sh  > results/P02/hub/s2/logs/phase3.out  2>&1 &
setsid nohup bash results/P02/hub/s2/phase3b.sh > results/P02/hub/s2/logs/phase3b.out 2>&1 &
nice -n 5 python3 -u results/P02/hub/s2/lane.py X --only corpus2    # any steps of lane.py STEPS, in order
```

**Extend**

```
# Deepen the next most productive hubs. The score is (K4-e, K3, non-R edges). The script writes
# hubs_deep2_r4.jsonl and hubs_deep2_r5.jsonl: move the old lists away first, and give the new runs new run ids in lane.py.
python3 results/P02/hub/s2/make_deep2.py --top 12
# a new hub list from any source, then a new run
python3 -m src.p02.hub select --out results/P02/hub/hubs_NEW.jsonl --sources corpus_sextuple --compute-budget 2400
nice -n 5 python3 -m src.p02.hub run --run-id NEW --hubs results/P02/hub/hubs_NEW.jsonl \
      --points 50000 --height-cap 3000 --hub-seconds 300 --budget-seconds 3600
# one hub by hand (height bound or point budget)
python3 -m src.p02.hub one -51200/693 -497/990 -9163/92160 --points 200000 --json /tmp/one.json --no-corpus
```

**Reproduce the numbers of this note**

```
python3 results/P02/hub/s2/analyze_s2.py            # summary_s2.json, summary_combined.json, edges_vs_height.json, hub_table.tsv
python3 results/P02/hub/s2/report_all.py            # the tables of §3-§10 and the appendices; hub_table_all.tsv, coverage_all.json
python3 results/P02/hub/s2/parents_check.py         # breadth hubs against their parent sextuples -> parents_check.json
python3 results/P02/hub/s2/verify_s2.py --all-runs  # both verifiers on every object of every run -> s2/verify_all/
python3 results/P02/hub/s2/verify_s2.py             # the same for campaign 2 only -> s2/verify/
python3 results/P02/hub/analyze_runs.py tier01 tier01u corpus deep order4   # campaign 1 -> summary_all.json (HUB_README §7)
```

## 13. Caveats

* **Conditional coverage.** Every coverage claim is per hub curve and conditional on (A1)–(A4) (§1).
  * No index bound is computed, so an index prime ≥ 1000 of ⟨G, E_tors⟩ in E_T(Q) is not excluded. The run-time R-check
    would catch such a failure only if R itself fell outside the lattice.
  * Heights on different curves are not comparable: "radius 1000" on one hub and on another are different statements.
* **Only objects through a hub.** A septuple that contains none of the hubs tried is not covered, whatever its height.
  An almost-septuple (Q; x, y) is found only from a hub T ⊂ Q (§1); from a hub containing x (or y) it shows up as the
  sextuple Q + x (or Q + y).
* **Low height is a heuristic.** That the non-R structure lives at ĥ ≲ 50 (§8) is an observation on these hubs
  (`EXPERIMENTAL_SIGNAL`). The DKMS family sextuples reach ĥ > 100 on their rank-1 hubs, so it is not a law.
* **Novelty** is relative to `known.py` and the corpus stores only. The frozen statement (§6) requires a web-enabled
  prior-art check before any object is called new, and nothing here is claimed new.
* **Hub selection.**
  * B_ref (the lattice-point count) and the rank window 4–7 steered the choice of hubs.
  * Hubs were not selected if their curve data could not be computed within 20 s at ellrank effort 0, or if their elements
    have more than 40 digits. In the tier-0/1 list that excluded 46 sub-triples of DKMS family sextuples.
  * Of the 65 tier-1 hubs not certified at effort 0, 29 were tried (8 certified, 9 timed out at 150 s) and 36 never
    started.
* **The restart.** The container restart of 2026-09-25 (about 19:21 UTC) killed two hub processes in flight:
  `s2_t0_n150k` hub `b01a463f176798c0` and `s2_miner_r3` hub `0a27983a96bd4e24`. On resumption both were repeated from
  scratch, as designed; no record was lost or written twice.
* **Code.** All campaign-2 records ran on the final reviewed code, with both verifiers as archived:
  * `hub.py` `db98d412934a9865`;
  * `hubsieve.c` `15cf7a41455a8bdc`;
  * `mw.py` `e081738a4b32ca9f`;
  * `corpus.py` `dd81ba573c907483`.

  The campaign-1 records ran on earlier versions of `hub.py` whose search is identical (`HUB_README.md` §7, §9).
* **Scripts.** In `results/P02/hub/s2/`, this resumption added `phase3.sh`, `phase3b.sh`, `report_all.py`,
  `parents_check.py` and `hubs_o4k2.jsonl`, the `corpus2` and `o4k2` steps of `lane.py`, and the `--all-runs` option of
  `verify_s2.py`. No source file under
  `src/` or `verifiers/` was changed.

## 14. Files

The tool, which the campaigns did not change: `src/p02/hub.py`, `src/p02/hubsieve.c`, `src/p02/HUB_README.md`,
`tests/p02/test_hub.py`.

Campaign 1 (`results/P02/hub/`):
* hub lists: `hubs_tier01.jsonl`, `hubs_tier01_run.jsonl`, `hubs_tier01u.jsonl`, `hubs_corpus.jsonl.gz` (43,419
  candidates), `hubs_corpus_run.jsonl`, `hubs_deep.jsonl`, `hubs_order4.jsonl`;
* summaries from `analyze_runs.py`: `summary_all.json` (campaign 1, with the cross-run counts under `all_runs`),
  `summary_tier01.json`, `summary_corpus.json`, `summary_deep.json`;
* `bench/`, and `code_archive/<sha16>/`: every code version a record ran with.

Campaign 2 (`results/P02/hub/s2/`):

| file | content |
|---|---|
| `make_lists.py`, `plan.json`, `hubs_*.jsonl` | the campaign-2 hub lists |
| `make_deep2.py`, `hubs_deep2_r4.jsonl`, `hubs_deep2_r5.jsonl` | the deepening selection |
| `lane.py`, `phase2.sh` (phase 1, killed by the restart), `phase3.sh`, `phase3b.sh` | the lanes |
| `lanes.log`, `cpu_log.jsonl`, `logs/` | the lane log, CPU per step, and the driver output per run |
| `campaign_start_utc.txt`, `git_head_at_start.txt` | the start of the campaign |
| `analyze_s2.py` → `summary_s2.json`, `summary_combined.json`, `edges_vs_height.json`, `hub_table.tsv` | the campaign-2 analysis; `summary_combined.json` is `analyze_runs.py`'s novelty and edge bookkeeping over both campaigns |
| `report_all.py` → `hub_table_all.tsv`, `coverage_all.json` | the tables of this note, over both campaigns |
| `report_tables.py` | the campaign-2 tables in markdown |
| `parents_check.py` → `parents_check.json` | the breadth hubs against their parent sextuples |
| `verify_s2.py` → `verify/` (campaign 2), `verify_all/` (both campaigns, plus `isolated_quintuple_*`) | the independent re-verification: certificates, the full output of both verifiers (default and `--strict`), `verify_summary.json` |

Runs are in `results/P02/hub/runs/<run>/`:
* `state.json`;
* `hubs/<hub_id>.json`;
* `hubs/<hub_id>.graph.json.gz`: every point as lattice coordinates and height, and every edge (campaign 2 except
  `corpus2`);
* `hub_logs/` and `driver.log`.

## Appendix A. The 130 tier-0 hubs (every record; the best radius in bold)

Radius (run, N) per record. "Inside Q of" / "x/y" gives the membership in the five almost-septuples. K3, K4 − e and non-R
are the maximum over the hub's records.

| hub id | hub | inside Q of / meets x, y of | r | Reg | campaign 1 | campaign 2 | K3 | K4−e | non-R | max deg |
|---|---|---|---|---|---|---|---|---|---|---|
| `1019471f49a002d7` | {-17577/1760, -11825/2016, -9163/92160} | DKP a x/y | 3 | 33.2 | 3000.0 (tier01, N 7,470) | **7000.0 (s2_t0_r3, N 26,627)** | 1 | 0 | 2 | 3 |
| `95b2758b3ff60807` | {-51200/693, -17577/1760, -11825/2016} | DKP a x/y | 3 | 10.6 | 3000.0 (tier01, N 13,195) | **7000.0 (s2_t0_r3, N 47,064)** | 1 | 0 | 2 | 3 |
| `b8f22831c6e029c2` | {-51200/693, -10989/280, -551/3080} | DKP a x/y, DKP b x/y | 3 | 10.4 | 3000.0 (tier01, N 13,302) | **7000.0 (s2_t0_r3, N 47,479)** | 1 | 0 | 2 | 3 |
| `5b13e768b521fd4d` | {-17577/1760, -11825/2016, -551/3080} | DKP a x/y | 3 | 12.0 | 3000.0 (tier01, N 12,387); **6000.0 (deep, N 35,087)** | – | 1 | 0 | 3 | 4 |
| `4d9ae40f6c008d85` | {-11825/2016, -497/990, -9163/92160} | DKP a Q, DKP b Q | 4 | 49.7 | 1511.1 (tier01, N 50,000) | **3703.8 (s2_deep2_r4, N 300,000)**; 1851.0 (s2_t0_n75k, N 75,000) | 3 | 2 | 6 | 5 |
| `a2388335abc7cda8` | {-51200/693, -11825/2016, -9163/92160} | DKP a Q, DKP b Q | 4 | 31.7 | 1350.9 (tier01, N 50,000); 2703.4 (deep, N 200,000) | **3310.5 (s2_deep2_r4, N 300,000)** | 3 | 2 | 5 | 5 |
| `ae37a40f4607d0d6` | {-17577/1760, -551/3080, -9163/92160} | DKP a x/y | 4 | 129.3 | 1920.1 (tier01, N 50,000) | **2715.9 (s2_t0_n100k, N 100,000)** | 1 | 0 | 3 | 4 |
| `c26da6c4309972c1` | {-51200/693, -10989/280, -9163/92160} | DKP a x/y, DKP b Q | 4 | 29.6 | 1328.9 (tier01, N 50,000); **2657.2 (deep, N 200,000)** | – | 2 | 1 | 3 | 4 |
| `1ecf1c4b0067945a` | {-10989/280, -497/990, -551/3080} | DKP a x/y, DKP b x/y | 4 | 84.2 | 1725.0 (tier01, N 50,000) | **2439.2 (s2_t0_n100k, N 100,000)** | 1 | 0 | 3 | 4 |
| `daa996e0e528093d` | {-11825/2016, -551/3080, -9163/92160} | DKP a Q, DKP b x/y | 4 | 52.8 | 1535.1 (tier01, N 50,000) | **2427.0 (s2_t0_n125k, N 125,000)** | 2 | 1 | 4 | 5 |
| `068a616304b80aa7` | {-17577/1760, -11825/2016, -497/990} | DKP a x/y | 4 | 34.6 | 1381.0 (tier01, N 50,000) | **2184.6 (s2_t0_n125k, N 125,000)** | 1 | 0 | 2 | 4 |
| `6e05d2b27c617288` | {-51200/693, -17577/1760, -497/990} | DKP a x/y | 4 | 32.5 | 1359.8 (tier01, N 50,000) | **2149.8 (s2_t0_n125k, N 125,000)** | 1 | 0 | 2 | 4 |
| `18e70b62ef0c30e5` | {-51200/693, -497/990, -551/3080} | DKP a Q, DKP b x/y | 4 | 28.2 | 1311.2 (tier01, N 50,000) | **2073.9 (s2_t0_n125k, N 125,000)** | 2 | 1 | 6 | 6 |
| `d56096ca162df318` | {-51200/693, -10989/280, -11825/2016} | DKP a x/y, DKP b Q | 4 | 32.7 | 1362.1 (tier01, N 50,000) | **1926.4 (s2_t0_n100k, N 100,000)** | 2 | 1 | 4 | 5 |
| `273d802de939ea8f` | {-51200/693, -10989/280, -497/990} | DKP a x/y, DKP b Q | 4 | 27.6 | 1305.6 (tier01, N 50,000) | **1846.8 (s2_t0_n100k, N 100,000)** | 2 | 1 | 4 | 5 |
| `1807cad9366c8f0f` | {-51200/693, -11825/2016, -551/3080} | DKP a Q, DKP b x/y | 4 | 44.6 | 1471.9 (tier01, N 50,000) | **1802.5 (s2_t0_n75k, N 75,000)** | 2 | 1 | 4 | 5 |
| `79005b62566de852` | {-51200/693, -497/990, -9163/92160} | DKP a Q, DKP b Q | 5 | 103.8 | 521.2 (tier01, N 50,000) | **1308.6 (s2_deep2_r5, N 500,000)**; 906.8 (s2_t0_n200k, N 200,000) | 3 | 2 | 6 | 6 |
| `db10d4ace3f9a9bc` | {-51200/693, -11825/2016, -497/990} | DKP a Q, DKP b Q | 5 | 91.8 | 508.2 (tier01, N 50,000) | **1276.6 (s2_deep2_r5, N 500,000)**; 788.8 (s2_t0_n150k, N 150,000) | 3 | 2 | 7 | 5 |
| `528b2ec77b62c007` | {-10989/280, -11825/2016, -551/3080} | DKP a x/y, DKP b x/y | 5 | 346.4 | 662.7 (tier01, N 50,000) | **1028.8 (s2_t0_n150k, N 150,000)** | 1 | 0 | 2 | 4 |
| `4b5630f5109011a3` | {-17577/1760, -497/990, -9163/92160} | DKP a x/y | 5 | 306.0 | 647.1 (tier01, N 50,000) | **1003.6 (s2_t0_n150k, N 150,000)** | 1 | 0 | 2 | 4 |
| `02795c1e81291165` | {-51200/693, -17577/1760, -9163/92160} | DKP a x/y | 5 | 440.0 | 695.4 (tier01, N 50,000) | **1002.9 (s2_t0_n125k, N 125,000)** | 1 | 0 | 2 | 4 |
| `4c4a3f14f602e64c` | {-497/990, -551/3080, -9163/92160} | DKP a Q, DKP b x/y | 5 | 140.6 | 553.8 (tier01, N 50,000) | **963.5 (s2_t0_n200k, N 200,000)** | 2 | 1 | 6 | 6 |
| `5fca07137c383526` | {-51200/693, -551/3080, -9163/92160} | DKP a Q, DKP b x/y | 5 | 134.4 | 548.2 (tier01, N 50,000) | **955.0 (s2_t0_n200k, N 200,000)** | 2 | 1 | 5 | 6 |
| `d52febc8aa9dc000` | {-10989/280, -551/3080, -9163/92160} | DKP a x/y, DKP b x/y | 5 | 237.3 | 614.6 (tier01, N 50,000) | **954.0 (s2_t0_n150k, N 150,000)** | 1 | 0 | 2 | 4 |
| `d22b0151f3f6be28` | {-17577/1760, -497/990, -551/3080} | DKP a x/y | 5 | 199.8 | 594.0 (tier01, N 50,000) | **921.6 (s2_t0_n150k, N 150,000)** | 1 | 0 | 3 | 4 |
| `95f8e40bcfc7fb7c` | {-10989/280, -497/990, -9163/92160} | DKP a x/y, DKP b Q | 5 | 199.3 | 593.3 (tier01, N 50,000) | **921.3 (s2_t0_n150k, N 150,000)** | 2 | 1 | 4 | 5 |
| `ab08ac849d7f20b4` | {-10989/280, -11825/2016, -9163/92160} | DKP a x/y, DKP b Q | 5 | 111.6 | 528.1 (tier01, N 50,000) | **920.2 (s2_t0_n200k, N 200,000)** | 2 | 1 | 4 | 5 |
| `9ba9b0ddaaafa3d1` | {-10989/280, -11825/2016, -497/990} | DKP a x/y, DKP b Q | 5 | 166.7 | 572.4 (tier01, N 50,000) | **888.7 (s2_t0_n150k, N 150,000)** | 2 | 1 | 5 | 5 |
| `a1e50564579066b5` | {-51200/693, -17577/1760, -551/3080} | DKP a x/y | 5 | 98.4 | 515.1 (tier01, N 50,000) | **799.8 (s2_t0_n150k, N 150,000)** | 1 | 0 | 3 | 4 |
| `1dcae182a5e3aacf` | {-11825/2016, -497/990, -551/3080} | DKP a Q, DKP b x/y | 6 | 286.5 | 275.9 (tier01, N 50,000) | **437.8 (s2_t0_n200k, N 200,000)** | 2 | 1 | 5 | 5 |
| `b53b0792366b3213` | {-19035/9856, -497/990, -9163/92160} | DKP b x/y | 3 | 20.5 | 3000.0 (tier01, N 9,501) | **7000.0 (s2_t0_r3, N 33,880)** | 1 | 0 | 2 | 3 |
| `ce4bb242fa305142` | {-11825/2016, -19035/9856, -497/990} | DKP b x/y | 3 | 20.8 | 3000.0 (tier01, N 9,431); **6000.0 (deep, N 26,676)** | – | 1 | 0 | 3 | 4 |
| `62ee4c1b4dc10bb7` | {-51200/693, -19035/9856, -9163/92160} | DKP b x/y | 4 | 81.2 | 1710.3 (tier01, N 50,000) | **2417.1 (s2_t0_n100k, N 100,000)** | 1 | 0 | 2 | 4 |
| `e51b7b6521b3972e` | {-10989/280, -19035/9856, -497/990} | DKP b x/y | 4 | 117.6 | 1873.7 (tier01, N 50,000) | **2297.0 (s2_t0_n75k, N 75,000)** | 1 | 0 | 2 | 3 |
| `3d78b1ee03ff3ea4` | {-51200/693, -10989/280, -19035/9856} | DKP b x/y | 4 | 64.5 | 1613.2 (tier01, N 50,000) | **2282.0 (s2_t0_n100k, N 100,000)** | 1 | 0 | 2 | 4 |
| `7847a2270c091459` | {-51200/693, -19035/9856, -497/990} | DKP b x/y | 4 | 21.9 | 1231.6 (tier01, N 50,000) | **1741.6 (s2_t0_n100k, N 100,000)** | 1 | 0 | 2 | 4 |
| `cd3312752c17d5ab` | {-51200/693, -11825/2016, -19035/9856} | DKP b x/y | 4 | 35.9 | 1394.3 (tier01, N 50,000) | **1706.7 (s2_t0_n75k, N 75,000)** | 1 | 0 | 3 | 4 |
| `1a6d113132b2a8f3` | {-10989/280, -19035/9856, -9163/92160} | DKP b x/y | 5 | 377.8 | 674.4 (tier01, N 50,000) | **1046.7 (s2_t0_n150k, N 150,000)** | 1 | 0 | 2 | 4 |
| `dfdde685d879712a` | {-10989/280, -11825/2016, -19035/9856} | DKP b x/y | 5 | 432.2 | 693.3 (tier01, N 50,000) | **999.3 (s2_t0_n125k, N 125,000)** | 1 | 0 | 3 | 4 |
| `9867fabad0bc8b09` | {-11825/2016, -19035/9856, -9163/92160} | DKP b x/y | 6 | 647.8 | 316.0 (tier01, N 50,000) | **501.5 (s2_t0_n200k, N 200,000)** | 1 | 0 | 3 | 4 |
| `82484e5180b78242` | {-196/45, -95/112, -1147/5040} | seed 1 x/y | 3 | 12.8 | 3000.0 (tier01, N 12,030); **6000.0 (deep, N 34,038)** | – | 1 | 0 | 3 | 4 |
| `fc5d863a01d5b21b` | {-196/45, -95/112, -243/560} | seed 1 x/y | 3 | 12.9 | 3000.0 (tier01, N 11,994); **6000.0 (deep, N 33,947)** | – | 1 | 0 | 3 | 4 |
| `f09c554eaa155d7b` | {-7820/567, -243/560, -1147/5040} | seed 1 Q | 4 | 84.3 | 1725.3 (tier01, N 50,000); **3449.6 (deep, N 200,000)** | – | 2 | 1 | 4 | 5 |
| `a7c8a6f3ed201977` | {-38269/6480, -243/560, -1147/5040} | seed 1 x/y | 4 | 179.5 | 2083.2 (tier01, N 50,000) | **2948.4 (s2_t0_n100k, N 100,000)** | 1 | 0 | 3 | 4 |
| `568cb64b7bcb70d5` | {-1100/63, -38269/6480, -1147/5040} | seed 1 x/y | 4 | 139.5 | 1956.3 (tier01, N 50,000) | **2767.9 (s2_t0_n100k, N 100,000)** | 1 | 0 | 3 | 4 |
| `4f0bf902e701d589` | {-1100/63, -38269/6480, -243/560} | seed 1 x/y | 4 | 57.0 | 1564.1 (tier01, N 50,000) | **2473.9 (s2_t0_n125k, N 125,000)** | 1 | 0 | 3 | 4 |
| `fe572aa18188659d` | {-7820/567, -196/45, -243/560} | seed 1 x/y | 4 | 84.1 | 1725.1 (tier01, N 50,000) | **2439.5 (s2_t0_n100k, N 100,000)** | 1 | 0 | 2 | 4 |
| `0b41925d21d436af` | {-1100/63, -196/45, -95/112} | seed 1 x/y | 4 | 82.2 | 1715.2 (tier01, N 50,000) | **2425.4 (s2_t0_n100k, N 100,000)** | 1 | 0 | 3 | 4 |
| `beda073f3dc4de5a` | {-7820/567, -95/112, -1147/5040} | seed 1 Q | 4 | 47.5 | 1494.3 (tier01, N 50,000) | **2364.1 (s2_t0_n125k, N 125,000)** | 2 | 1 | 5 | 5 |
| `e0488cb21f27c2db` | {-7820/567, -38269/6480, -243/560} | seed 1 x/y | 4 | 129.9 | 1922.1 (tier01, N 50,000) | **2354.1 (s2_t0_n75k, N 75,000)** | 1 | 0 | 3 | 4 |
| `bb1394b047b1113b` | {-196/45, -243/560, -1147/5040} | seed 1 x/y | 4 | 32.0 | 1354.9 (tier01, N 50,000) | **1915.7 (s2_t0_n100k, N 100,000)** | 1 | 0 | 4 | 4 |
| `c049652bdd42776a` | {-1100/63, -196/45, -243/560} | seed 1 x/y | 4 | 29.3 | 1325.5 (tier01, N 50,000) | **1873.9 (s2_t0_n100k, N 100,000)** | 1 | 0 | 4 | 4 |
| `17b8ffb4bb953a56` | {-1100/63, -7820/567, -196/45} | seed 1 x/y | 4 | 22.6 | 1242.1 (tier01, N 50,000) | **1756.5 (s2_t0_n100k, N 100,000)** | 1 | 0 | 2 | 4 |
| `efcf3037e13756e2` | {-1100/63, -95/112, -243/560} | seed 1 Q | 4 | 40.0 | 1432.5 (tier01, N 50,000) | **1753.8 (s2_t0_n75k, N 75,000)** | 2 | 1 | 6 | 6 |
| `7c2b14317b8f9dbb` | {-7820/567, -38269/6480, -1147/5040} | seed 1 x/y | 5 | 1131.9 | 840.0 (tier01, N 50,000) | **1303.7 (s2_t0_n150k, N 150,000)** | 1 | 0 | 3 | 4 |
| `70cbf09069e5b26b` | {-1100/63, -7820/567, -95/112} | seed 1 Q | 5 | 84.2 | 499.5 (tier01, N 50,000) | **1255.1 (s2_deep2_r5, N 500,000)**; 869.7 (s2_t0_n200k, N 200,000) | 2 | 1 | 7 | 6 |
| `04c65d79968d156e` | {-7820/567, -196/45, -1147/5040} | seed 1 x/y | 5 | 612.9 | 743.2 (tier01, N 50,000) | **1153.1 (s2_t0_n150k, N 150,000)** | 1 | 0 | 2 | 3 |
| `19005b5319aa6d20` | {-1100/63, -38269/6480, -95/112} | seed 1 x/y | 5 | 593.5 | 738.5 (tier01, N 50,000) | **1145.7 (s2_t0_n150k, N 150,000)** | 1 | 0 | 3 | 4 |
| `8d638f2d8656c606` | {-1100/63, -7820/567, -38269/6480} | seed 1 x/y | 5 | 822.0 | 787.9 (tier01, N 50,000) | **1137.0 (s2_t0_n125k, N 125,000)** | 1 | 0 | 3 | 4 |
| `50ebf0b452f31026` | {-38269/6480, -95/112, -1147/5040} | seed 1 x/y | 5 | 791.3 | 782.1 (tier01, N 50,000) | **1128.2 (s2_t0_n125k, N 125,000)** | 1 | 0 | 3 | 4 |
| `7f5a4c2b856affca` | {-1100/63, -7820/567, -1147/5040} | seed 1 Q | 5 | 468.8 | 704.4 (tier01, N 50,000) | **1092.6 (s2_t0_n150k, N 150,000)** | 2 | 1 | 4 | 5 |
| `f4bfdf5770265cb0` | {-7820/567, -196/45, -95/112} | seed 1 x/y | 5 | 348.5 | 663.5 (tier01, N 50,000) | **1030.3 (s2_t0_n150k, N 150,000)** | 1 | 0 | 3 | 4 |
| `572ab9d17d1a86ae` | {-1100/63, -7820/567, -243/560} | seed 1 Q | 5 | 337.3 | 659.9 (tier01, N 50,000) | **1023.1 (s2_t0_n150k, N 150,000)** | 2 | 1 | 5 | 6 |
| `b01a463f176798c0` | {-1100/63, -95/112, -1147/5040} | seed 1 Q | 5 | 329.3 | 656.6 (tier01, N 50,000) | **1018.2 (s2_t0_n150k, N 150,000)** | 2 | 1 | 5 | 5 |
| `90f577ce34a15837` | {-7820/567, -38269/6480, -95/112} | seed 1 x/y | 5 | 307.7 | 647.6 (tier01, N 50,000) | **1004.5 (s2_t0_n150k, N 150,000)** | 1 | 0 | 3 | 4 |
| `c021a7580ca738ed` | {-38269/6480, -95/112, -243/560} | seed 1 x/y | 5 | 293.2 | 641.8 (tier01, N 50,000) | **994.7 (s2_t0_n150k, N 150,000)** | 1 | 0 | 3 | 4 |
| `d76931f006d8b746` | {-1100/63, -243/560, -1147/5040} | seed 1 Q | 5 | 117.4 | 533.6 (tier01, N 50,000) | **929.5 (s2_t0_n200k, N 200,000)** | 2 | 1 | 6 | 5 |
| `29c8e805f3613f4f` | {-1100/63, -196/45, -1147/5040} | seed 1 x/y | 5 | 176.4 | 578.8 (tier01, N 50,000) | **898.8 (s2_t0_n150k, N 150,000)** | 1 | 0 | 3 | 4 |
| `8259fbdf22c6e973` | {-95/112, -243/560, -1147/5040} | seed 1 Q | 5 | 66.2 | 476.2 (tier01, N 50,000) | **828.9 (s2_t0_n200k, N 200,000)** | 2 | 1 | 5 | 5 |
| `eaf606b57fd1fd1e` | {-7820/567, -95/112, -243/560} | seed 1 Q | 6 | 584.9 | 310.6 (tier01, N 50,000) | **669.0 (s2_deep2_r5, N 500,000)**; 492.9 (s2_t0_n200k, N 200,000) | 2 | 1 | 6 | 6 |
| `169f6186f0e153ec` | {-480/91, -425/1092, -13/105} | seed 2 x/y | 3 | 17.1 | 3000.0 (tier01, N 10,417) | **7000.0 (s2_t0_r3, N 37,089)** | 1 | 0 | 3 | 4 |
| `18f9a6c037623625` | {-441/260, -425/1092, -13/105} | seed 2 x/y | 3 | 5.0 | 3000.0 (tier01, N 19,264) | **7000.0 (s2_t0_r3, N 68,709)** | 1 | 0 | 2 | 3 |
| `a83a75028aad58f4` | {-480/91, -441/260, -13/105} | seed 2 x/y | 3 | 16.1 | 3000.0 (tier01, N 10,708); **6000.0 (deep, N 30,355)** | – | 1 | 0 | 3 | 4 |
| `c1804c3e14e154a2` | {-441/260, -43953/39605, -425/1092} | seed 2 x/y | 4 | 255.9 | 2278.3 (tier01, N 50,000) | **3221.0 (s2_t0_n100k, N 100,000)** | 1 | 0 | 2 | 4 |
| `2a868ac4f7021a00` | {-7657/420, -441/260, -425/1092} | seed 2 Q | 4 | 53.5 | 1539.8 (tier01, N 50,000); **3080.0 (deep, N 200,000)** | – | 2 | 1 | 3 | 4 |
| `a49a4907bb55a2ff` | {-191840/273, -425/1092, -13/105} | seed 2 x/y | 4 | 125.2 | 1904.7 (tier01, N 50,000) | **2693.8 (s2_t0_n100k, N 100,000)** | 1 | 0 | 2 | 4 |
| `42f51fcdbea28cda` | {-7657/420, -480/91, -441/260} | seed 2 Q | 4 | 68.5 | 1637.4 (tier01, N 50,000) | **2316.1 (s2_t0_n100k, N 100,000)** | 2 | 1 | 4 | 4 |
| `6b99d7cc372efd91` | {-191840/273, -7657/420, -480/91} | seed 2 Q | 4 | 77.7 | 1691.0 (tier01, N 50,000) | **2070.6 (s2_t0_n75k, N 75,000)** | 2 | 1 | 5 | 5 |
| `554aaea39406f4c2` | {-191840/273, -480/91, -425/1092} | seed 2 Q | 4 | 29.4 | 1325.2 (tier01, N 50,000) | **1874.9 (s2_t0_n100k, N 100,000)** | 2 | 1 | 5 | 5 |
| `7b7e75109a82be8d` | {-480/91, -441/260, -425/1092} | seed 2 Q | 4 | 44.6 | 1471.7 (tier01, N 50,000) | **1802.6 (s2_t0_n75k, N 75,000)** | 2 | 1 | 4 | 5 |
| `772dc01a475800ae` | {-7657/420, -425/1092, -13/105} | seed 2 x/y | 4 | 20.1 | 1205.1 (tier01, N 50,000) | **1703.8 (s2_t0_n100k, N 100,000)** | 1 | 0 | 4 | 4 |
| `12d71323909df6b2` | {-7657/420, -43953/39605, -425/1092} | seed 2 x/y | 5 | 1204.3 | 850.9 (tier01, N 50,000) | **1319.4 (s2_t0_n150k, N 150,000)** | 1 | 0 | 2 | 4 |
| `10b0e2760ecadefb` | {-191840/273, -43953/39605, -425/1092} | seed 2 x/y | 5 | 1129.0 | 839.6 (tier01, N 50,000) | **1303.3 (s2_t0_n150k, N 150,000)** | 1 | 0 | 3 | 4 |
| `1cbc1babcb55cb5e` | {-7657/420, -480/91, -43953/39605} | seed 2 x/y | 5 | 895.8 | 801.7 (tier01, N 50,000) | **1244.0 (s2_t0_n150k, N 150,000)** | 1 | 0 | 2 | 4 |
| `8ac23a2b77347cb8` | {-480/91, -43953/39605, -425/1092} | seed 2 x/y | 5 | 920.3 | 805.9 (tier01, N 50,000) | **1163.0 (s2_t0_n125k, N 125,000)** | 1 | 0 | 2 | 4 |
| `8d9a1c1a04900cd8` | {-480/91, -441/260, -43953/39605} | seed 2 x/y | 5 | 357.4 | 667.0 (tier01, N 50,000) | **1035.0 (s2_t0_n150k, N 150,000)** | 1 | 0 | 2 | 4 |
| `836ddc08b5479e3a` | {-191840/273, -7657/420, -13/105} | seed 2 x/y | 5 | 447.1 | 698.3 (tier01, N 50,000) | **1006.4 (s2_t0_n125k, N 125,000)** | 1 | 0 | 3 | 4 |
| `1b6f4bed11a66f96` | {-191840/273, -441/260, -425/1092} | seed 2 Q | 5 | 283.8 | 636.8 (tier01, N 50,000) | **988.3 (s2_t0_n150k, N 150,000)** | 2 | 1 | 4 | 5 |
| `bbbe12907a0fa68f` | {-7657/420, -480/91, -13/105} | seed 2 x/y | 5 | 142.6 | 554.9 (tier01, N 50,000) | **966.5 (s2_t0_n200k, N 200,000)** | 1 | 0 | 3 | 4 |
| `c582d9d1d63a8ab8` | {-191840/273, -7657/420, -425/1092} | seed 2 Q | 5 | 195.9 | 591.3 (tier01, N 50,000) | **917.9 (s2_t0_n150k, N 150,000)** | 2 | 1 | 4 | 5 |
| `2ccbe1c1bcc33510` | {-7657/420, -441/260, -13/105} | seed 2 x/y | 5 | 76.1 | 489.8 (tier01, N 50,000) | **852.3 (s2_t0_n200k, N 200,000)** | 1 | 0 | 5 | 4 |
| `0c5fead0ff4c47f8` | {-191840/273, -480/91, -43953/39605} | seed 2 x/y | 6 | 6308.7 | 461.7 (tier01, N 50,000) | **732.9 (s2_t0_n200k, N 200,000)** | 1 | 0 | 3 | 4 |
| `e0096fddd95f4fa5` | {-191840/273, -480/91, -441/260} | seed 2 Q | 6 | 2735.5 | 401.7 (tier01, N 50,000) | **579.2 (s2_t0_n150k, N 150,000)** | 2 | 1 | 5 | 5 |
| `35d2dcfd410488eb` | {-191840/273, -480/91, -13/105} | seed 2 x/y | 6 | 1499.9 | 363.4 (tier01, N 50,000) | **576.6 (s2_t0_n200k, N 200,000)** | 1 | 0 | 3 | 4 |
| `bfce3ca397089ac5` | {-7657/420, -441/260, -43953/39605} | seed 2 x/y | 6 | 1695.2 | 370.9 (tier01, N 50,000) | **534.8 (s2_t0_n150k, N 150,000)** | 1 | 0 | 2 | 4 |
| `387284f74d55960d` | {-191840/273, -7657/420, -441/260} | seed 2 Q | 6 | 1169.5 | 348.6 (tier01, N 50,000) | **502.6 (s2_t0_n150k, N 150,000)** | 2 | 1 | 5 | 4 |
| `671ddf86de66490b` | {-191840/273, -441/260, -43953/39605} | seed 2 x/y | 7 | 68579.7 | 337.9 (tier01, N 50,000) | **502.2 (s2_t0_n200k, N 200,000)** | 1 | 0 | 3 | 4 |
| `1c12fbc6322fc66d` | {-7657/420, -480/91, -425/1092} | seed 2 Q | 6 | 399.3 | 291.5 (tier01, N 50,000) | **462.6 (s2_t0_n200k, N 200,000)** | 2 | 1 | 4 | 5 |
| `2991f744449e2806` | {-191840/273, -7657/420, -43953/39605} | seed 2 x/y | 7 | 16177.3 | 274.9 (tier01, N 50,000) | **408.6 (s2_t0_n200k, N 200,000)** | 1 | 0 | 3 | 4 |
| `f9313e63b74e59d1` | {-191840/273, -441/260, -13/105} | seed 2 x/y | 7 | 3818.1 | 223.7 (tier01, N 50,000) | **332.5 (s2_t0_n200k, N 200,000)** | 1 | 0 | 4 | 4 |
| `f535498bdf41be0e` | {-518/45, -216/185, -100/333} | seed 3 x/y | 4 | 58.7 | 1576.5 (tier01, N 50,000); **3152.6 (deep, N 200,000)** | – | 1 | 0 | 3 | 4 |
| `20d5b36deadea502` | {-166600/37, -4004/1665, -25900/690561} | seed 3 x/y | 4 | 349.0 | 2461.2 (tier01, N 50,000) | **3013.2 (s2_t0_n75k, N 75,000)** | 1 | 0 | 2 | 4 |
| `3d39fcc1653c29fd` | {-166600/37, -4004/1665, -216/185} | seed 3 x/y | 4 | 320.2 | 2408.0 (tier01, N 50,000) | **2951.9 (s2_t0_n75k, N 75,000)** | 1 | 0 | 2 | 4 |
| `ab45bdbad2504174` | {-166600/37, -7344/185, -518/45} | seed 3 x/y | 4 | 264.0 | 2295.6 (tier01, N 50,000) | **2810.6 (s2_t0_n75k, N 75,000)** | 1 | 0 | 3 | 4 |
| `808d1d35ef85a012` | {-518/45, -4004/1665, -25900/690561} | seed 3 Q | 4 | 63.2 | 1605.5 (tier01, N 50,000) | **2538.4 (s2_t0_n125k, N 125,000)** | 2 | 1 | 4 | 5 |
| `e4fa6d5b5a0871ac` | {-518/45, -4004/1665, -100/333} | seed 3 x/y | 4 | 95.4 | 1780.0 (tier01, N 50,000) | **2516.5 (s2_t0_n100k, N 100,000)** | 1 | 0 | 3 | 4 |
| `41a4ca6137bbc761` | {-216/185, -100/333, -25900/690561} | seed 3 x/y | 4 | 38.6 | 1419.1 (tier01, N 50,000) | **2006.9 (s2_t0_n100k, N 100,000)** | 1 | 0 | 3 | 4 |
| `32be795d2de664c2` | {-7344/185, -4004/1665, -100/333} | seed 3 x/y | 4 | 18.5 | 1181.3 (tier01, N 50,000) | **1868.2 (s2_t0_n125k, N 125,000)** | 1 | 0 | 3 | 4 |
| `60b5b5b77fb6b12d` | {-7344/185, -518/45, -4004/1665} | seed 3 Q | 4 | 25.0 | 1273.0 (tier01, N 50,000) | **1800.7 (s2_t0_n100k, N 100,000)** | 2 | 1 | 5 | 5 |
| `8dda2d7bbe3537df` | {-7344/185, -216/185, -100/333} | seed 3 x/y | 4 | 19.4 | 1194.4 (tier01, N 50,000) | **1689.9 (s2_t0_n100k, N 100,000)** | 1 | 0 | 3 | 4 |
| `e96a87050ae945a1` | {-7344/185, -518/45, -100/333} | seed 3 x/y | 4 | 17.9 | 1171.3 (tier01, N 50,000) | **1656.1 (s2_t0_n100k, N 100,000)** | 1 | 0 | 3 | 4 |
| `689d8433a208fd38` | {-4004/1665, -216/185, -100/333} | seed 3 x/y | 4 | 15.2 | 1124.0 (tier01, N 50,000) | **1588.9 (s2_t0_n100k, N 100,000)** | 1 | 0 | 3 | 4 |
| `3609bb5c395f519d` | {-166600/37, -518/45, -216/185} | seed 3 x/y | 5 | 1513.5 | 890.2 (tier01, N 50,000) | **1381.2 (s2_t0_n150k, N 150,000)** | 1 | 0 | 2 | 4 |
| `71e2502b202f6186` | {-166600/37, -216/185, -25900/690561} | seed 3 x/y | 5 | 2072.0 | 947.8 (tier01, N 50,000) | **1250.7 (s2_t0_n100k, N 100,000)** | 1 | 0 | 2 | 4 |
| `769dcfcbef6226fd` | {-166600/37, -518/45, -4004/1665} | seed 3 x/y | 5 | 892.6 | 800.9 (tier01, N 50,000) | **1243.1 (s2_t0_n150k, N 150,000)** | 1 | 0 | 2 | 3 |
| `de2852d543147c6c` | {-166600/37, -7344/185, -4004/1665} | seed 3 x/y | 5 | 1120.0 | 838.8 (tier01, N 50,000) | **1208.5 (s2_t0_n125k, N 125,000)** | 1 | 0 | 3 | 4 |
| `3140d5769c5fe76f` | {-518/45, -4004/1665, -216/185} | seed 3 Q | 5 | 319.9 | 652.2 (tier01, N 50,000); **1136.0 (deep, N 200,000)** | – | 2 | 1 | 4 | 5 |
| `cafb7dd8a283adb0` | {-7344/185, -518/45, -25900/690561} | seed 3 Q | 5 | 545.6 | 726.1 (tier01, N 50,000) | **1126.4 (s2_t0_n150k, N 150,000)** | 2 | 1 | 5 | 5 |
| `6eb4783ec526c7c9` | {-518/45, -100/333, -25900/690561} | seed 3 x/y | 5 | 419.8 | 689.1 (tier01, N 50,000) | **1069.2 (s2_t0_n150k, N 150,000)** | 1 | 0 | 3 | 4 |
| `abdfc264aa328fdf` | {-4004/1665, -216/185, -25900/690561} | seed 3 Q | 5 | 335.0 | 658.4 (tier01, N 50,000) | **1021.8 (s2_t0_n150k, N 150,000)** | 2 | 1 | 4 | 5 |
| `6e0fa521bce66ba4` | {-166600/37, -7344/185, -216/185} | seed 3 x/y | 5 | 455.6 | 700.3 (tier01, N 50,000) | **1010.5 (s2_t0_n125k, N 125,000)** | 1 | 0 | 3 | 4 |
| `584483c76925b5bd` | {-7344/185, -518/45, -216/185} | seed 3 Q | 5 | 315.5 | 650.5 (tier01, N 50,000) | **1009.6 (s2_t0_n150k, N 150,000)** | 2 | 1 | 5 | 5 |
| `77519eb8e33bf8a7` | {-166600/37, -7344/185, -25900/690561} | seed 3 x/y | 6 | 32812.2 | 607.6 (tier01, N 50,000) | **876.3 (s2_t0_n150k, N 150,000)** | 1 | 0 | 3 | 4 |
| `2ff67b3e5d81ce30` | {-7344/185, -4004/1665, -216/185} | seed 3 Q | 5 | 120.8 | 537.3 (tier01, N 50,000) | **833.4 (s2_t0_n150k, N 150,000)** | 2 | 1 | 5 | 5 |
| `3d37552d05954fe7` | {-7344/185, -216/185, -25900/690561} | seed 3 Q | 6 | 3811.0 | 424.4 (tier01, N 50,000) | **612.2 (s2_t0_n150k, N 150,000)** | 2 | 1 | 5 | 5 |
| `26d35626b8f9a076` | {-7344/185, -4004/1665, -25900/690561} | seed 3 Q | 6 | 1467.7 | 362.2 (tier01, N 50,000) | **574.7 (s2_t0_n200k, N 200,000)** | 2 | 1 | 5 | 5 |
| `b2debe9f581b0f3d` | {-7344/185, -100/333, -25900/690561} | seed 3 x/y | 6 | 1437.2 | 360.8 (tier01, N 50,000) | **572.6 (s2_t0_n200k, N 200,000)** | 1 | 0 | 3 | 4 |
| `a4cdf40b5c91610b` | {-4004/1665, -100/333, -25900/690561} | seed 3 x/y | 6 | 1326.3 | 356.1 (tier01, N 50,000) | **564.9 (s2_t0_n200k, N 200,000)** | 1 | 0 | 3 | 4 |
| `b5c177b271577821` | {-518/45, -216/185, -25900/690561} | seed 3 Q | 6 | 1561.6 | 365.9 (tier01, N 50,000) | **527.7 (s2_t0_n150k, N 150,000)** | 2 | 1 | 4 | 5 |
| `c67657b49641194b` | {-166600/37, -518/45, -25900/690561} | seed 3 x/y | 7 | 34890.8 | 307.0 (tier01, N 50,000) | **456.2 (s2_t0_n200k, N 200,000)** | 1 | 0 | 2 | 4 |

## Appendix B. The other campaign-2 hubs: miner, order-4, deepening

One row per record; "s" is the hub's own time in seconds. The per-hub rows of `p4r3` (97 hubs) and `corpus2` (172 hubs) are in
`results/P02/hub/s2/hub_table_all.tsv`; §3.6 summarises them.

| run | hub id | hub | r | Reg | tors | N | radius | R / other edges | K3 | K4−e | max deg | s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deep2_r4 | `4d9ae40f6c008d85` | {-11825/2016, -497/990, -9163/92160} | 4 | 49.71 | 2×2 | 300,000 | 3703.8 | 286,349 / 6 | 3 | 2 | 5 | 178 |
| deep2_r4 | `a2388335abc7cda8` | {11825/2016, 51200/693, 9163/92160} | 4 | 31.74 | 2×2 | 300,000 | 3310.5 | 286,108 / 5 | 3 | 2 | 5 | 152 |
| deep2_r5 | `70cbf09069e5b26b` | {-1100/63, -7820/567, -95/112} | 5 | 84.21 | 2×2 | 500,000 | 1255.1 | 449,423 / 7 | 2 | 1 | 6 | 89 |
| deep2_r5 | `79005b62566de852` | {-51200/693, -497/990, -9163/92160} | 5 | 103.83 | 2×2 | 500,000 | 1308.6 | 460,129 / 6 | 3 | 2 | 6 | 91 |
| deep2_r5 | `db10d4ace3f9a9bc` | {-51200/693, -11825/2016, -497/990} | 5 | 91.77 | 2×2 | 500,000 | 1276.6 | 461,807 / 7 | 3 | 2 | 5 | 132 |
| deep2_r5 | `eaf606b57fd1fd1e` | {-7820/567, -95/112, -243/560} | 6 | 584.89 | 2×2 | 500,000 | 669.0 | 436,748 / 6 | 2 | 1 | 6 | 88 |
| miner_r3 | `079b5391e024fb30` | {-322/65, 17152/94185, 46805/235872} | 3 | 6.81 | 2×2 | 35,439 | 5000.0 | 34,684 / 2 | 1 | 0 | 4 | 22 |
| miner_r3 | `0a27983a96bd4e24` | {-33215/6624, -322/65, -43173/25760} | 3 | 3.06 | 2×2 | 52,960 | 5000.0 | 52,020 / 2 | 1 | 0 | 4 | 34 |
| miner_r3 | `6f7c252a9ddfa55c` | {-322/65, -43173/25760, 17152/94185} | 3 | 7.47 | 2×2 | 33,875 | 5000.0 | 33,245 / 2 | 1 | 0 | 4 | 21 |
| miner_r3 | `a751a9d80e1b5925` | {-33215/6624, 17152/94185, 46805/235872} | 3 | 8.42 | 2×2 | 31,905 | 5000.0 | 31,162 / 2 | 1 | 0 | 4 | 20 |
| miner_r3 | `fa10cb2ddbae445c` | {-33215/6624, -43173/25760, 46805/235872} | 3 | 13.07 | 2×2 | 25,610 | 5000.0 | 24,872 / 2 | 1 | 0 | 3 | 21 |
| miner_r4 | `0b3c7d813ecc81e0` | {-339416/121095, -43173/25760, 46805/235872} | 4 | 40.03 | 2×2 | 100,000 | 2025.2 | 95,538 / 3 | 1 | 0 | 4 | 29 |
| miner_r4 | `401ee8ff949dadcc` | {-33215/6624, -339416/121095, 46805/235872} | 4 | 25.04 | 2×2 | 100,000 | 1801.4 | 94,472 / 3 | 1 | 0 | 4 | 25 |
| miner_r4 | `635bfa5e294d1436` | {-33215/6624, -43173/25760, 17152/94185} | 4 | 16.15 | 2×2 | 100,000 | 1614.2 | 95,621 / 3 | 1 | 0 | 5 | 18 |
| miner_r4 | `651c1cc7a7be22e6` | {-339416/121095, 17152/94185, 46805/235872} | 4 | 35.02 | 2×2 | 100,000 | 1959.6 | 94,200 / 3 | 1 | 0 | 4 | 17 |
| miner_r4 | `c5f9ff5b6faa2598` | {-322/65, -43173/25760, 46805/235872} | 4 | 11.14 | 2×2 | 100,000 | 1471.1 | 95,915 / 2 | 1 | 0 | 4 | 18 |
| miner_r4 | `cac2de1e9faddfeb` | {-322/65, -339416/121095, 17152/94185} | 4 | 27.03 | 2×2 | 100,000 | 1836.0 | 93,823 / 4 | 2 | 0 | 4 | 26 |
| miner_r4 | `cf5d464f5781a74c` | {-43173/25760, 17152/94185, 46805/235872} | 4 | 25.90 | 2×2 | 100,000 | 1816.9 | 94,691 / 2 | 1 | 0 | 3 | 25 |
| miner_r4 | `d196ea4a48ce9cc2` | {-33215/6624, -322/65, -339416/121095} | 4 | 22.83 | 2×2 | 100,000 | 1760.6 | 93,939 / 4 | 2 | 0 | 4 | 26 |
| miner_r4 | `ed459a9ba3ef8089` | {-33215/6624, -322/65, 46805/235872} | 4 | 17.87 | 2×2 | 100,000 | 1655.9 | 96,376 / 2 | 1 | 0 | 4 | 26 |
| o4k | `258b81842300777a` | {-11652010579/438094020, -191549473375/8854473936, -65783596032/13456996865} | 2 | 766.45 | 8×2 | 2,843 | 50000.0 | 2,842 / 0 | 0 | 0 | 2 | 42 |
| o4k | `2ff684c0b6fea085` | {-16731/7120, 979/3120, 12800/38181} | 2 | 16.15 | 8×2 | 19,531 | 50000.0 | 19,530 / 0 | 0 | 0 | 2 | 176 |
| o4k | `3383f8a807c4e73b` | {-2560/1157, -10591/9360, 1053/7120} | 2 | 16.15 | 8×2 | 19,527 | 50000.0 | 19,526 / 0 | 0 | 0 | 2 | 174 |
| o4k | `3c4904fda805bae8` | {-247107/47056, 12975/78064, 628864/3723825} | 2 | 291.47 | 8×2 | 4,595 | 50000.0 | 4,594 / 0 | 0 | 0 | 2 | 51 |
| o4k | `4095df6a0e19dea4` | {-39225069/2433520, -34890593/2174640, 2067200/94719963} | 2 | 549.19 | 8×2 | 3,335 | 50000.0 | 3,334 / 0 | 0 | 0 | 2 | 40 |
| o4k | `6766af3ab935a67c` | {-1553408/212325, 38591/1869600, 534375/7233056} | 2 | 223.73 | 8×2 | 5,271 | 50000.0 | 5,270 / 0 | 0 | 0 | 2 | 61 |
| o4k | `6ee02563631f3f13` | {-828245/206739, -19614413/16703280, 23808/502645} | 2 | 161.78 | 8×2 | 6,163 | 50000.0 | 6,162 / 0 | 0 | 0 | 2 | 68 |
| o4k | `8d9dbe53a1a8fc5c` | {-278837/87780, -305767/187980, -16380/50369} | 2 | 40.04 | 8×2 | 12,415 | 50000.0 | 12,414 / 0 | 0 | 0 | 2 | 128 |
| o4k | `d3c458fb93f6873f` | {-6912/6409, -2639/2448, 3757/4176} | 2 | 29.96 | 8×2 | 14,343 | 50000.0 | 14,342 / 0 | 0 | 0 | 2 | 127 |
| o4k | `d648e6a3c81bb536` | {-68965447/20364960, -155013120/76378841, -607145/1751136} | 2 | 62.79 | 8×2 | 9,899 | 50000.0 | 9,898 / 0 | 0 | 0 | 2 | 102 |
| o4k1 | `2b6ab5df5cf6f7f1` | {-8193152/258315, -120547/7590, 255/2050312} | 1 | 7.82 | 8×2 | 227 | 100000.0 | 226 / 0 | 0 | 0 | 2 | 17 |
| o4k1 | `3438893f19ee7747` | {-1687950/1175921, 13724627/40469880, 705157/1569480} | 1 | 6.59 | 8×2 | 247 | 100000.0 | 246 / 0 | 0 | 0 | 2 | 16 |
| o4k1 | `3ebc714d2e51e101` | {-1189/280, -567/290, -3200/1827} | 1 | 4.75 | 8×2 | 291 | 100000.0 | 290 / 0 | 0 | 0 | 2 | 18 |
| o4k1 | `46418faddb57f5f7` | {-25094628/19139555, -13877305/19049172, 1144427/3253380} | 1 | 7.20 | 8×2 | 235 | 100000.0 | 234 / 0 | 0 | 0 | 2 | 18 |
| o4k1 | `527814c343758354` | {-937156/70035, 121481/2018940, 56925/910252} | 1 | 7.38 | 8×2 | 231 | 100000.0 | 230 / 0 | 0 | 0 | 2 | 18 |
| o4k1 | `602cc17b9ff4b688` | {-12519719/4269720, -5832225/5291624, -3125824/7228095} | 1 | 6.21 | 8×2 | 250 | 100000.0 | 248 / 0 | 0 | 0 | 2 | 15 |
| o4k1 | `7346367ba9d3d11f` | {-225/136, -119/120, 64/255} | 1 | 2.03 | 8×2 | 442 | 100000.0 | 440 / 0 | 0 | 0 | 2 | 18 |
| o4k1 | `8ba15fd73449142b` | {-37357568969/4529519280, -950856192/127419185, -225464125/441348336} | 1 | 9.57 | 8×2 | 203 | 100000.0 | 202 / 0 | 0 | 0 | 2 | 15 |
| o4k1 | `9119f51bc432c092` | {-8626277/829920, -26430976/2656185, -839475/4126496} | 1 | 8.89 | 8×2 | 211 | 100000.0 | 210 / 0 | 0 | 0 | 2 | 17 |
| o4k1 | `a4af1d6256caba7d` | {-549120/152117, 35751/155155, 517979/2187120} | 1 | 7.74 | 8×2 | 227 | 100000.0 | 226 / 0 | 0 | 0 | 2 | 15 |
| o4k1 | `c30288f09cccc85c` | {-23213347/4564560, -83480320/21528273, -491283/657965} | 1 | 9.12 | 8×2 | 207 | 100000.0 | 206 / 0 | 0 | 0 | 2 | 17 |
| o4k1 | `e6576e7efce6979c` | {-6870690624/323198707, -1734519/10111192, 9061949/1081861368} | 1 | 11.24 | 8×2 | 187 | 100000.0 | 186 / 0 | 0 | 0 | 2 | 14 |
| o4k2 | `0fe4a2131e426dd7` | {-2050938361/83598480, -2855037375/119575792, -583440256/1019441295} | 2 | 537.41 | 8×2 | 3,379 | 50000.0 | 3,378 / 0 | 0 | 0 | 2 | 32 |
| o4k2 | `8b5fb81b054b82cb` | {-576989063/160737720, -1920672325/1692569514, -23485824/168188735} | 2 | 241.97 | 8×2 | 5,055 | 50000.0 | 5,054 / 0 | 0 | 0 | 2 | 40 |
