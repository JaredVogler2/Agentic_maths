# REPRODUCTION — PS-L040 / PS-A03 (price of stability, 3-player undirected Shapley network design)

**Label:** `REPRODUCED_BASELINE`. **Date:** 2026-09-27 (runs 12:06–12:40 UTC). Nothing here is peer reviewed; no human
has checked it.

| field | value |
|---|---|
| paper | Y. Disser, A. E. Feldmann, M. Klimm, M. Mihalák, *Improving the H_k-bound on the price of stability in undirected Shapley network design games*, Theoretical Computer Science 562 (2015) 557–564, doi:10.1016/j.tcs.2014.10.037 (arXiv:1211.2090). Full text read by the deep-dive auditor on 2026-09-27 (`DEEP_DIVES/PS-L040_pos_3player_network_design.md` §2). The edge costs of Fig. 2(a) and 2(b) are those transcribed from the published figure into `DEEP_DIVES/pilots/PS-L040/pos_exact.py`; this reproduction agent did **not** re-read the PDF and relies on that transcription. |
| k = 2 source | PoS(2) = 4/3 is attributed by DFKM to Anshelevich et al. (SIAM J. Comput. 38(4), 2008) and Christodoulou et al. (WAOA 2009); neither was opened (known here only through DFKM's text). |
| results reproduced | **R1** DFKM Fig. 2(b) (5 vertices, 7 edges, T = t1 = t3): 125 simple-path profiles, a **unique** NE (each player on its edge s_i t_i), **PoS = 1769/1126** ≈ 1.571048. **R2** DFKM Fig. 2(a): POPoS = POPoA = 1144/(700 + 3ε) → **286/175** (ε = 1/100: 114400/70003; ε = 1/10000: 11440000/7000003); this instance has PoS = 1 (three NE, the optimum is one of them), exactly as DFKM use it (a POPoS, not a PoS, example). **R3** k = 2: the tight value **4/3** as a supremum through the pilot's triangle family (u–v 1, u–w 1, v–w 1/2 + δ; players u→v, u→w): PoS = 2/(3/2 + δ) (δ = 1/10: 5/4; δ = 1/1000: 2000/1501), and PoS = 1 at δ = 0 (the tie makes the optimum an equilibrium). **R4** the pilot's own instances (PoS = 61137/38863, 12229/7771, 9554/6071, 289857/188410, and 1 for the rounded seed-2 instance). |
| implementation | Three checkers with different algorithms: C1 `DEEP_DIVES/pilots/PS-L040/pos_exact.py` (networkx simple paths, all deviations enumerated, OPT = min over profiles, `Fraction`); C2 `DEEP_DIVES/pilots/PS-L040/verify_independent.py` (recursive DFS paths, Dijkstra best responses, OPT by brute force over all edge subsets, `Fraction`); C3 `ACTIVE_PROJECTS/PS-A03_pos3/verify/check3.py` (new; stdlib only: breadth-first path enumeration cross-checked by a subset-DP path counter, integer arithmetic after scaling by lcm(denominators)·lcm(1..k), OPT by Dreyfus–Wagner Steiner-tree DP + minimum over set partitions of the pairs, Bellman–Ford best responses cached per opponents' profile). Reproduction inputs for C3: `ACTIVE_PROJECTS/PS-A03_pos3/verify/reproduction_inputs/*.json`. |
| hardware | 4 vCPU Intel Xeon @ 2.10 GHz, 15 GB RAM (Linux 6.18). Shared: two other jobs used about 3.5 cores during these runs. |
| software | Python 3.11.15; networkx 3.6.1; numpy 2.4.6; scipy 1.17.1 (`linprog`, method `highs`); highspy 1.15.1 (HiGHS 1.15.1, githash 04024d7; used only by the PS-A03 search code); exact arithmetic with `fractions.Fraction` (C1, C2) and Python integers (C3). BLAS threads pinned to 1. |
| seeds | pilot search seeds as in the pilot README: 1 (`pos_search.py fig2b-local`), 2 and 3 (`pos_refine.py`), 7 (`K5-random`), 11 (`fig2b-random`), 5 (`pos_k5_from_disser.py`). R1–R3 are deterministic exhaustive enumerations (no seed). |
| exact-arithmetic policy | Every reproduced value is an exact rational computed by exhaustive enumeration of all simple-path profiles. Floats appear only inside the pilot searches (`pos_search.py`, `pos_refine.py`, `pos_lp_polish.py`), and every float result is re-checked exactly. |
| runtime | `pos_exact.py` 0.19 s (R1–R3); `verify_independent.py` 0.03 s per 5-vertex instance, 0.31 s for the K5 instance; `check3.py` 0.11 s for all six pilot instances; mutation tests (`verify/mutation_tests.py`, all three checkers) 2.9 s; `pos_lp_polish.py` 0.59 s; `pos_search.py` 60 s runs; `pos_refine.py` 90 s runs; `pos_k5_from_disser.py` 91.4 s. |

## Commands (all run in a scratch copy of the pilot directory, because the pilot scripts write instance files into the working directory)

| command | output (this run) | agrees with pilot README / DFKM? |
|---|---|---|
| `python3 pos_exact.py` | Fig. 2(b): paths [5,5,5], 125 profiles, OPT 1126, 1 NE, PoS = PoA = POPoS = 1769/1126; Fig. 2(a) ε = 1/100: POPoS 114400/70003, PoS 1; ε = 1/10000: POPoS 11440000/7000003, PoS 1; triangle δ = 1/10: 5/4, δ = 1/1000: 2000/1501, δ = 0: 1 | yes (R1, R2, R3) |
| `python3 verify_independent.py <json>` (6 instances) | 1769/1126, 61137/38863, 12229/7771, 9554/6071, 1 (2 NE), 289857/188410; `agree=True` for all | yes |
| `python3 check3.py <json>` (6 pilot instances + 5 reproduction inputs) | same values; Fig. 2(a) POPoS = 114400/70003 and 11440000/7000003 with PoS = 1 (3 NE); triangle 5/4, 2000/1501, 1; exit code 0 | yes |
| `python3 pos_lp_polish.py instance_seed3_scale100000_margin2e-05.json 1/100000` | LP value 1.5737124 (6 rounds); integer instances at scales 10^5 and 10^6 with PoS 12229/7771 and 9554/6071 | yes; both regenerated JSON files are byte-identical to the committed ones |
| `python3 pos_search.py fig2b-local 60 1` | 503,713 evaluations, float PoS 1.573466; exact re-check 1.5734658656920824, 1 NE | yes |
| `python3 pos_refine.py 90 2 10000` | 833,633 evaluations; integer instance PoS = 1 (2 NE) | yes (content byte-identical; see discrepancy 1 for the file name) |
| `python3 pos_refine.py 90 3 100000 2e-5` | 843,305 evaluations; PoS = 61137/38863, 1 NE | yes; byte-identical JSON |
| `python3 pos_search.py K5-random 60 7` | 15,597 evaluations, float 1.513813; exact re-check 1.5138133 | close to the README's 1.5148 (discrepancy 2) |
| `python3 pos_search.py fig2b-random 60 11` | 547,560 evaluations, 1.000000 | yes |
| `python3 pos_k5_from_disser.py 90 5` | robust climb 1.5350568; LP 1.5384323; integer PoS = 289857/188410 | yes; byte-identical JSON |

## Discrepancies

1. **File name.** The pilot README says that `pos_refine.py 90 2 10000` produces `instance_seed2_scale10000.json`. The
   current code writes `instance_seed2_scale10000_margin0.0.json`, whose content is byte-identical to the committed
   file. So the committed file was renamed by hand. This is harmless.
2. **Wall-clock-limited searches.** `pos_search.py` stops after a fixed number of seconds, so its result depends on the
   machine load. `K5-random` gave 1.513813 after 15,597 evaluations; the README reports 1.5148. The other time-limited
   runs happened to give the same values. None of these numbers is a claim.
3. **Literature values.** None. R1 is exact (1769/1126, unique NE, as DFKM state). R2 has the published limit 286/175.
   R3 has the published 4/3 as a supremum.

## Trust assessment

**High** for R1–R3. Three checkers with pairwise different algorithms (paths, best responses, optimum, arithmetic)
agree exactly on every instance. The mutation tests (`ACTIVE_PROJECTS/PS-A03_pos3/verify/mutation_tests.py`,
32 assertions, 0 failures) exercise four kinds of change:
* invariance mutations (value unchanged): scaling, relabelling, reversed pairs, permuted players, a pendant vertex,
  an expensive chord, a subdivided edge;
* value mutations: every edge ±1, a deleted edge, a cheap chord, an expensive NE edge. All three checkers agree on
  every mutated value. For the margin-polished 9554/6071 instance, all 14 unit perturbations match the value
  predicted from its NE and OPT edge sets;
* a false claimed value, which is reported as a disagreement;
* seven malformed inputs, which the third checker rejects.

One observation from the mutations: the published DFKM Fig. 2(b) instance sits on near-ties. 9 of its 14 unit
perturbations change the equilibrium structure (for example s1–T + 1 gives PoS = 1). This is consistent with a
hand-optimised published instance.

Residual risk: the Fig. 2(a)/2(b) costs come from one transcription of the published figure. The model conventions
(simple paths, strict improvement, shared terminals) follow DFKM §1 as read by the deep-dive auditor, and an AGT
expert should confirm them.
