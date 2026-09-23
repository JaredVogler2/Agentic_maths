# P04 construction line: searching for an H = 3 cover (existence attack)

**Date:** 2026-09-23. **Thread:** existence / construction (separate from the exhaustive sweeps and the proof attempt).
**Labels:** **PROVED** = complete proof written here; **CHECKED** = computation, exact range stated;
**CONJECTURE** = heuristic only. Heuristic searches (tabu, LNS, randomized DFS) are *incomplete*: when they do not
find something, that is **not** a proof of non-existence and is reported as "not found (heuristic)".

## 0. Summary

* **No H = 3 cover was found.** Nothing was written to `results/P04/candidates/` because no search produced a
  cover without 2-hit classes (the saving pipeline routes any such cover there and runs both verifiers on it).
* **New near-miss certificates (CHECKED, both verifiers accept at H = 2).** IRDCS with exactly two 2-hit classes at
  n = 53, 55, 57 (known), and new at **n = 68, 69, 72, 79, 86, 87, 88, 91** and more (full list in §2, files in
  `results/P04/construct/near_miss/`). Combined with the exhaustive "≤ 1 two-hit class is infeasible for n ≤ 68"
  scan, **the minimum number of 2-hit classes is exactly 2 at n = 68** (and at 53, 55, 57).
* **No IRDCS with ≤ 1 two-hit class was found** at any n in 58..120 (heuristic; see §3). The best value reached by
  every heuristic at every n in 58..200 is 2, 3 or 4 (and 5 at n = 190). There is no sign of the
  "number of 2-hit classes" going down with n. The heuristic effort per n was constant, and the problem gets harder
  with n, so this is weak evidence only.
* **Structure of near-misses (CHECKED on all certificates found).**
  * heft Σ1/m ∈ [0.999, 1.012];
  * a *run of 9–15 consecutive moduli, all used*, located around [0.22n, 0.38n];
  * a backbone of 2–6 classes with m ≤ n/5 carrying 11–49 points;
  * the two 2-hit classes have large moduli (≈ 0.4n–0.5n or even ≈ 0.9n), and their missing third point would lie
    3–46 beyond n;
  * large *pencils* (many classes through one external point) occur (e.g. 7 classes through 60 = n+3 at n = 57).
* **Maximal extension is a free improvement (CHECKED).** About half of the covers found at length n are exact on a
  longer interval (Lemma 1.4). This produced T = 2 covers at 72, 79, 86, 88 and 91. The tabu search now scores every
  cover on its maximal extension.
* **Pure pencil covers essentially do not exist (CHECKED).** No IRDCS at all consists of two pencils (n ≤ 57). Among
  3-pencil configurations only 4 instances at n = 40 have one. So pencils can be a backbone but not the whole cover.
* **H = 3 packings (only ≥3-hit classes, moduli ≥ 5, holes allowed):** the best number of uncovered points found is
  about 4–6 for n = 60..300 (§4).

## 1. Tools written (all in `src/p04/construct/`)

| file | what it does |
|---|---|
| `rsearch.c` | Randomized MRV DFS with incremental counters and Luby restarts (`-mode dfs`), and LNS (`-mode lns`: destroy classes by window/band/ends/short/random, exact DFS repair with a node limit). Rows are real classes (≥ Hmin hits; cost 1 if < L hits) and optional hole rows. Target cost T. |
| `tabu.c` | Weighted tabu / breakout local search over packings (add a class, drop conflicts). Soft mode penalises short classes; `-hard` enforces ≤ T short classes. Every full cover is also scored on its **maximal extension** (lines `XCOVER`). Moduli can be excluded (`-x 2,3`). About 1–3 million moves/s. |
| `pencil.c` | Exhaustive search over all k-pencil configurations (k = 2, 3). All classes must pass through one of k external points. Each instance is solved completely. |
| `cpsat_min2hit.py` | CP-SAT: minimise #(classes with < L hits) [+ holes]. Options: `--band lo:hi` forces every modulus in [lo,hi] to be used; also `--fix`, `--hint`, `--exclude`, `--minmod/--maxmod`. |
| `analyse.py`, `pencils.py`, `extend.py`, `postproc.py` | Structure reports: hits, bands, backbone, 2-hit class positions, pencils, maximal extension, runs of consecutive moduli, heft. |
| `save_certs.py` | Extracts covers from logs and re-checks them at the definition level. Keeps covers (and their maximal extensions) with ≤ T two-hit classes, dedupes up to reflection and writes JSON. Runs **both** verifiers (`verifiers/p04_verify.py` and `verifiers/p04_verify`) at H = 2 and H = 3. A cover with 0 two-hit classes would go to `results/P04/candidates/`. |
| `sweep_tabu.sh`, `sweep_tabu2.sh` | Sweep drivers (logs in `results/P04/construct/`). |

Build: `gcc -O3 -march=native -o /tmp/tabu src/p04/construct/tabu.c` (same for `rsearch.c` and `pencil.c`).

PLACEHOLDER_REST
