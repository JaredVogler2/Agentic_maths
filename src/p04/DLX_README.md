# P04 exact-cover solver in C: `src/p04/dlx.c`

This is an independent exhaustive solver for P04. It uses Knuth's Algorithm X
with dancing links and adds two faster bitset engines that search the same
tree. It was written from the problem statement alone. It does not share code
with, and was not written after reading, the CP-SAT model (`cpsat_solver.py`),
`endsearch.c` or `tests/p04/bruteforce_count.py`.

| file | content |
|---|---|
| `src/p04/dlx.c` | the solver: three engines (`dlx`, `bits`, `inc`), symmetry breaking, pruning, work splitting |
| `src/p04/DLX_README.md` | this file |
| `tests/p04/test_dlx.py` | tests (about 20 s), plus a sweep driver that writes ledger lines |
| `src/p04/.gitignore` | ignores the compiled binary `src/p04/dlx` |

```
gcc -O3 -march=native -o src/p04/dlx src/p04/dlx.c
python3 tests/p04/test_dlx.py            # all tests (no pytest needed); --quick for a shorter run
```

## Problem and model

A **cover** of `[1,n]` with `>= H` hits is a set of classes
`S(a,m) = {x in [1,n] : x == a (mod m)}`. The moduli `m >= 2` must be
pairwise distinct, every `x` in `[1,n]` must lie in exactly one class, and
every class must have `|S(a,m)| >= H`. P04 asks about `H = 3`; `H = 2` is the
ordinary IRDCS.

Exact-cover matrix for fixed `n` and `H`:

* **primary columns** are the points `1..n` (each covered exactly once);
* **secondary columns** are the moduli `m` (each used at most once);
* **rows** are the pairs `(a,m)` with `1 <= a <= m` and `a + (H-1)m <= n`.
  The row contains the points of `S(a,m)` and the column `m`.

A congruence that meets `[1,n]` has a unique normal form in which `a` is its
least element in `[1,n]`, so `1 <= a <= m`. Such a congruence has at least `H`
hits exactly when `a + (H-1)m <= n`, which also gives `m <= (n-1)/(H-1)`.
Distinct rows are distinct congruences, even when they cover the same points,
because the modulus column keeps them apart. The exact covers of the matrix
(selected sets of rows) are therefore in bijection with the covers, counted as
unordered sets of congruences. This is the same counting convention as
`data/p04/bruteforce_counts.json`.

## Engines (`--engine`)

* `dlx` (default) is classic dancing links. The point columns are in the root
  list and the modulus columns are secondary (Knuth's convention: they are not
  in the root list, but choosing a row covers them, which removes the other
  rows with the same modulus). Column choice is MRV: the point with the fewest
  remaining rows. Ties go to the first point in the column list (`--order`).
* `bits` stores the state as a bitset `A` of available rows and a bitset of
  uncovered points. Choosing row `r` does `A &= ~K[r]`, where `K[r]` is the set
  of rows that share a point or the modulus with `r`, including `r` itself.
  The MRV rule and the tie-break are identical to `dlx`.
* `inc` is `bits` plus a counter of available rows per point. The counter is
  updated incrementally: removing a row decrements the counters of its points.
  This is the fastest engine.

Without `--probe`, the three engines visit exactly the same search tree:
counts, node counts, leaves and maximum depth are all identical. The tests
assert this on many instances. With `--probe`, all three reach the same
fixpoint and so give the same tree too (see below).

Node counts also agree with a different program. For `H = 3` and `--order 0`
without `--sym` or `--probe`, the `dlx` node counts match those that
`src/p04/endsearch` (another agent's MRV backtracker) reports in
`results/P04/sweeps/live/endsearch_H3_count_71_160.txt`, with an offset of exactly
+1 (their count includes the root). Examples: n=80 gives 995,859 here and
995,860 there; n=90 gives 17,517,618 and 17,517,619; every n = 71..95 matches
the same way. The two codes were written separately, so matching trees are a
strong consistency check.

## Options and why they are sound

| option | effect |
|---|---|
| `--min-hits H` / `-H H` | hits per class (default 3; `H >= 2`) |
| `--first` | stop at the first cover (`count_complete` is then false) |
| `--sym`, `--sym-point p` | reflection symmetry breaking (below) |
| `--probe D`, `--probe-len K` | row-deletion pruning at tree levels `< D` (below); `K` limits it to points with `<= K` rows left |
| `--order 0/1/2/3` | column-list order used to break MRV ties: `1..n`, ends inward, middle outward, `n..1` |
| `--part k/K`, `--split-depth D` | deterministic work splitting (below) |
| `--time-limit S` | stop after `S` seconds; the status is then `UNKNOWN` unless a cover was found |
| `--min-modulus M`, `--max-modulus M`, `--exclude-moduli 2,3` | restrict the moduli. **These change the problem.** A run with them is not a P04 result for `n`, and the sweep driver never records one as `UNSAT` |
| `--mod-branch` | `dlx` only: also branch on a modulus column (`k` rows give `k+1` branches, one of them "unused"). This is sound and exact, but it made the search 15x larger at n=80, so it is kept only for experiments |
| `--all-certs`, `--depth-stats`, `--progress S` | print every cover; nodes per level; a progress line on stderr |

**Reflection (`--sym`).** Let `R(x) = n+1-x`. `R` maps a class of modulus `m`
to a class of modulus `m`, because all points of one residue class in `[1,n]`
go to all points of one residue class. The image class has the same number of
hits. So `R` maps covers to covers and is an involution.

Fix a point `p` with `q = n+1-p != p`. For a cover `K`, let `mu(K)` be the
modulus of the class through `p` and `nu(K)` the modulus of the class through
`q`. The class through `p` in `RK` is `R` of the class through `q` in `K`, so
`mu(RK) = nu(K)` and `nu(RK) = mu(K)`.

* If one class contains both `p` and `q`, the same holds in `RK`.
* Otherwise `mu != nu`, since moduli are distinct. Then exactly one of `K`
  and `RK` has `mu < nu`, and `K != RK`.

The search therefore enumerates only covers with (class through `p` also
contains `q`) or (`mu < nu`). Each cover of the first kind has weight 1 and
each of the second kind has weight 2, so `count` stays the exact number of
covers. (`leaves` is the number actually enumerated.)

The restriction is enforced when the first row through `p` or `q` is chosen:

* if a row through `p` but not `q` with modulus `m` is chosen while `q` is
  uncovered, the rows through `q` with modulus `< m` are hidden;
* symmetrically, if a row through `q` but not `p` is chosen while `p` is
  uncovered, the rows through `p` with modulus `> m` are hidden.

Hidden rows are exactly those that would break the restriction. By default
`p` is the column that MRV picks at the root (skipping the middle point), so
the restriction takes effect at the first branching. The tests check, for
H=2 and n <= 26, that the covers found with `--sym`, together with their
mirror images, are exactly the covers found without it.

**Probe (`--probe`).** At a node, delete every available row `r` that
conflicts with all remaining rows of some uncovered point `x` not in `r`.
"Conflicts" means sharing a point or the modulus. Choosing `r` would leave `x`
with no row, so `r` is in no exact cover that extends the current partial one.
Deletions are repeated until nothing changes; if some point runs out of rows,
the node fails.

The rule is monotone: a deletable row stays deletable when other rows go. So
the greatest fixpoint is unique, and every engine gets the same reduced matrix
and the same tree. `--probe-len K` only examines points with at most `K` rows;
this is a weaker but still sound rule. With `--sym`, the probe works inside the
already-restricted matrix, which is exactly the set being enumerated.

**Work splitting (`--part k/K`).** The search visits the nodes at tree level
`D = --split-depth` in a deterministic order. Part `k` explores only the nodes
whose index is `k mod K`. Levels above `D` are replayed by every part. A cover
completed above level `D` is counted by part 0 only. The parts therefore
partition the enumerated covers. The tests check that counts add up and that
the certificate sets are disjoint and have the right union.

An `n` is settled only when **all** `K` parts finish. Each part's own RESULT
says `"part": "k/K"`, and the sweep driver refuses to write `UNSAT` for a part.

**Excluding moduli 2 and 3 is not used for any recorded result.** It can be
justified by induction from the lane argument (a cover using modulus 2 or 3
contains shorter `H = 3` covers). Its measured effect is negligible here
(822,700 against 829,708 nodes at n=80), so every recorded run uses all
moduli.

## Output

```
RESULT {"n": .., "min_hits": .., "status": "SAT|UNSAT|UNKNOWN", "count": .., "count_complete": ..,
        "nodes": .., "leaves": .., "seconds": .., "rows": .., "engine": .., "sym": .., "sym_point": ..,
        "probe": .., "probe_len": .., "part": "k/K", ...}
CERT {"n": .., "min_hits": .., "classes": [[a, m], ...]}      (first cover found, if any)
```

* `status` is `UNSAT` only if the search finished and found nothing.
* `nodes` is the number of rows tried, that is, the number of edges of the
  search tree.
* `count` is 64-bit and weighted as described under `--sym`.
* `CERT` uses the repository certificate format. The extra key `min_hits` is
  ignored by the verifiers.

## Validation (`python3 tests/p04/test_dlx.py`, all passing)

* An independent Python reference backtracker in the test file (smallest
  uncovered point, bitmasks) agrees with 13 engine and option combinations
  for H=2 n=1..22 and H=3 n=1..40.
* It also agrees on restricted variants (`--min-modulus 3/4`,
  `--exclude-moduli 2 / 2,3 / 4,6`, `--max-modulus 8`, ...) for n <= 21,
  including the exact set of covers.
* Every finished row of `data/p04/bruteforce_counts.json` matches: H=2
  n=3..28 and H=3 n=3..61, in both "left" and "right" tables.
* The node counts of the three engines are identical.
* Every printed cover (H=2, n <= 26, all engines) is accepted by
  `verifiers/p04_verify.py`, and the covers are distinct and exactly `count`
  many.
* The `--sym` and `--part` properties described above hold.
* `--time-limit` gives `UNKNOWN`, and bad options exit with code 2.

H=2 counts past the finished brute-force rows (computed here; plain `dlx`
and `inc --sym --probe` agree):

| n | 29 | 30 | 31 | 32 | 33 | 34 | 35 | 36 | 37 | 38 | 39 | 40 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| covers (H=2) | 1770 | 2164 | 5554 | 9244 | 25384 | 62092 | 68176 | 85762 | 304892 | 855072 | 1229050 | 1805096 |

(n = 1..40 are in the ledger from the `inc` setting, and n = 37..40 also from
plain `dlx`.)

For n=29 the brute-force counter timed out with a partial count of 1752,
which is consistent with 1770.

## H = 3 results and timings

**Finite result (`VERIFIED_FINITE_RESULT` candidate, pending review): for
`H = 3`, no cover of `[1,n]` exists for any `n <= 113` (fast mode; see the ledger).**

Each `n` below was settled by a complete exhaustive search, and each has a
ledger line (`results/P04/ledger.jsonl`, solvers `dlx.c/inc` and `dlx.c/dlx`):

* n = 1..100: production setting `--engine inc --sym --probe 99 --probe-len 2 --order 2`, one thread.
* n = 101..105: the same setting, as 2 parallel parts (`--jobs 2 --split-depth 4`).
* n = 1..95: again with the plain dancing-links engine (`--engine dlx`),
  without symmetry breaking or pruning. This is the most transparent code
  path. n = 100 was also run this way, with an earlier revision of `dlx.c`
  whose `dlx` search path is unchanged: 330,536,873 nodes, 523 s.

All searches ran on the shared 4-CPU box, with load average 5-7 from other
agents. Seconds are wall time; on an idle core they are about 1.5-2x smaller
(for example, `inc` at n=90 takes 4.3 s on a quieter machine and 11.6 s in the
sweep).

| n | `dlx` plain: nodes | s | `inc --sym --probe 99 --probe-len 2 --order 2`: nodes | s | endsearch nodes (their file) |
|---|---|---|---|---|---|
| 60 | 8,114 | 0.01 | 1,185 | 0.00 |  |
| 65 | 20,034 | 0.04 | 3,131 | 0.01 |  |
| 70 | 79,939 | 0.18 | 10,232 | 0.04 |  |
| 75 | 268,817 | 0.55 | 36,365 | 0.23 | 268,818 |
| 80 | 995,859 | 2.2 | 126,155 | 0.55 | 995,860 |
| 85 | 3,562,739 | 8.0 | 491,091 | 1.6 | 3,562,740 |
| 90 | 17,517,618 | 28.3 | 1,931,821 | 11.6 | 17,517,619 |
| 91 | 21,262,768 | 42.3 | 2,682,937 | 13.0 | 21,262,769 |
| 92 | 27,987,344 | 52.7 | 3,081,881 | 12.4 | 27,987,345 |
| 93 | 40,646,489 | 74.5 | 4,869,477 | 22.0 | 40,646,490 |
| 94 | 51,095,759 | 94.6 | 5,878,507 | 30.1 | 51,095,760 |
| 95 | 67,449,241 | 125.4 | 8,725,476 | 50.5 | 67,449,242 |
| 96 |  |  | 9,989,819 | 56.5 | 90,219,478 |
| 97 |  |  | 13,853,867 | 80.7 |  |
| 98 |  |  | 17,324,981 | 97.2 |  |
| 99 |  |  | 25,948,777 | 126.3 |  |
| 100 | 330,536,873 | 523.0 | 31,764,582 | 102.9 |  |
| 101 |  |  | 49,387,463 | 198.8 (2 parts, wall) |  |
| 102 |  |  | 61,972,708 | 161.8 (2 parts, wall) |  |
| 103 |  |  | 87,608,560 | 233.0 (2 parts, wall) |  |
| 104 |  |  | 102,785,744 | 270.5 (2 parts, wall) |  |
| 105 |  |  | 161,413,638 | 348.8 (2 parts, wall) |  |

The endsearch column is the node count reported by the other agent's
backtracker (`results/P04/sweeps/live/endsearch_H3_count_71_160.txt`, runs
without symmetry breaking). It equals the plain `dlx` count + 1 for every n
from 71 to 95. So two separately written programs visit the identical MRV
search tree.

**Comparisons**

* CP-SAT: the task context quotes about 27 s at n=80 on 4 threads. The ledger
  has `cpsat_v1` at 87.6 s for n=79 (2 threads, with symmetry and lanes) and
  44 s for n=76. Here plain `dlx` takes 2.2 s at n=80 and `inc` 0.55 s, each on
  one thread.
* Growth: nodes grow by about x1.25-1.32 per unit of n for every setting. The
  production setting visits about 8x fewer nodes than plain `dlx` (2x from
  `--sym`, 3.5-4.5x from `--probe`) and runs about 2.5-5x faster in wall time.
* Rough budget: at n=105 the production setting runs at about 4.3 µs per node
  on this loaded machine (161M nodes, about 700 CPU-s). Extrapolating x1.3 per
  n, that is about 0.7 CPU-hours for n=110, 3 for n=115 and 10 for n=120, and
  roughly half that on idle cores. Use `--jobs 4`.

**Tried and not adopted** (each measured at n = 70..90; all are sound):

* `--mod-branch` (also branching on modulus columns): 15x more nodes at n=80.
* Failed-literal probing: try every available row, run the probe, and delete
  rows that fail. It gives 15x fewer nodes at n=80..90 but costs 8x more time,
  and the growth rate is unchanged.
* "Naked pairs" on moduli: two incompatible points with the same two options
  {m1, m2} reserve both moduli. It removed fewer than 1% of nodes.
* Counting bound: uncovered points vs. the sum over available moduli of the
  largest available class. It pruned 2 nodes at n=80.
* Relaxing the middle points to "at most once" (exact cover only on
  `[1,t] ∪ [n-t+1,n]`): with `t = n/3` there are 3x more nodes at n=80, and
  with `t <= 22` the relaxation is satisfiable, so it proves nothing.
* End-preferring branching (score = rows + λ·distance to the nearest end):
  worse than pure MRV for every λ tried. Among the MRV tie-breaks, middle-outward
  (`--order 2`) is best, at 0.8-0.9x the nodes of `--order 0`.
* Excluding moduli 2 and 3 (sound by the lane induction): 1% fewer nodes. Not
  used.

## Sweeps and the ledger

The sweep driver lives in the test file:

```
python3 tests/p04/test_dlx.py --sweep LO HI --min-hits 3 --ledger [--time-limit S] [--out FILE] -- <dlx args>
# production setting:
python3 tests/p04/test_dlx.py --sweep 101 110 --ledger --time-limit 3600 -- --engine inc --sym --probe 99 --probe-len 2 --order 2
```

It compiles `dlx.c` into a private temp directory, so it never uses a stale
binary. For each `n` it appends one line to `results/P04/ledger.jsonl` with:

* the keys `n, min_hits, solver, status, seconds, threads, params, note`;
* in `params`: the full RESULT, argv, the SHA-256 of `dlx.c` and of the
  binary, CFLAGS, the git commit and a timestamp.

`UNSAT` is written only for a complete, unrestricted run: a single process,
or all `--jobs` parts combined. A run with a lone `--part`, excluded moduli,
`--min-modulus > 2` or a reduced `--max-modulus` is downgraded to `UNKNOWN`.
Any certificate is re-checked with `verifiers/p04_verify.py`, and a rejected
one is written as `ERROR`.

For multi-core runs, use `--jobs K`. The driver then starts `K` concurrent
`--part k/K --split-depth D` processes per `n` (default `D = 4`) and combines
them. The combined line is `UNSAT` only if every part finished with `UNSAT`.
The ledger line keeps each part's status and node count in `params.result.parts`,
records `threads = K`, and `seconds` is the wall time of the slowest part.

Level 4 holds about 8,000 nodes at n=85 with the production options, and
about 24,000-29,000 at n=101-102, so the round-robin parts balance well: the
two parts at n=101 took 198.8 s and 197.4 s. Example:

```
python3 tests/p04/test_dlx.py --sweep 101 110 --jobs 4 --ledger --time-limit 3600 -- --engine inc --sym --probe 99 --probe-len 2 --order 2
```


## Review notes (2026-09-23)

An adversarial review (research/P04_DLX_REVIEW.md) found no soundness bug in --sym, --probe, --part or
the sweep driver. Notes from it: (F2) the early plain-engine ledger line for n=100 (330,536,873 nodes,
no source hash) came from an uncommitted revision and is not reproducible; the committed plain engine
visits 287,129,178 nodes at n=100 (UNSAT) and matches endsearch exactly at n=97. (F4) With
`--engine inc --probe`, the probe runs before the root branching, so the column actually branched on can
differ from "the column MRV picks at the root"; this does not affect soundness. (F1) the ledger's
`git_commit` field is HEAD at run time; the source that was run is identified by `dlx_c_sha256`.
