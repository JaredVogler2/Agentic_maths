# P04 artifact index

One line per artifact. P04 status: **open, not solved.** No H = 3 cover is known, and there is no proof that none
exists. The numbers live in `COVERAGE.md`, which is generated.

## Top level (`results/P04/`)
| path | what it is |
|---|---|
| `ledger.jsonl` | Append-only experiment ledger, one JSON object per run and n (n, min_hits, solver, status, seconds, threads, params, note) |
| `summarize_ledger.py` | Reads the ledger and writes `COVERAGE.md`: UNSAT n-ranges per solver family and code base, split into unconditional and symmetry/pruning lines, plus the ≥1 / ≥2 / ≥3 code-base frontiers, the t ≤ 1 scan frontier and ledger compute |
| `COVERAGE.md` | Generated coverage tables and per-n matrix. Do not edit by hand; re-run the script |
| `README.md` | This index |

## Problem and status notes (`research/`, `prompts/`)
| path | what it is |
|---|---|
| `prompts/P04_EXACT_CONGRUENCE_COVER_3_HITS.md` | Original task prompt |
| `research/P04_SOURCE_DOSSIER.md` | Frozen statement, offline openness evidence (2026-09-23), references |
| `research/PRIOR_ART_AUDIT_2026-09-25.md` | Web-enabled openness and prior-art check (2026-09-25). Q1 is still open. The finite range n ≤ 105 was already reported by Emanuel's 2011 thesis (Ch. 4), so P04's range goes beyond it only for 106 ≤ n ≤ 114 (see `REPORT.md` §2, §3(a)) |
| `research/P04_SOLVED_NEIGHBOR_Q3.md` | The solved "all moduli divisible by 4" neighbour (n = 344); not a P04 target |
| `research/P04_AGENT_HANDOFF.md` | Instructions for offline agents |
| `research/P04_PROOF_ATTEMPT.md` | Lemmas 1.1–1.6, Theorem A, Theorem B (modulus ≤ n/5), killed laws, near-miss data |
| `research/P04_PROOF_REFEREE.md` | Referee report on the above: everything PROVED verified, minor wording fixes |
| `research/P04_PROOF_ATTEMPT_2.md` | Theorem B6 (modulus ≤ n/6), Theorem C, the limits of the LP method, t ≤ 2 enumeration, with the referee notes inline |
| `research/P04_ENDSEARCH_REVIEW.md` | Adversarial review of endsearch.c and run_frontier.py (no soundness bug; F1–F9) |
| `research/P04_DLX_REVIEW.md` | Adversarial review of the dlx.c fast mode, splitting, driver and ledger provenance (no soundness bug; F1–F5) |
| `research/P04_SAT_REVIEW.md` | Adversarial review of the SAT encoding and DRAT checker (no soundness bug; M1–M5) |
| `research/P04_CPSAT_VERIFIER_REVIEW.md` | Adversarial review of the CP-SAT model and both verifiers (no soundness bug; D1, O1–O5) |
| `research/P04_CONSTRUCTION_NOTES.md` | Existence attack: tabu/LNS/pencils, 32 near-miss certificates (§2) plus the checker's new t = 2 / t = 3 covers (§11.3), heft identity, pencil lemma |
| `research/P04_THEORY.md` | **Missing.** Cited by `src/p04/theory_checks.py` and by the mod-4 ledger lines, but never committed |

## Verifiers (`verifiers/`)
| path | what it is |
|---|---|
| `verifiers/README.md` | Certificate format, acceptance condition, exit codes |
| `verifiers/p04_verify.py` | Definition-level Python verifier (`--min-hits H`) |
| `verifiers/p04_verify.c` | Independent C verifier with its own strict JSON parser and bitset walk. Build: `gcc -O2 -std=c99 -o verifiers/p04_verify verifiers/p04_verify.c` |

## Solvers and proof code (`src/p04/`)
| path | what it is |
|---|---|
| `candidates.py` | Candidate classes (a, m), 1 ≤ a ≤ m, with ≥ H hits; reflection helper |
| `cpsat_solver.py` | OR-Tools CP-SAT model, sweeps, cubes, enumeration, ledger writer |
| `README.md` | CP-SAT model, option soundness, benchmarks |
| `dlx.c` | Dancing links plus bitset `inc` engine; `--sym`, `--probe`, `--part` |
| `DLX_README.md` | DLX model, option soundness, timings, sweep driver |
| `endsearch.c` | MRV bitset backtracker: count mode, split `-p/-d`, short-class cap `-t/-L`, `-m`, reflection `-s/-S` |
| `run_frontier.py` | Parallel split driver for endsearch; writes `sweeps/frontier.jsonl` and the ledger; checks every certificate with both verifiers |
| `sat_solver.py` | Own CNF encoding, pysat back ends, cube-and-conquer, embedded forward DRAT checker |
| `SAT_README.md` | SAT encoding, symmetry argument, DRAT checking, results |
| `proof_checks.py` | Exact checks for PROOF_ATTEMPT (`thmB`, cores, LPs) |
| `proof2_checks.py` | Theorem B6 certificate (`verifyB6`, `smallB6`, `stressB6`, `scan`) and the referee's re-check (`referee`) |
| `referee_checks.py` | The first referee's independent checker (`all`, `thmA`, `thmB`, `h3`, `irdcs`) |
| `theory_checks.py` | Checks for the missing `P04_THEORY.md`, including the restricted mod-4 lane scan (`mod4`) |
| `construct/tabu.c` | Weighted tabu / breakout local search over packings, with maximal-extension scoring |
| `construct/rsearch.c` | Randomized MRV DFS with restarts, and LNS with exact repair |
| `construct/pencil.c` | Exhaustive k-pencil (k = 2, 3) cover search |
| `construct/cpsat_min2hit.py` | CP-SAT that minimises the number of short classes (band, fix, hint, exclude options) |
| `construct/analyse.py`, `pencils.py`, `extend.py`, `postproc.py` | Structure reports: hits, bands, backbone, pencils, maximal extension, heft |
| `construct/save_certs.py` | Extracts covers from logs, dedupes them and runs both verifiers; would route an H = 3 cover to `results/P04/candidates/` |
| `construct/sweep_tabu.sh`, `construct/sweep_tabu2.sh` | Tabu sweep drivers |
| `endsearch`, `endsearch_w2`, `endsearch.t1bin`, `dlx` | Compiled binaries (untracked; rebuild from source) |

## Tests (`tests/p04/`)
| path | what it is |
|---|---|
| `bruteforce_count.py` | Independent plain-backtracking counter; writes `data/p04/bruteforce_counts.json` and ledger lines |
| `test_verifiers.py` | Verifier corpus tests, differential tests, CP-SAT enumeration cross-check |
| `test_cpsat.py` | CP-SAT unit tests (20) |
| `test_cpsat_verifier_review.py` | Review tests (26), including the D1 regression |
| `test_dlx.py` | DLX tests plus the sweep driver (`--sweep`) |
| `test_dlx_review.py` | DLX kill suite, Python tree replica, mutation driver |
| `test_endsearch.py` | endsearch review suite (`--quick` passes 2,829/2,829 on the current source) and mutation driver |
| `test_sat.py` | SAT component tests (23) |
| `test_sat_review.py` | SAT review tests (16), including a reference DRAT checker |
| `data/` | Certificate corpus (pos/neg/bad/diff) and `manifest.json` |

## Data and results
| path | what it is |
|---|---|
| `data/p04/bruteforce_counts.json` | Exhaustive counts: H = 2 for n ≤ 28, H = 3 for n ≤ 61 (all 0) |
| `results/P04/candidates/endsearch_H2_n17_6412f2d871b1.json` | H = 2 test certificate from the frontier driver. **There is no H = 3 candidate** |
| `results/P04/construct/counts_lowdefect.txt` | Exact counts of IRDCS with ≤ 3 two-hit classes (n = 31..48) and ≤ 2 (n = 53, 55) |
| `results/P04/construct/tabu_trend_x23.txt` | Tabu sweep A: best number of 2-hit classes for n = 58..200 |
| `results/P04/construct/tabu_T1hunt_58_120.log` | Tabu sweep B: t ≤ 1 hunt for n = 58..120 (none found) |
| `results/P04/construct/lns_T1_from_T2.log` | LNS from t = 2 covers towards t = 1 (none found) |
| `results/P04/construct/h3_deficit_tabu.txt` | H = 3 packings with holes (best 4–7 uncovered for n = 60..200) |
| `results/P04/sweeps/frontier.jsonl` | run_frontier records: endsearch n = 17 (H = 2 test), 40, 41, 60–62, 97–108 |
| `results/P04/sweeps/min_two_hit_cap.txt` | endsearch t ≤ 2 / t ≤ 3 scan, n = 17..53 |
| `results/P04/sweeps/min_two_hit_t12_54_90.txt` | t ≤ 1 and t ≤ 2 at n = 54, t ≤ 1 at n = 55 |
| `results/P04/sweeps/min_two_hit_t1_55_100.txt.snapshot` | Committed snapshot of the t ≤ 1 scan (n = 55..71) |
| `results/P04/sweeps/endsearch_H3_count_71_160.txt.snapshot` | Unconditional endsearch count log for n = 71..96 (backfilled into the ledger) |
| `results/P04/sweeps/frontier_97_127.log.snapshot`, `frontier_100_140.log.snapshot` | Early frontier logs (the second is empty: that run was aborted) |
| `results/P04/sweeps/dlx_frontier_106_114.log.snapshot` | DLX fast-mode frontier log for n = 106..114, all UNSAT (n = 114: 2.39e9 nodes, 5,642 s wall on 3 parts); the sweep was stopped after n = 114 |
| `results/P04/sweeps/run_min_two_hit_t1.sh` | Driver for the t ≤ 1 scan |
| `results/P04/sweeps/cpsat_uncond_rerun.sh` | Unconditional CP-SAT re-runs for n = 71, 73–75, 77–79 |
| `results/P04/sweeps/stop_dlx_after_114.sh` | Watcher that stops the DLX sweep after n = 114 (it fired on 2026-09-23) |
| `results/P04/sweeps/live/` | Untracked live logs: t ≤ 1 scan (done to n = 71; n = 72 killed by a container restart), endsearch confirmation (n = 99, 101–108 done; n = 109 killed by a container restart; n = 100 done in its own run, `endsearch_n100.log`), DLX frontier n = 106..114, CP-SAT re-runs, dlx plain n = 100 re-run |
| `results/P04/exploratory/` | Early unreviewed orchestrator probes (see its README): quick CP-SAT, LP, cores, symmetric covers, deficit, min-2-hit |

## Near-miss certificates (`results/P04/construct/near_miss/`)
39 files: 36 IRDCS with **exactly two** 2-hit classes (29 lengths) and 3 with exactly three (n = 54, 55, 56).
Each is accepted by both verifiers at `--min-hits 2` and rejected at `--min-hits 3`; all 39 were re-checked
2026-09-23 (fact-check, about 23:10 UTC). The 2-hit classes are given as (least element, modulus).

| n | file | classes | moduli | 2-hit classes | sha256 (16) |
|---|---|---|---|---|---|
| 53 | `irdcs_n53_t2_6c67aa0e22.json` | 15 | 9..26 | (20,21), (16,26) | `325a2f54f7a37b48` |
| 55 | `irdcs_n55_t2_716fcde9dc.json` | 16 | 9..28 | (20,27), (10,28) | `2e0bf7a0c446a4b5` |
| 57 | `irdcs_n57_t2_86ac4cd761.json` | 16 | 7..29 | (19,25), (13,29) | `d2adb9a058c9fd0f` |
| 58 | `irdcs_n58_t2_8282f5fff8.json` | 17 | 9..30 | (13,26), (16,30) | `2365d1ec2f2b4058` |
| 60 | `irdcs_n60_t2_2906b2b371.json` | 17 | 8..35 | (20,28), (9,35) | `c34e681ef8fabfaa` |
| 61 | `irdcs_n61_t2_84a04b1253.json` | 16 | 8..32 | (19,26), (14,32) | `f4a69b9e08e42fc0` |
| 65 | `irdcs_n65_t2_b9969ef766.json` | 18 | 9..41 | (24,40), (5,41) | `bccc028acd0cd7cb` |
| 66 | `irdcs_n66_t2_e1139225a4.json` | 18 | 9..31 | (23,27), (17,31) | `8ca14d0ab74a0785` |
| 68 | `irdcs_n68_t2_a44a729e27.json` | 17 | 9..39 | (23,36), (8,39) | `733c0636deed767f` |
| 68 | `irdcs_n68_t2_efb2b51e05.json` | 17 | 9..51 | (23,24), (8,51) | `1aa4a67d65153969` |
| 69 | `irdcs_n69_t2_afb65f6c0f.json` | 19 | 8..48 | (7,44), (19,48) | `b9415238e81de3e1` |
| 72 | `irdcs_n72_t2_dffae331b7.json` | 18 | 9..40 | (10,39), (25,40) | `449e65179dcabd21` |
| 77 | `irdcs_n77_t2_a1891bc466.json` | 20 | 11..38 | (25,33), (19,38) | `71909040d4902a41` |
| 79 | `irdcs_n79_t2_8cec55fb2f.json` | 19 | 10..34 | (26,29), (24,32) | `1da9a32503e1baa2` |
| 81 | `irdcs_n81_t2_9c8f235d95.json` | 21 | 10..67 | (12,45), (13,67) | `ee43e921cfed462a` |
| 82 | `irdcs_n82_t2_1f29961ea2.json` | 21 | 9..54 | (13,43), (19,54) | `743ceb9cfe570085` |
| 84 | `irdcs_n84_t2_49c15cddf7.json` | 21 | 9..58 | (24,33), (16,58) | `90ea9b2fa4d6fcf0` |
| 85 | `irdcs_n85_t2_0ff9d8dc92.json` | 21 | 9..54 | (14,43), (20,54) | `273556938f91b56c` |
| 85 | `irdcs_n85_t2_ae988f82ae.json` | 22 | 10..64 | (32,35), (13,64) | `4462fec04df80128` |
| 86 | `irdcs_n86_t2_443bdd76f7.json` | 20 | 10..68 | (30,32), (12,68) | `422bf2116f85279c` |
| 86 | `irdcs_n86_t2_7c386b37b1.json` | 20 | 10..40 | (17,36), (31,40) | `95cc32e75e4afcf1` |
| 86 | `irdcs_n86_t2_b36b221cf7.json` | 24 | 13..43 | (25,40), (15,43) | `569517540113a25f` |
| 87 | `irdcs_n87_t2_db6f64b3a3.json` | 20 | 10..80 | (26,32), (2,80) | `dbf757ecd66baadb` |
| 88 | `irdcs_n88_t2_11f508f704.json` | 20 | 10..80 | (26,32), (2,80) | `dc344c8a76bc0c8e` |
| 88 | `irdcs_n88_t2_a2593fc400.json` | 24 | 13..43 | (27,40), (17,43) | `122c61e311101cfb` |
| 88 | `irdcs_n88_t2_a2de83c6c2.json` | 20 | 10..68 | (26,32), (8,68) | `fd6dd29f63328bd5` |
| 89 | `irdcs_n89_t2_45486bf89d.json` | 22 | 10..73 | (25,35), (10,73) | `f91073117c7ec856` |
| 90 | `irdcs_n90_t2_0264540670.json` | 22 | 10..73 | (26,35), (11,73) | `cbb80c35449ce651` |
| 90 | `irdcs_n90_t2_488276360e.json` | 22 | 11..41 | (28,34), (26,41) | `1e871a12270dd53c` |
| 91 | `irdcs_n91_t2_974bc8c17c.json` | 20 | 6..42 | (35,37), (21,42) | `218f49994fe5198e` |
| 94 | `irdcs_n94_t2_450f41ce0c.json` | 24 | 12..49 | (17,46), (27,49) | `13a74cd9e00efa49` |
| 97 | `irdcs_n97_t2_f0798a0f67.json` | 24 | 12..49 | (19,46), (29,49) | `a688fa1d517203ee` |
| 100 | `irdcs_n100_t2_07e5b2728a.json` | 24 | 9..62 | (5,59), (29,62) | `efc9053d66505757` |
| 101 | `irdcs_n101_t2_64e4f565e7.json` | 23 | 11..62 | (26,39), (23,62) | `a0d8b8a348e5e389` |
| 106 | `irdcs_n106_t2_be722b98b5.json` | 22 | 6..58 | (31,50), (19,58) | `5be1078cb0085696` |
| 107 | `irdcs_n107_t2_663c66bcce.json` | 22 | 6..56 | (38,50), (18,56) | `64bf1fa4c455e0f3` |

Files with exactly **three** 2-hit classes (same checks):

| n | file | classes | moduli | 2-hit classes | sha256 (16) |
|---|---|---|---|---|---|
| 54 | `irdcs_n54_t3_6c947239f8.json` | 15 | 6..27 | (13,21), (11,26), (16,27) | `93e23bdcb77bf95d` |
| 55 | `irdcs_n55_t3_9bc8317190.json` | 15 | 6..27 | (14,21), (12,26), (17,27) | `e477c3203330e98a` |
| 56 | `irdcs_n56_t3_4483119070.json` | 15 | 6..32 | (19,20), (15,22), (13,32) | `8421eb047a16a420` |

The n = 58 cover is the one printed in `research/P04_PROOF_ATTEMPT_2.md` §1.1. The n = 54, 56 (t = 3) and
n = 60, 65, 66 (t = 2) covers are those of `research/P04_CONSTRUCTION_NOTES.md` §11.3. The n = 55 (t = 3) file is
the n = 54 cover extended by one point on the left (every class shifted by 1; the modulus-6 class also takes the new
point). All were saved as JSON in commit `4ef1deb`.
