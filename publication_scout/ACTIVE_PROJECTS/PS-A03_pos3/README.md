# PS-A03 — Price of stability of 3-player undirected Shapley network design games

**Promoted from lead:** PS-L040 (= PS-L031); deep dive `DEEP_DIVES/PS-L040_pos_3player_network_design.md`; pilot code
`DEEP_DIVES/pilots/PS-L040/`. **Field:** algorithmic game theory / network design (OR).
**Reproduction:** `REPRODUCTIONS/PS-L040_REPRODUCTION.md` (`REPRODUCED_BASELINE`).

**Status (2026-09-27, end of this session):**
* `INDEPENDENTLY_VERIFIED_CANDIDATE`: explicit integer instances with PoS up to
  **2409499999991081/1531000000000000 ≈ 1.57380797** (5 vertices, 8 edges, unique NE).
  Three independent exact checkers agree on every one.
* `CANDIDATE_CONSTRUCTION`: an explicit one-parameter family on the same graph with
  PoS = 4819/3062 − (8919/1531)·δ for every δ in (0, 10^-4]. So PoS(3) ≥ **4819/3062 ≈ 1.57380797** as a supremum.
  The family is verified in exact rational arithmetic by one implementation (`code/exact_family.py`). Four members
  are certified by three checkers.
* `EXPERIMENTAL_SIGNAL`: the systematic search on ≤ 6 vertices found nothing above 1.5738. The search is numerically
  exhaustive only in parts (§4). **The deep dive's kill criterion 2 is met** (no instance above ≈ 1.58).

Nothing here is peer reviewed and no human has checked it. Novelty was not re-audited in this session (see §7).

## 1. Frozen statement (copied from the deep dive, §1)

**Game (as defined in Disser–Feldmann–Klimm–Mihalák (DFKM), TCS 562 (2015), §1, full text read 2026-09-27).**
Undirected graph `G = (V, E)` with edge costs `c_e > 0`; players `i = 1..k`, each with a pair `(s_i, t_i)` (pairs may share
vertices). A strategy of player i is a **simple** `s_i`–`t_i` path `P_i`. In profile `P`, `n_e(P)` = number of players using
`e`; player i pays `Σ_{e∈P_i} c_e / n_e(P)`; the social cost is `cost(P) = Σ_{e : n_e(P) >= 1} c_e`. `P` is a (pure) Nash
equilibrium (NE) if no player can switch to another simple path with **strictly** smaller individual cost. `OPT` = min
social cost over all profiles (= min-cost Steiner forest for the pairs).
`PoS(game) = min_{N ∈ NE} cost(N) / OPT`; `PoS(k) = sup over all undirected games with k players`.
Potential-optimal variants (Kawase–Makino): POPoS/POPoA use only the global minimisers of Rosenthal's potential.

**Known (verified in DFKM full text):** `PoS(2) = 4/3`; for k = 3: `1769/1126 ≈ 1.5710 <= PoS(3) <= 286/175 ≈ 1.6343`
(upper bound Bilò–Bove 2011, proved through inequalities valid for potential minima; DFKM show
`POPoS(3) = POPoA(3) = 286/175` exactly, so the Bilò–Bove technique cannot go lower).

**Frozen questions.**

| id | question | what counts |
|---|---|---|
| Q1 (main) | improve the lower bound on `PoS(3)` beyond 1769/1126 | an explicit game (graph, integer costs, 3 pairs) whose every NE costs `> 1769/1126 · OPT`, certified by exhaustive enumeration of all simple-path profiles in exact arithmetic (two independent checkers) |
| Q2 (stretch) | determine `PoS(3)` exactly | matching upper bound: `PoS(3) = 286/175` via a lower-bound family approaching it, or an upper bound `< 286/175` by an argument that uses more than potential-minimum inequalities |
| Q3 (secondary) | explicit small-k lower bounds for k = 4, 5 | certified instances; any value above what the general constructions give at that k |

**Not a result:** instances found only in floating point; instances whose PoS is a supremum not attained (strict
inequalities) unless the limit is argued rigorously.

## 2. What is claimed, and what is not

| # | statement | evidence | label |
|---|---|---|---|
| C1 | The integer instance `certificates/pos3_K5minus2_8edges_delta1e-12.json` (5 vertices, 8 edges, pairs s1–T, s2–t2, s3–T) has a unique pure NE and PoS = 2409499999991081/1531000000000000 ≈ 1.5738079686. The same holds for the members at δ = 10^-4, 10^-6, 10^-8 (PoS 24086081/15310000, 2409491081/1531000000, 240949991081/153100000000). | exhaustive enumeration of all 448 simple-path profiles by three checkers with pairwise different algorithms (pilot `pos_exact.py`, pilot `verify_independent.py`, `verify/check3.py`); `results/certification_families*.json` | `INDEPENDENTLY_VERIFIED_CANDIDATE` |
| C2 | For every δ in (0, 10^-4] the costs c(δ) = x0 + δ·x1 of §3 give PoS = 4819/3062 − (8919/1531)·δ. Hence **PoS(3) ≥ 4819/3062 ≈ 1.5738080** (a supremum, not attained by this family). | `code/exact_family.py`: exact rationals. Every condition (edge costs, cost(O) = 1 ≤ every profile, N is an NE, each of the 56 cheaper profiles has one fixed strictly improving deviation) is affine in δ and checked at δ → 0+ and at δ = 10^-4 with the same witness. Four members are certified by three checkers (C1). | `CANDIDATE_CONSTRUCTION` (one exact implementation) |
| C3 | Same construction on DFKM's own 7-edge topology: sup = 1451/922 ≈ 1.5737527. This is the δ → 0 limit of the pilot's LP polish (9554/6071 ≈ 1.5737111). | as C2; members at δ = 10^-4 … 10^-12 certified by three checkers | `CANDIDATE_CONSTRUCTION` |
| C4 | Improvement over the published lower bound: 4819/3062 − 1769/1126 = 2379/861953 ≈ 0.0027600, i.e. 4.36 % of the gap to 286/175 (and 9.7·10^-5 above the pilot's 9554/6071). | exact arithmetic | — |
| S1 | On ≤ 5 vertices (via K5, which contains every such graph), for the terminal structures P3+K2 (DFKM's), P4 (DFKM Fig. 2(a)'s) and triangle: no pattern exceeds 1.5737 at LP margin 10^-5, except two. Every pattern was resolved. The two leaves are: the C2 pattern, which is DFKM's own (N, O) pattern (up to the symmetry s1↔s3) completed by one chord, limit 4819/3062; and a 7-edge graph not isomorphic to DFKM's, with the same limit 1451/922 and the same slope (`results/families/k5_p3k2_leaf2_family.json`). An independent re-run of every root survivor with the cold-started scipy B&B: 209 root survivors among 112,862 canonical patterns, 0 not exhausted, leaves at patterns [(37, 444), (165, 99)] with values [1.5737124, 1.5737497]; FastBnB leaves at [(37, 444), (165, 99)]: identical (`results/validation_K5_P3+K2_scipyBnB.json`). | `code/exhaustive_fast.py`, `results/exhaustive_K5_*.jsonl`, `results/table_exhaustive.csv` (float LP) | `EXPERIMENTAL_SIGNAL` |
| S2 | Triple structure (all three players have the same pair): PoS = 1. | two-line proof: all players on one shortest path P* is an NE, because dev(Q) − c(P*)/3 = c(Q∖P*) − c(P*∖Q)/3 ≥ 0 | `PROOF_DRAFT` (elementary) |
| S3 | Star and double terminal structures on K5: no pattern above 1.5737 found. However 152 (star), 122 (double+K2) and 257 (doubleP3) patterns remain unresolved at 300 nodes / 2 s per pattern. | `results/exhaustive_K5_*_limit300.jsonl` | `EXPERIMENTAL_SIGNAL` (incomplete) |
| S4 | 6 vertices: exhaustive pattern B&B over all target equilibria (τ = 1.5737, margin 10^-5): all 2,907 instances with 6–7 edges (24 patterns unresolved, 0 leaves); 2,361 of 3,859 instances with 8 edges (4391 unresolved, 0 leaves); the 40 best screen instances (8 unresolved, 0 leaves). K6 with direct-edge targets: 0 leaves, 65 of 506 patterns unresolved (weak evidence, see §4). The heuristic screen of all 16,526 instances found at most 1562889/1000000 ≈ 1.5628890. Nothing above 1.5737 was found on 6 vertices; dense 6-vertex graphs (≥ 9 edges, and the rest of the 8-edge ones) were covered only by the heuristic | `results/exhaustive_all_n6_m7.jsonl`, `results/exhaustive_all_n6_m8.jsonl`, `results/exhaustive_n6_top.jsonl`, `results/K6_direct_*.jsonl`, `results/search_n6.jsonl` | `EXPERIMENTAL_SIGNAL` (incomplete) |

**Not claimed:**
* that 4819/3062 equals PoS(3);
* that it is the supremum over graphs with ≤ 5 or ≤ 6 vertices. The float-LP searches are margin-dependent: at margin
  10^-6 the K5 P3+K2 run left patterns unresolved. A pattern whose δ → 0 limit exceeds 4819/3062 but whose value at
  δ = 10^-5 is ≤ 1.5737 would need a slope larger than 10.8 in δ; the two families found have slopes 4.0 and 5.8.
  The star and double structures, K6 and dense 6-vertex graphs are only partly resolved;
* novelty beyond the deep dive's audit (Bilò–Bove 2011 and Lee–Ligett 2013 unread, theses unsearched);
* anything about k = 4, 5 or about the upper bound.

## 3. The construction (C1–C2)

Vertices s1, T, s2, t2, s3 with T = t1 = t3; players s1→T, s2→t2, s3→T (terminal structure "P3+K2", as in DFKM
Fig. 2(b)). Graph: K5 minus the two edges s2–T and t2–s3 (8 edges; `networkx` atlas graph 50). Limit costs x0
(δ = 0), multiplied by 3062, and the slope direction x1, multiplied by 1531:

| edge | 3062·x0 | 1531·x1 | role |
|---|---|---|---|
| s1–T | 1659 | −5756 | N (player 1's direct edge) |
| s2–t2 | 1666 | −1717 | N (player 2) |
| T–s3 | 1494 | −1446 | N (player 3) |
| s1–s2 | 760 | −2408 | O |
| s1–t2 | 1134 | 2112 | O |
| T–t2 | 864 | −578 | O |
| s2–s3 | 304 | 874 | O |
| s1–s3 | 912 | −3502 | chord (neither) |

For δ > 0 small, the unique equilibrium N puts every player on its own direct edge:
* cost(N) = (1659 + 1666 + 1494)/3062 − (8919/1531)·δ = 4819/3062 − (8919/1531)·δ.

The optimum O is the Hamiltonian path T–t2–s1–s2–s3:
* cost(O) = (864 + 1134 + 760 + 304)/3062 = 1, identically in δ.

At δ = 0 the only tight Nash constraint of N is player 1's detour s1–s3–T, which uses the chord and shares T–s3 with
player 3. Of the 56 profiles cheaper than N, 7 are destabilised only through the δ-margin
(`results/families/k5_p3k2_best_mechanism.txt`). At δ = 0 these ties make cheaper equilibria appear, so the value
4819/3062 is a supremum, not a maximum.

DFKM's topology (7 edges, no chord; O = path s1–s2–s3–t2–T) gives the family of C3. Its limit costs, ×922, are:
s1–T 450, s1–s2 92, T–t2 260, T–s3 545, s2–t2 456, t2–s3 342, s2–s3 228. Its only tight Nash constraint at δ = 0 is
player 3's detour s3–s2–s1–T, the near-tie 664 vs 664.5 of the published instance.

## 4. Systematic search: coverage

Budget used: about 2.1 CPU-hours on ≤ 2 cores (single-threaded BLAS), 2026-09-27 12:02–13:37 UTC. This includes development, the searches (≈ 1.6 h) and the second-checker pass over the tables (≈ 0.3 h).

| part | instances / patterns | method | result |
|---|---|---|---|
| enumeration | n = 3/4/5/6: 3 / 57 / 882 / 16,526 (graph, terminal) instances after automorphism and dominance reduction (`code/topologies.py`, `results/instances_n*.csv`) | atlas of all connected graphs; multisets of 3 pairs up to Aut(G); removal of edges on no simple terminal path and of series-reducible Steiner vertices | — |
| heuristic table n = 4, 5 | 57 + 882 instances, 1.0 s each | random patterns + first-leaf DFS + LP polish + hill climbing + polish; integer rounding at scale 10^6..10^8 | 38 + 672 instances with certified PoS > 1 (check3 in the loop; all 710 re-certified by pilot `pos_exact`, 0 disagreements, `results/table_certification_n{4,5}.csv`); max 299997/200000 (n = 4) and 1538433/1000000 (n = 5) |
| heuristic table n = 6 | all 16,526 instances, 0.1 s each | same method | 10,749 instances with certified PoS > 1 (check3 in the loop). Second checker (pilot `pos_exact`, instances with ≤ 20,000 profiles): 10,612 agree, 0 disagree, 137 skipped (`results/table_certification_n6*.csv`); the 137 skipped values are check3-only and are not claims. Max certified 1562889/1000000 ≈ 1.5628890 (atlas 149, pairs 1-2 3-4 4-5) |
| exhaustive K5 (covers all graphs on ≤ 5 vertices) | 6 terminal structures (triple: proof) | pattern B&B, all N, τ = 1.5737, margin 10^-5 | P3+K2: 112,862 canonical patterns, all resolved, 2 leaves: the C2 pattern, and a second 7-edge graph with the C3 limit 1451/922. An independent re-run of all 209 root survivors with the cold-started scipy B&B gives the identical leaf set. P4: 158,085 resolved, 0 leaves. Triangle: 14,148, all pruned at the root. Star / double+K2 / doubleP3: 152 / 122 / 257 unresolved (300 nodes / 2 s), 0 leaves |
| exhaustive n = 6, 6–7 edges | all 2,907 instances; 326,680 canonical patterns | pattern B&B, all N, τ = 1.5737 | 24 unresolved patterns (16 instances), **0 leaves** |
| exhaustive n = 6, 8 edges | 2,361 of the 3,859 8-edge instances (cheapest first, up to 125 profiles); 1,792,384 canonical patterns | same, 15-minute cap | 4391 unresolved patterns (1061 instances), **0 leaves** |
| exhaustive n = 6, top-40 of the screen | 40 instances (7–8 edges), 16,388 patterns | same | 8 unresolved, 0 leaves |
| K6, direct-edge target only | 7 terminal structures, 506 canonical patterns | pattern B&B, 2,000 nodes / 15 s | 0 leaves; 65 unresolved. A sanity check shows the DFS does **not** reach a known leaf (the C2 pattern embedded in K6) within 20,000 nodes, so the K6 results are weak evidence |

Per-graph best certified values: `results/table_graphs.csv`. Per-instance tables: `results/table_instances_n*.csv`.
All certified instances: `results/certified_instances_n*.jsonl`. Exhaustive runs: `results/table_exhaustive.csv`.

**Run notes.**
* **Manual stops (partial outputs kept in `results/superseded/`, reasons in `logs/`):**
  * the first slow K5 run (replaced by the fast driver);
  * the K5 star / double+K2 runs at 20,000 nodes (replaced by the 300-node runs);
  * the K5 P3+K2 run at margin 10^-6 (patterns unresolved, see §2);
  * the margin-10^-7 runs, which crashed at the LP tolerance level (recursion) before the guard was added.
* **Exit codes.** The `(exit N)` values printed by the queue scripts are the exit codes of the `date` command
  substitution, not of the runs, so they carry no information. Completion is read from the `done` records and the
  instance counts.
* **Cores.** At most 2 cores were used, except for a few seconds-long foreground checks and one ~10 s overlap
  (a third process), which was stopped at once.
* **7-vertex graphs** were not attempted, because the budget was used up.

## 5. Structural analysis (task 5)

1. **Terminal structure.** Every pattern above 1.5737 on ≤ 5 vertices has DFKM's structure P3+K2: two players share
   one terminal (T = t1 = t3) and the third pair is disjoint. P4 (the structure of DFKM's POPoS example, Fig. 2(a)) and
   the triangle have nothing above 1.5737. Identical pairs give PoS = 1 (triple) or small values: 7/6 is the best seen
   for the double structures on ≤ 5 vertices.
2. **Equilibrium.** In both families the unique NE puts every player alone on its direct edge (no sharing in N).
   Target equilibria with heavy sharing are exactly the patterns our bounds cannot resolve (root bound H_3 = 11/6),
   but none of them produced a leaf.
3. **Optimum.** O is a Hamiltonian path through the five terminals with the shared terminal T at one end, and it is
   edge-disjoint from N. DFKM: s1–s2–s3–t2–T. 8-edge family: T–t2–s1–s2–s3.
4. **Tightness.** At the limit exactly one Nash constraint of N is tight (a T-player's detour that shares the other
   T-player's direct edge). A handful of cheaper profiles are destabilised only through the margin.
5. **Upper-bound side.** With the valid potential cuts cost(N) ≤ Φ(P), the root LP of the DFKM pattern equals
   286/175 up to the margin. The disjunctions that make N the *best* equilibrium bring it down to 1.5738. This is
   consistent with DFKM's Theorem 5 (POPoS(3) = 286/175) and suggests that potential-based arguments alone cannot
   close the gap.
6. **Parametric family.** Yes, see C2: an explicit affine family with an exactly computed limit 4819/3062, argued
   rigorously (exact verification on the whole interval (0, 10^-4]). The analogous limit on DFKM's topology is
   1451/922. Up to symmetry, C2 has the same target equilibrium and the same optimum as DFKM's instance. On K5 the best completion of DFKM's pattern adds a single chord (s1–s3 in C2's labels) and re-balances the costs. This raises the supremum from 1451/922 to 4819/3062, i.e. by 5.5·10^-5. A different 7-edge graph reaches exactly the DFKM value 1451/922 again, which suggests that this value is a natural local optimum of the direct-edge/Hamiltonian-path mechanism.

## 6. Methods and code

| file | purpose |
|---|---|
| `verify/check3.py` | third independent exact checker (stdlib only) |
| `verify/mutation_tests.py` | mutation tests of all three checkers (32 checks) |
| `verify/reproduction_inputs/` | DFKM Fig. 2(a) (ε = 1/100, 1/10^4) and the k = 2 triangle family as JSON |
| `code/topologies.py` | enumeration of (graph, terminal) instances with reductions |
| `code/engine.py` | vectorised float evaluator, pattern LP, dive, polish, branch and bound, heuristic search |
| `code/fastroot.py` | warm-started HiGHS root screening and branch and bound (`FastRoot`, `FastBnB`) |
| `code/exhaustive_bnb.py`, `code/exhaustive_fast.py` | exhaustive pattern search on K_n / a given graph with symmetry reduction |
| `code/exhaustive_all.py`, `code/run_top6.py`, `code/ansatz_all.py` | exhaustive search over many instances (sparse n = 6; top of the screen; shortest-hop ansatz, tested but not run at scale) |
| `code/run_search.py`, `code/certify.py` | heuristic table search with integer rounding and check3 certification |
| `code/exact_family.py`, `code/analyze_family.py` | exact parametric family (C2, C3) and its mechanism |
| `code/certify_all.py`, `code/certify_table.py`, `code/build_tables.py` | three-checker certification, second-checker pass over the tables, table builder |
| `code/run_*.sh`, `code/k6_embed_check.py` | the run scripts actually used, and the K6 sanity check |
| `logs/` | run logs (including manual interventions: stopped runs are recorded with reasons) |
| `results/superseded/` | partial outputs of stopped runs (kept for the record, not used for claims) |

Model conventions as in DFKM §1: simple-path strategies, pure NE with strict improvement, shared terminals allowed,
positive costs. Exact arithmetic for every claimed value. Floats only in the searches; nothing float-only is claimed.

## 7. Recommendation

The kill criterion of the deep dive is met (no instance above ≈ 1.58 on ≤ 6 vertices). The certified improvement is
real but small:
* 1769/1126 ≈ 1.571048 → 4819/3062 ≈ 1.573808, which is 4.4 % of the gap to 286/175;
* the pilot already had 9554/6071 ≈ 1.573711.

**Recommendation: stop the k = 3 lower-bound attack.** A short note ("certified 4819/3062, numerically exhaustive
evidence on ≤ 5 vertices, method") is marginal on its own. It becomes reasonable only if it is bundled with Q3
(k = 4, 5 tables with the same pipeline) or with an upper-bound argument (Q2). Decide with a human.

If continued, the next steps are:
1. Novelty: read Bilò–Bove (2011) and Lee–Ligett (EC 2013) in full; search the ETH theses.
2. An AGT expert should confirm the model conventions.
3. k = 4, 5 with the same pipeline (Q3).
4. Stronger relaxations (e.g. disjunctive cuts) to resolve the star/double structures and K6.

## 8. File index

| path | contents |
|---|---|
| `ATTACK_PLAN.md` | strategies and their status |
| `code/` | search, exhaustive branch and bound, exact families, certification, table builder (§6) |
| `verify/` | third independent checker, mutation tests, reproduction inputs |
| `certificates/` | certified instances (JSON: integer costs, exact PoS) and the two exact families |
| `results/` | instance lists, search logs (JSONL), tables (CSV), exhaustive-run logs, families, certification summaries |
| `logs/` | run logs |
| `../../REPRODUCTIONS/PS-L040_REPRODUCTION.md` | reproduction record of the published baseline |

## 9. Reproduce the headline claims

```
cd publication_scout/ACTIVE_PROJECTS/PS-A03_pos3
python3 verify/check3.py certificates/pos3_K5minus2_8edges_delta1e-*.json          # C3
python3 ../../DEEP_DIVES/pilots/PS-L040/verify_independent.py certificates/pos3_K5minus2_8edges_delta1e-8.json   # C2
python3 code/certify_all.py /tmp/cert.json certificates/pos3_*.json                # all three checkers
python3 code/exact_family.py results/families/k5_p3k2_best_spec.json /tmp/fam      # exact family, sup 4819/3062
python3 verify/mutation_tests.py                                                   # 32 mutation checks
python3 code/exhaustive_fast.py 5 "0-1 2-3 4-1" 1.5737 /tmp/k5.jsonl 20000 60       # K5, P3+K2 (about 2 min)
```

## 10. Orchestrator review and decision (2026-09-27)

* **Fourth independent check.** The orchestrator wrote `verify_orchestrator/check_orch.py` without reading the
  project's checkers. It enumerates all simple-path profiles and finds all strict-improvement pure NE and the optimum,
  in exact rationals. It reproduces all eight certificates in `certificates/` exactly (profile counts, a unique NE,
  PoS) and the DFKM baseline 1769/1126 (`verify_orchestrator/check_orch_output.txt`).
  * The best instance, PoS = 2409499999991081/1531000000000000 ≈ 1.5738079686, is therefore confirmed by four
    implementations.
* **Decision: `PARK`**, following the kill rule in the deep dive (criterion 2).
  * The systematic search over graphs with at most 6 vertices found nothing above about 1.5738.
  * The improvement over the published 1769/1126 is 0.00276, i.e. 4.4 % of the gap to 286/175.
  * The certified instance (`INDEPENDENTLY_VERIFIED_CANDIDATE`) and the family supremum 4819/3062
    (`CANDIDATE_CONSTRUCTION`, one exact implementation) are preserved as negative/partial results.
* **Human decision needed.** Should these values go into a short note together with k = 4, 5 tables, or stay as
  archived evidence? Bilò–Bove (2011) and Lee–Ligett (2013) must be read before any claim.
