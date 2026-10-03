# PS-L040 feasibility pilot (exploratory — not a result)

Written 2026-09-27. python3.11, networkx, numpy, scipy 1.17.1 (HiGHS LP), exact arithmetic with `fractions.Fraction`.
Single process, single thread. Total pilot CPU about 9 minutes.

## Files
* `pos_exact.py` — exact PoS / PoA / potential-optimal PoS & PoA of a small undirected Shapley network design game by
  enumerating all simple-path profiles; checks every alternative simple path for the Nash condition. Contains the two
  published instances of Disser–Feldmann–Klimm–Mihalák (TCS 562, 2015, Fig. 2(a), 2(b); edge costs read from the
  published figure on 2026-09-27) and our own 2-player triangle family.
* `verify_independent.py` — independent re-check (different algorithms): optimum by brute force over all edge subsets
  (Steiner forest), Nash condition by exact Dijkstra best responses, equilibria over DFS-generated simple-path profiles.
* `pos_search.py` — naive multiplicative-noise hill climbing on edge costs for a fixed topology (numpy float evaluator;
  `margin > 0` counts near-equilibria as equilibria, so that found instances survive rounding).
* `pos_refine.py` — search from the published Fig. 2(b) costs, then integer rounding + exact check.
* `pos_lp_polish.py` — fixes the target equilibrium, an optimum and, for every other profile, either "not cheaper than
  the target" or one improving deviation; the resulting LP in the edge costs is solved (HiGHS) and the rounded instance
  is re-verified exactly.
* `pos_k5_from_disser.py` — embeds the polished instance into K5 and repeats search + polish (inconclusive run).
* `instance_*.json` — instances (players, integer edge costs, claimed PoS).

## Commands, runtimes and output
| command | runtime | output |
|---|---|---|
| `python3 pos_exact.py` | 0.2 s | Fig. 2(b): 125 profiles, unique NE, **PoS = 1769/1126** (reproduced). Fig. 2(a), ε = 1/100, 1/10000: PoS = 1, POPoS = POPoA = 1144/(700 + 3ε) → 286/175 (reproduced). Triangle (u–v 1, u–w 1, v–w 1/2 + δ; players u→v, u→w): PoS = 2/(3/2 + δ) → 4/3 (δ = 1/1000: 2000/1501), PoS = 1 at δ = 0 |
| `python3 pos_search.py fig2b-local 60 1` | 60 s | float PoS 1.573466 from the published costs; exact re-check of rational rounding: PoS ≈ 1.5734659, unique NE |
| `python3 pos_refine.py 90 2 10000` | 90 s | rounding to integers at scale 10^4 destroyed the effect (PoS = 1; `instance_seed2_scale10000.json`) — the landscape is discontinuous |
| `python3 pos_refine.py 90 3 100000 2e-5` | 90 s | integer instance `instance_seed3_scale100000_margin2e-05.json`: **PoS = 61137/38863 ≈ 1.5731415**, unique NE |
| `python3 pos_lp_polish.py instance_seed3_scale100000_margin2e-05.json 1/100000` | 0.6 s | LP local optimum 1.5737124 (δ = 10^-5); `instance_lp_polish_scale1000000.json`: **PoS = 9554/6071 ≈ 1.5737111**, unique NE; scale 10^5: 12229/7771 ≈ 1.5736713 |
| `python3 verify_independent.py <each instance json>` | < 1 s each | agrees on every instance (Disser 1769/1126; 61137/38863; 12229/7771; 9554/6071) |
| `python3 pos_search.py K5-random 60 7` | 60 s | 1.5148 (random start on K5 with the same terminals) |
| `python3 pos_search.py fig2b-random 60 11` | 60 s | 1.0 (random start on the Fig. 2(b) topology: flat landscape) |
| `python3 pos_k5_from_disser.py 90 5` | 95 s | K5 embedding of the polished instance (3 extra edges, start cost 10^6): the margin-robust climb fell to 1.535 and the LP polish gave 289857/188410 ≈ 1.53844 (`instance_k5_seed5.json`) — inconclusive: normalisation made the margin too strict; no statement about K5 is made |

Instance with PoS = 9554/6071 (players s1→T, s2→t2, s3→T, where T is the common terminal t1 = t3), edge costs:
s1–T 189633, s1–s2 38772, T–t2 109568, s3–T 229662, s2–t2 192161, s3–t2 144127, s2–s3 96077.
The unique Nash equilibrium uses the three edges s_i–t_i (cost 611456); the optimum uses the other four edges
(cost 388544); 611456/388544 = 9554/6071.

**Status label:** `CANDIDATE_CONSTRUCTION` (pilot). Before any claim: third independent implementation, a model check
by an AGT expert (strategy space = simple paths, strict-improvement Nash condition, as in Disser et al. §1), and the
remaining prior-art checks listed in the deep dive.
