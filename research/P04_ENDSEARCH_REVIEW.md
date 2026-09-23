# Adversarial review of `src/p04/endsearch.c` and `src/p04/run_frontier.py`

Date: 2026-09-23. Reviewer: an independent review agent. I did not change the reviewed code.
Scope:

* `src/p04/endsearch.c` at commit `8d0cc71` (sha256 `15f6949f…`).
* The older versions that produced logged evidence:
  * `b2de2e9` (sha256 `3787f7dd…`) wrote `results/P04/sweeps/endsearch_H3_count_71_160.txt.snapshot` (n = 71..96). The output line has only `sym=` and `x=` fields, and only this version printed that format.
  * `f8aa2ea` (sha256 `ece245b9…`) wrote the frontier records for n = 17 and n = 60..62. They used `-s`.
* `src/p04/run_frontier.py` (the frontier record for n = 97).

Claims under review:

* (A) With no `-s/-S/-x/-m/-t` option, endsearch shows that no H = 3 cover exists for any n <= 96.
* (B) `run_frontier.py` (`-p k/K -d D`, UNSAT only if every part is UNSAT) is sound for n >= 97.

## Verdict

**(A) I trust it as computational evidence.** A line-by-line review found no soundness bug in the search. The following agree exactly:

* a definition-level enumerator written for this review;
* `data/p04/bruteforce_counts.json`;
* the independent DLX solver `src/p04/dlx` (node counts equal endsearch's minus 1, because dlx does not count the root);
* a Python transcription of endsearch's search specification, which reproduces the exact search tree (node counts) up to n = 66.

I re-ran the logged n = 71..82 with the `b2de2e9` build and with the current `-DW=2` build. Status, count and node count matched the log exactly at every n. The `b2de2e9` build and the current build also give identical output for H = 3, n = 1..70 and for H = 2, n = 3..30. The orchestrator reports that `dlx --engine dlx` matches endsearch's node count (minus 1) at every n = 71..95.

**(B) The split mode is sound.** The K parts partition the nodes at depth >= D:

* Every node at depth >= D is explored by exactly one part.
* Nodes above depth D are explored by every part.
* Covers found above depth D are counted only by part 0.

This holds when solutions lie above depth D and when `-S` cuts branches before depth D. Tests confirm it through a node-count identity and per-part replica checks.

`run_frontier.py` records UNSAT only if every part exits with code 0 and prints `status=UNSAT`. A crash, a kill, a missing or garbled status line, or UNKNOWN is recorded as UNKNOWN. A certificate is checked by both verifiers before SAT is recorded; if either rejects it, the record is ERROR. The binary `src/p04/endsearch_w2` that produced the n = 97 record is byte-identical to a fresh build of the current source.

Findings: 2 minor input-validation bugs in endsearch (F1, F2), 2 hardening gaps in `run_frontier.py` (F3, F4) and some notes (F5–F9). **None can turn a satisfiable n into a recorded UNSAT** in the way claims (A) and (B) were produced.

Remaining risks:

* No checkable proof certificate exists (for example DRAT). Soundness rests on the code and on agreement between independent programs.
* I reproduced only n <= 82 of the logged range myself. n = 83..96 rest on the log plus the reported DLX agreement.
* For n = 97 the unsplit node count is not independently confirmed (see "Provenance").

## 1. Line-by-line review (current source; the default-mode path is the same in `b2de2e9`)

| item | lines | finding |
|---|---|---|
| Class generation | 214–224 | Loops are `m = 2..n` and `a = 1..m`. A class is kept iff `a + (H-1)m <= n`. For `a <= n` this holds iff `\|S(a,m)\| >= H`. `a` = least element in [1,n] gives a bijection with the residue classes that meet [1,n]. m > n gives at most 1 hit, so it is never useful for H >= 2. m = 1 is excluded (see F8). Classes with the same modulus are separate rows, so the distinct-moduli rule is exact. `cls_short` = `(n-a)/m + 1` = number of hits. |
| Bitsets | 59–98, 208 | Point x is bit x (bit 0 unused), word `x>>6`. The `used` bitset is indexed by m <= n. The guard `hi >= 64*W` rejects n = 128 for W = 2 and n = 256 for W = 4, and `MAXN` = 256. Array sizes: at most about n²/4 < 32768 classes. `pt_cls[x]` holds `ncls+1` entries. `chosen` holds at most n/H entries. |
| MRV early exit | 120–129 | The inner loop stops once `c == best_c >= 1`, so a count of 0 is always seen. A truncated count equals `best_c`, so it never wins `c < best_c`. The chosen point is therefore the first point in scan order with the true minimum count. `best_x == -1` cannot happen while `ncovered < n`, because `ncovered` is exact: every added class is disjoint from `covered`. |
| Completeness and uniqueness | 131–152 | Every cover that extends a node has exactly one class through the branch point x. That class is usable (unused modulus, disjoint from `covered`). The branches fix different classes for x, so they are disjoint. Each cover is found exactly once. |
| `usable()` | 100–103 | Checks the cap (`-t`), then the unused modulus, then disjointness. Correct. |
| Backtracking | 134–150 | `covered` is copied (`cov2`). The `used` bit is cleared, which is correct because it was 0 before (`usable`). `nshort`, `mod_of_1`, `mod_of_n` and `nchosen` are restored, including on the `-S` `continue` path. Per-n state is reset on line 236. |
| `-p k/K -d D` | 108–111, 115 | A node at depth D is numbered before it is counted, and only part `id % K == k` expands it. The traversal above depth D depends only on (covered, used, nshort, mod_of_1, mod_of_n) and is the same in every part. Two things can make parts diverge: stopping after `found` in existence mode (which only happens when the answer is SAT anyway) and the `-N` abort (which gives UNKNOWN). Covers above depth D are counted only by part 0, and covers at depth D by the part that owns them. `-S` cuts happen before the recursion, the same way in all parts, so a cut subtree never takes a number. If D is deeper than the tree, every part searches everything: sound, but no speed-up. With D = 0, part 0 does all the work. Multi-n runs need the per-n reset of `split_counter`; it is present and tested. |
| Node limit | 113, 240–241 | `aborted` always gives UNKNOWN, in both modes. UNSAT is printed only when `!aborted && !found`. |
| Count mode | 114–118, 151 | Without `-c` the search stops after the first cover; with `-c` it continues. Nothing is counted twice (checked against the references for H = 2, n <= 28, and split sums). |
| `-S` (lazy reflection) | 134–139 | A branch is cut only when the classes of 1 and n are both fixed and mod(1) > mod(n). Every cover that extends a cut node has mod(1) > mod(n). The reflection x → n+1−x maps covers to covers with the same moduli and hit counts, and swaps mod(1) and mod(n). So every cover or its mirror image survives. When one class covers both 1 and n, the two moduli are equal and nothing is cut. |
| `-s` (root reflection) | 157–187 | Sound for existence: the kn loop keeps mod(kn) >= mod(k1), and moduli are distinct unless kn is k1. Not used by claims (A) or (B). |
| UB and warnings | – | Clean under ASan and UBSan in 18 run configurations (W = 2 and W = 4, all options, n = 127 and n = 255 under `-N`). `gcc -Wall -Wextra` gives no warnings; `-Wconversion` gives only 2 harmless sign-conversion warnings. `clang --analyze` reports nothing. |

## 2. Provenance of the evidence

* **Log n = 71..96:** written by the `b2de2e9` source with W = 4 and `-c`. A `b2de2e9` build and the current `-DW=2` build both reproduce n = 71..82 exactly (status, count and node count; `--slow` in the test). The two builds give identical output for H = 3, n = 1..70 and for H = 2, n = 3..30.
* **Binaries:**
  * `src/p04/endsearch_w2` (and `endsearch.t1bin`, which is the same file) is byte-identical to `gcc -O3 -march=native -DW=2 -o … src/p04/endsearch.c` built from the current source. The n = 97 record (source sha `15f6949f`) therefore came from the reviewed code.
  * `src/p04/endsearch` (W = 4) is byte-identical to a build of `f8aa2ea`, the version behind the older frontier records.
* **Frontier n = 97** (`frontier.jsonl` and the ledger): 3 parts, D = 4, no symmetry option, all parts UNSAT with exit code 0, `nodes_total` = 114,192,587.
  * The replica counts 5,233 nodes above depth 4. Unsplit tree = total − (K−1) × (nodes above depth D), so the unsplit tree would have 114,182,121 nodes.
  * That is 1.27× the n = 96 tree (90,219,478 nodes). Neighbouring steps grow by 1.26–1.34×, so the figure fits.
  * I did not confirm it: an unsplit run would take about 10 CPU minutes.
  * The frontier configuration itself (W = 2, `-p k/3 -d 4`) was checked exactly on n = 80..84: node identity holds and all parts are UNSAT (`--slow`).
* **Older frontier records** n = 17 and n = 60..62 (`f8aa2ea`, `--sym` meant `-s` then): the `-s` + `-p` combination is sound (section 1). n = 60..62 is covered by (A) anyway.

## 3. Tests: `tests/p04/test_endsearch.py`

Plain python3. Every solver run is sequential. The script builds its own binaries in a temporary directory and writes nothing into the repository.

```
python3 tests/p04/test_endsearch.py            # default suite: 4,233 checks, ~2.5 min single core (loaded box)
python3 tests/p04/test_endsearch.py --quick    # ~2,800 checks, ~30-40 s (used for the mutants)
python3 tests/p04/test_endsearch.py --slow --only log,production_split   # logged n=71..80; frontier config n=80..84
python3 tests/p04/test_endsearch.py --src X.c  # test another source file
python3 tests/p04/test_endsearch.py --mutation [--mutants a,b,...]       # build the mutants, check each is killed
```

Groups:

* **guards** – n limits for W = 2 and W = 4, rejected option combinations, and scan orders that are permutations.
* **counts**
  * H = 2, n = 3..28 and H = 3, n = 3..61, compared with `bruteforce_counts.json` (W = 4 and W = 2 builds).
  * Compared with this file's own enumerator (definition only, smallest-uncovered-point branching): H = 2, n <= 22 and H = 3, n <= 38.
  * The first certificate must be one of the enumerated covers.
  * n = 29, 30: all `-o` orders and both builds agree.
* **replica** – exact node counts from the transcribed search specification:
  * H = 3, n = 1..66, which crosses the 64-bit word boundary;
  * `-o 1..3` up to n = 46;
  * H = 2 count mode up to n = 24;
  * H = 2 existence mode up to n = 32: same status, node count and first certificate;
  * `-N` gives UNKNOWN.
* **restricted** – `-m 3`, `-m 4`, `-x` and `-t T -L L`: counts compared with the enumerator and node counts compared with the replica.
* **split**
  * H = 2, n = 20..30 with (K, D) ∈ {(2,1), (2,2), (3,2), (3,3), (4,3), (5,4), (7,5), (3,0), (3,60), (2,6)}. Part counts sum to the unsplit count, and Σ part nodes = unsplit nodes + (K−1) × (nodes above depth D). Per-part count and node count match the replica. In existence mode some part is SAT and every certificate is valid.
  * Small n, including UNSAT n and covers above depth D.
  * H = 3, n = 50..66: every part UNSAT, and the node identity holds.
  * Multi-n runs (`-p` with an n range): identical to single-n runs, in existence, `-S` and count modes.
  * `-s` and `-S` combined with `-p`.
* **symmetry**
  * `-S` and `-s`, H = 2: SAT for exactly n = 11 and n = 17..45. Every certificate is accepted by `verifiers/p04_verify.py --min-hits 2` and has mod(1) <= mod(n).
  * H = 3: n = 1..60 all UNSAT.
  * Restricted instances (`-m`, `-t`): SAT iff the enumerator finds a cover.
  * `-S` node counts match the replica.
  * **Count-mode test builds.** Only two changes are made: the refusal `-S`/`-s is not valid with -c` is removed, and for `-s` the two root early exits are allowed to continue in count mode. These builds must count exactly the covers with mod(1) <= mod(n), which equals (#covers + #covers with 1 and n in one class)/2. For H = 2, covers with 1 and n in one class first appear at n = 22 (2 at n = 22, 4 at n = 23, 10 at n = 25), so this test runs up to n = 23 or 24.
* **w2w4** – identical output from the W = 2 and W = 4 builds for H = 3, n = 56..70 (count mode), and for H = 2, n = 40..127 in existence mode under `-N`. The runs at n = 127, 200 and 255 finish with UNKNOWN or UNSAT, never crash.
* **sanitize** – 18 run configurations under ASan and UBSan (`-fno-sanitize-recover`). Any sanitizer report or nonzero exit code fails the test.
* **dlx** – H = 3, n = 30..68 and H = 2, n = 3..30: endsearch nodes = dlx nodes + 1, and counts are equal.
* **frontier** – `run_frontier.main()` driven with fake part binaries and temporary OUT, LEDGER and CAND paths:

  | fake part behaviour | recorded status |
  |---|---|
  | all parts UNSAT | UNSAT |
  | SIGSEGV after printing an UNSAT line | UNKNOWN |
  | SIGKILL | UNKNOWN |
  | prints nothing | UNKNOWN |
  | exit code 1 after UNSAT | UNKNOWN |
  | status UNKNOWN | UNKNOWN |
  | output on stderr only | UNKNOWN |
  | garbled status line | UNKNOWN |
  | invalid certificate | ERROR |
  | valid certificate | SAT, with both verifier verdicts recorded |
  | status line with the wrong n | UNSAT (a WARN; see F4) |

Results on the current source:

* Default suite: 4,233 checks, 0 failures, 2 WARN (F3, F4).
* `--slow` groups: 0 failures (reproduced n = 71..80 and the frontier configuration on n = 80..84).

## 4. Mutation testing (mutant sources in `/tmp/p04_es_review/mut_*.c`)

Each mutant is one text replacement, listed in `MUTANTS` in the test file. Each was run with `--quick --fail-fast --no-frontier --no-dlx`. **23 of 23 were killed.**

| mutant | change | first killing check |
|---|---|---|
| cand_strict | `a+(H-1)m >= n` is rejected | H=2 n=11 count 0 vs 2 (json) |
| cand_a_lt_m | `a < m` | H=2 n=11 count |
| cand_extra_short | adds (H−1)-hit classes | H=2 count run times out (count blows up) |
| mrv_skip_last | MRV scan skips the last point | REPLICA H=3 n=36 nodes |
| mrv_skip_first | MRV scan skips point 1 | REPLICA H=3 n=44 nodes |
| mrv_zero_continue | `c == 0` → continue | REPLICA nodes (sound but slower) |
| mrv_tie_last | `<=` tie-break | REPLICA nodes (sound, different tree) |
| no_restore_used | `used` bit not cleared | H=2 n=11 count |
| no_restore_nshort | `nshort` not restored | `-t 1 -L 3` nodes vs replica |
| no_restore_mod1 | `mod_of_1` not restored | REPLICA `-S` (also caught by the `-S -c` count at n = 23, 24) |
| lazy_ge | `-S` cut with `>=` | REPLICA `-S` (also caught by the `-S -c` count at n = 22, 23) |
| lazy_lt | cut reversed | certificate with mod(1) > mod(n) |
| split_shallow_all | covers above depth D counted by every part | split sum (D = 60) |
| split_count_kept_only | only kept nodes numbered | split sum (K = 2, D = 1) |
| split_after_leaf | numbering skipped near leaves | split node identity |
| count_stop_early | `-c` stops at the first cover | H=2 n=11 count 1 vs 2 |
| bit_index | `bs_get` uses `x & 31` | REPLICA nodes |
| guard_off_by_one | `hi > 64*W` | W=2 accepts n = 128 |
| ncovered_wrong | wrong covered-point counter | H=2 n=19 count |
| disjoint_word0_only | disjointness checked on word 0 only | invalid H=2 n=64 certificate |
| usable_ignores_used | moduli > 20 reusable | false SAT for H=3 n=70 |
| sym_root_lt | `-s` requires mod(n) >= mod(1)+2 | `-s -c` count at n = 19 |
| split_reset_missing | `split_counter` not reset per n | multi-n run differs from single-n run |

`sym_root_lt` **survived the first version of the suite**, because every existence check for `-s` still answered SAT. I added the `-s` count-mode test build, which now kills it. `no_restore_mod1` and `lazy_ge` were first killed only by the replica; to kill them by counting as well, the `-S` count test in `--quick` now runs to n = 23. The mutants `mrv_zero_continue`, `mrv_tie_last` and `lazy_lt` are sound (they still find a cover whenever one exists). Only the tree-level specification checks can kill them.

## 5. Findings

**F1 (low; endsearch; does not affect the claims). A negative `-d` double-counts in count mode.** No node has depth −1, so with `-p k/K -d -1 -c` every part searches the whole tree and counts every cover; the part counts sum to K × count. In existence mode each part searches everything, which is only redundant. `run_frontier.py` passes `-d 4`.
Failing check: `endsearch -H 2 -c -p 0/2 -d -1 20` and `-p 1/2 -d -1 20` both print `count=14`, while the unsplit run prints `count=14`.
Patch:

```c
else if (!strcmp(argv[i], "-d")) { split_depth = atoi(argv[++i]); if (split_depth < 0) { fprintf(stderr, "bad -d\n"); return 2; } }
```

**F2 (low; endsearch; does not affect the claims). An option at the end of argv crashes.** For example `endsearch 20 -H` or `endsearch … -d` segfaults: the code does `atoi(argv[++i])` on NULL. `run_frontier.py` treats this as ERROR and records UNKNOWN. Patch: every option that takes a value checks `i + 1 < argc` first, for example with `#define NEXT() (i + 1 < argc ? argv[++i] : (fprintf(stderr, "missing value\n"), exit(2), ""))`.

**F3 (low; hardening; `run_frontier.py`). The binary is identified by mtime only.** The binary is rebuilt only if it is older than `endsearch.c`, and only the source sha256 is recorded. A stale or foreign binary that is newer than the source would be used without notice. It was not the case for n = 97: I checked byte-identity by hand. Patch: after the (re)build, record `hashlib.sha256(open(BIN, 'rb').read()).hexdigest()` in `params`. Better still, always build into a fresh temporary path at start-up and run that file.

**F4 (low; hardening; `run_frontier.py`). The echoed fields are not checked.** The driver does not compare the echoed `n=`, `H=`, `part=` and `depth=` fields with the command it ran. A part that printed `status=UNSAT` for the wrong n would count (the test shows this as a WARN). Patch, in `run_n`:

```python
f = dict(t.split("=", 1) for t in line.split() if "=" in t)
if (f.get("n"), f.get("H"), f.get("part"), f.get("depth")) != (str(n), str(H), f"{k}/{K}", str(D)):
    st = "ERROR"
```

(The `k` of each part has to be kept next to its `cmd`.)

**F5 (info).** `run_frontier.py` sets no timeout. A hung part blocks the sweep forever. This cannot produce UNSAT.

**F6 (info).** With `-s` the root branches on the classes of 1 and n and starts `search` at depth 1 or 2. So `-p` with D <= 1 under `-s` gives no split (every part searches everything). It is sound but useless. It is not used by the claims.

**F7 (info).** A node limit (`-N`) is counted per part and excludes skipped nodes. That only matters for UNKNOWN runs.

**F8 (info; definitions).** endsearch, both verifiers, dlx and CP-SAT all require m >= 2. The formal condition in the dossier (`research/P04_SOURCE_DOSSIER.md`) literally reads `1 <= m_1 < …`. Taken literally, x ≡ 0 (mod 1) alone would be a 3-hit cover for every n >= 3. The intended definition (Myerson–Poon–Simpson) has moduli > 1, so the wording should read `2 <= m_1`.

**F9 (info).** When a part hits `-N` after finding a cover, it prints status UNKNOWN together with a CERT. `run_frontier.py` then records SAT after verification. That is correct.

No false-UNSAT path, no undefined behaviour in the reviewed configurations, and no counting error was found.

## 6. Commands used (all single-core, `nice -n 19`)

```
gcc -O2 -Wall -Wextra src/p04/endsearch.c ; clang --analyze src/p04/endsearch.c
gcc -O3 -march=native -DW=2 -o /tmp/p04_es_review/cur_w2 src/p04/endsearch.c && cmp /tmp/p04_es_review/cur_w2 src/p04/endsearch_w2
git show b2de2e9:src/p04/endsearch.c > /tmp/p04_es_review/es_b2de2e9.c ; gcc -O3 -march=native -o es_b2 es_b2de2e9.c
es_b2 -H 3 -c 71 82 ; cur_w2 -H 3 -c 71 82          # both equal the log snapshot at every n
python3 tests/p04/test_endsearch.py                  # 0 failures, 2 WARN
python3 tests/p04/test_endsearch.py --slow --only log,production_split   # 0 failures
python3 tests/p04/test_endsearch.py --mutation --mutants <batch>          # 23/23 killed (3 batches)
```
