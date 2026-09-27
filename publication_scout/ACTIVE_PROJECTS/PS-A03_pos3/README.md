# PS-A03 — Price of stability of 3-player undirected Shapley network design games

**Promoted from lead:** PS-L040 (= PS-L031); deep dive `DEEP_DIVES/PS-L040_pos_3player_network_design.md`; pilot code
`DEEP_DIVES/pilots/PS-L040/`. **Field:** algorithmic game theory / network design (OR).
**Status (2026-09-27, project start):** `CANDIDATE_CONSTRUCTION` (pilot instance PoS = 9554/6071, two checkers).
This file is updated as the work proceeds; see the results section at the end.

Nothing here is peer reviewed and no human has checked it.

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

## 2. File index

| path | contents |
|---|---|
| `ATTACK_PLAN.md` | strategies and their status |
| `code/` | search code (topology enumeration, float screening, LP polish, exact certification driver) |
| `verify/` | third independent checker and mutation tests |
| `results/` | per-topology table (CSV), search logs (JSONL) |
| `certificates/` | certified instances (JSON, integer costs, exact PoS) |
| `logs/` | run logs |
| `../../REPRODUCTIONS/PS-L040_REPRODUCTION.md` | reproduction record of the published baseline |

## 3. Interim results (2026-09-27 ~12:45 UTC; superseded by the final section below when it exists)

* Third checker `verify/check3.py` written and tested; mutation tests `verify/mutation_tests.py`: 32 checks, 0 failures.
* Reproduction: `../../REPRODUCTIONS/PS-L040_REPRODUCTION.md` (`REPRODUCED_BASELINE`).
* Exact family on an 8-edge graph on 5 vertices: sup = **4819/3062 ≈ 1.5738080** (verified over Q(δ));
  certified member with PoS = 240949991081/153100000000 ≈ 1.5738079 (three checkers, unique NE):
  `certificates/pos3_K5minus2_8edges_delta1e-8.json`.
* DFKM topology: the family supremum is 1451/922 ≈ 1.5737527. The exhaustive pattern B&B on that topology (margin 10^-5)
  finds nothing better.

