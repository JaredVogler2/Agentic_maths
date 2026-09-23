# P04 CP-SAT solver and sweep driver

Component: production CP-SAT model for P04 (exact congruence covers of `[1, n]`
in which every class is hit at least `H` times; `H = 3` is the open question,
`H = 2` is the ordinary IRDCS of Myerson–Poon–Simpson 2009).

Files

| path | content |
|---|---|
| `src/p04/candidates.py` | candidate classes `(a, m)`, `1 <= a <= m`, with `>= H` hits; cover index; reflection |
| `src/p04/cpsat_solver.py` | CP-SAT model, library API (`solve_n`, `solve_n_split`, `enumerate_n`, `sweep`, `ledger_unsat_set`) and CLI |
| `tests/p04/test_cpsat.py` | unit tests incl. cross-check against an independent definition-level DFS |

Run the tests (no pytest on the box; plain unittest, 20 tests, ~1 min, single-threaded; they
write only to a temporary ledger/candidate dir):

    python3 tests/p04/test_cpsat.py

## Model

For fixed `n` and `H`, a *class* is `(a, m)` with `m >= 2`, `1 <= a <= m`,
covering `S(a, m) = {a, a+m, ...} ∩ [1, n]`.  Normalising to `1 <= a <= m` makes
`a` the least element of the class inside `[1, n]` (if `a > m` then `a - m >= 1`
is in the class too), so congruences that meet `[1, n]` and candidate pairs are
in bijection; congruences missing `[1, n]` can never be used (each needs `>= H`
hits).  The class is a candidate iff `a + (H-1) m <= n`, which also bounds
`m <= (n-1)/(H-1)`.  Distinct classes of the *same* modulus are different
variables (they are never merged, so the distinct-moduli constraint is exact).

Boolean `y_(a,m)` per candidate; constraints:

* `AddExactlyOne({y_c : x in S_c})` for every `x in [1, n]`;
* `AddAtMostOne({y_(a,m) : a})` for every modulus `m`.

This is exactly the problem statement (verifier: `verifiers/p04_verify.py`).
`UNSAT` is only ever reported when CP-SAT returns `INFEASIBLE`.  `SAT` is only
reported after the certificate has been written to `results/P04/candidates/`
and **accepted by `verifiers/p04_verify.py` run in a subprocess**; a rejected
certificate is reported as `ERROR` (solver bug) and stops a sweep.

## Optional constraints and their soundness

All options below are recorded in the ledger (`params.model`).

### `--symmetry` (reflection lex-leader), `--symmetry-depth d`

Let `R(x) = n + 1 - x`.  If `C` is a class with modulus `m` then `R(C)` is again
an arithmetic progression with difference `m` whose elements are exactly the
points of `[1, n]` in one residue class mod `m` (a class is *all* points of its
residue class in `[1, n]`, and `R` maps residue classes mod `m` onto residue
classes mod `m`).  Its least element is `n + 1 - end(C) <= m` because
`end(C) > n - m`.  Hence `R` maps covers to covers with the same moduli and hit
counts, and `R` is an involution.

Let `mod(x)` be the modulus of the class containing `x` (a linear expression
`sum m * y_c` over the classes containing `x`).  For a cover `K` write
`u(K) = (mod(1), ..., mod(d))` and `v(K) = (mod(n), ..., mod(n-d+1))`; then
`u(R K) = v(K)` and `v(R K) = u(K)`.  We add `u <=_lex v`.  If `K` violates it,
`v(K) <_lex u(K)`, i.e. `u(RK) <_lex v(RK)`, so `RK` satisfies it.  Hence a
cover exists iff a cover satisfying the constraint exists (sound for SAT/UNSAT
decisions; **not** for counting — `--enumerate` refuses it).  With `d = 1` this
is `mod(1) <= mod(n)` (the example in the task statement).  The lex chain is
encoded with reified `u_i < v_i` literals; `tests/p04/test_cpsat.py`
checks, by enumeration, that the kept solution set is exactly
`{K : u(K) <=_lex v(K)}` for `d = 1, 2, 3, 5` and that every cover or its
reflection survives.

### `--exclude-small-lanes` (H >= 3 only; CONDITIONAL)

Removes moduli 2 and 3 (in general: the primes `p <= H`).

*Lemma.*  Let `A = (a, m)` and `B = (b, m')` be classes of a cover, `g = gcd(m, m')`.
If `|B| >= m/g` then `a ≢ b (mod g)`.  Proof: `b + j m'` for `j = 0 .. m/g - 1`
are pairwise incongruent mod `m` (as `m'/g` is invertible mod `m/g`) and all
`≡ b (mod g)`, so they meet every residue class mod `m` that is `≡ b (mod g)`.
If `a ≡ b (mod g)`, some point of `B` inside `[1, n]` is `≡ a (mod m)`, i.e. is also
covered by `A` (a class covers *every* point of its residue class in `[1, n]`),
contradicting exactness.

Take `H = 3` and suppose modulus `p ∈ {2, 3}` is used by `A`.  If another class
`B` had `gcd(p, m') = 1`, then `|B| >= 3 >= p = p/gcd(p, m')` and the lemma would
demand `a ≢ b (mod 1)`, which is impossible; so `p | m'` for every other modulus
`m'` (prime `p`), and `m' >= 2p` since `m' != p`.  Every other
class then lies in one lane `{x ≡ r (mod p)}` and, writing `x = r + p t`, is a
class `t ≡ c (mod m'/p)` of the lane with the same number of hits and modulus
`m'/p >= 2`; moduli stay distinct.  So each of the `p - 1` lanes not covered by
`A` carries an `H = 3` cover of its length `L = ceil((n - r + 1)/p) < n`.
Therefore, **if no `H = 3` cover exists for any of the lane lengths
`{floor(n/p), ceil(n/p) : p = 2, 3}`**, no cover of length `n` uses modulus 2 or 3.

The code enforces the hypothesis: `solve_n` raises unless every lane length in
`small_lane_prerequisites(n, H)` is in `known_unsat`.  In `--range` sweeps
`known_unsat` is the set of `n` proven `INFEASIBLE` earlier in the same sweep
(plus `--assume-unsat-upto K`, which is written into the ledger note as an
explicit ASSUMPTION); when a prerequisite is missing the sweep silently falls
back to the unconditional model for that `n` and says so in the ledger note.
The ledger `params.small_lane_prerequisites` lists exactly which lengths each
conditional UNSAT depends on.  For `n <= 80` these are all `<= 40`, all proven
`INFEASIBLE` unconditionally in this ledger (`cpsat_v1`, 2026-09-23).

### `--redundant hits count prefix suffix used starts`

Linear consequences of the exact-cover rows (each is a sum of rows, or follows
from `hits >= H`), or definitional auxiliary variables, so they never remove a
solution (and never change solution counts):

* `hits`:   `sum_c |S_c| y_c = n` (sum of all rows);
* `count`:  `sum_c y_c <= floor(n/H)` (from `hits` and `|S_c| >= H`);
* `prefix`: `sum_c |S_c ∩ [1,k]| y_c = k` for `k < n` (sum of rows `1..k`; only
  classes with `a <= k` meet `[1, k]`);
* `suffix`: mirror image on `(n-k, n]`;
* `used`:   `u_m` with `ExactlyOne(¬u_m, y_(1,m), ..., y_(m,m))`, i.e. `u_m` = "modulus m is used";
* `starts`: `s_x` with `ExactlyOne(¬s_x, y_(x,m) for all m)`, i.e. `s_x` = "x is the least element of its class".

Tests check that enumerated solution sets are unchanged by them.

### `--first-modulus M` (cube)

Forces the class containing 1 to have modulus `M`.  The cubes `M = 2 .. (n-1)/2`
partition the solution space (tested).  A single INFEASIBLE cube is recorded in
the ledger as `UNKNOWN` with a `PARTIAL` note, never as `UNSAT` for `n`.

### `--split-jobs J` (cube-and-conquer)

`solve_n_split` solves every cube `M` in `first_modulus_cubes(n)` (all moduli
available to the class containing 1) in `J` worker processes and writes ONE
aggregated ledger line (`solver = cpsat_v1_split`, per-cube status/time/conflicts
in `params.per_cube`): `UNSAT` iff every cube is INFEASIBLE, `SAT` iff a cube
gives a verifier-accepted certificate, otherwise `UNKNOWN` listing the open cubes.

### Sweeps: `--range LO HI [--step S] [--resume]`

`--resume` reads the ledger and skips every `n` that already has an UNSAT line
from this solver family for the *whole* problem (`cpsat_v1`, `cpsat_v1_split`,
or a complete `cpsat_v1_enumerate`; never `*_restricted`, cube/`PARTIAL`, or
other solvers' lines - see `ledger_unsat_set`), and uses those `n` as known
UNSAT for the `--exclude-small-lanes` prerequisites (noted in the ledger line).
`--step 2` lets two processes interleave odd/even `n`.

### Restricted searches

`--min-modulus > 2` or `--max-modulus` searches only part of the P04 space.
Such runs are logged as `cpsat_v1_restricted` (`..._split_restricted`,
`..._enumerate_restricted`) with a `RESTRICTED` note; they are never counted as
refutations of `n`.

### Other knobs

`--cover-encoding linear`, `--modulus-encoding linear`, `--strategy start_order`
(decision order by least element, like Algorithm X; only effective with one
worker), `--param NAME=VALUE` (any CP-SAT parameter, e.g.
`linearization_level=2`, `subsolvers=no_lp`), `--time-limit`, `--seed`, `--log`,
`--json`.  `--threads` defaults to 1 (see benchmarks).

## `--enumerate`

Counts **all** covers: `enumerate_all_solutions = true`,
`keep_all_feasible_solutions_in_presolve = true`, `num_workers = 1`,
`symmetry_level = 0`; `--symmetry`, `--exclude-small-lanes` and cubes are
refused.  The count is labelled `complete` only when CP-SAT ends with
`OPTIMAL`/`INFEASIBLE` (and `--max-solutions` was not hit).  Every enumerated
solution is checked with `p04_verify.verify` (imported from the verifier file);
for `H >= 3` each is also written as a certificate and checked in a subprocess.

H = 2 counts.  For `n = 3..22` the test checks count *and solution set* against
the independent DFS `dfs_covers` in the test; for `n = 3..28` the CLI counts
(ledger, `cpsat_v1_enumerate`) equal `data/p04/bruteforce_counts.json`
(verifier agent's independent backtracking), which the test also reads:

| n | 3–10 | 11 | 12–16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| #covers | 0 | 2 | 0 | 4 | 6 | 18 | 14 | 26 | 84 | 88 | 46 | 176 | 380 | 812 | 844 |

(covers counted as sets of congruences; the set is closed under reflection.)
For `H = 3`, enumeration gives 0 covers for every `n <= 30` (test, also DFS).

## Ledger and certificates

* ledger: `results/P04/ledger.jsonl`, append-only (`fcntl` lock), one line per
  run and `n`, keys `n, min_hits, solver, status, seconds, threads, params, note`.
  `solver` is `cpsat_v1` (decision), `cpsat_v1_split` (cubes), `cpsat_v1_enumerate`,
  with suffix `_restricted` for restricted searches.  `params` holds the
  model options, CP-SAT parameters, time limit, seed, OR-Tools version, git
  commit, UTC timestamp, CPU count and search statistics; `note` states every
  condition an UNSAT depends on.
* certificates: `results/P04/candidates/cpsat_H{H}_n{n}_{utc}_{sha12}.json`,
  format `{"n": n, "classes": [[a, m], ...], "min_hits": H, "note": ...}`.
* `--ledger none` disables ledger writes (tests use a temporary ledger).

## CLI examples

    # single n, P04 setting
    python3 -m src.p04.cpsat_solver --n 80 --min-hits 3
    # upward sweep (stops at the first SAT, which is verified and certified)
    python3 -m src.p04.cpsat_solver --range 81 100 --min-hits 3 --time-limit 3600 --resume
    # one hard n as 2 parallel cube workers (checkpointable per cube)
    python3 -m src.p04.cpsat_solver --n 90 --min-hits 3 --split-jobs 2
    # H = 2 counts (all solutions; --solutions-out 'dir/sols_{n}.json' to keep them)
    python3 -m src.p04.cpsat_solver --range 3 22 --min-hits 2 --enumerate
    # restricted search (logged as cpsat_v1_restricted), e.g. P05-style min modulus
    python3 -m src.p04.cpsat_solver --range 17 40 --min-hits 2 --min-modulus 3 --no-stop-on-sat

## Benchmarks (2026-09-23, 4-CPU VM shared with ~6 other agents; wall times noisy)

All runs below are in `results/P04/ledger.jsonl` (solver `cpsat_v1`).  Wall
times on this box vary by 2-3x with the load of the other agents (identical
searches took 5.6 s and 17.0 s at different moments), so compare the
**deterministic time** (`det`, CP-SAT work units) and the **conflict** count, which do not
depend on load.  All `H = 3` runs returned INFEASIBLE (none timed out except where marked).

### H = 3 sweep, n = 5..70, 2 workers (with and without `--symmetry`)

Every n in 1..70 is UNSAT (n = 1..4 have no candidate class; n <= 36 is refuted
in presolve).  Whole sweep: 21.2 s without, 22.8 s with `--symmetry` (depth 1).

| n | 40 | 45 | 50 | 55 | 60 | 62 | 64 | 66 | 68 | 69 | 70 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| no symmetry, s | 0.02 | 0.04 | 0.07 | 0.23 | 0.46 | 1.08 | 1.31 | 1.47 | 2.00 | 2.90 | 4.79 |
| `--symmetry`, s | 0.02 | 0.03 | 0.06 | 0.26 | 0.50 | 0.53 | 1.42 | 2.01 | 2.77 | 3.44 | 4.02 |
| conflicts (no sym) | 174 | 553 | 842 | 3.2k | 6.5k | 9.3k | 14.9k | 17.8k | 23.1k | 34.7k | 47.4k |

### Modelling / parameter variants at n = 72, 76, 80 (H = 3)

Cell = `wall s / det / conflicts`; `UNKNO` = hit the 120 s screening limit.

| variant | workers | n = 72 | n = 76 | n = 80 |
|---|---|---|---|---|
| **base (default model, CP-SAT defaults)** | 1 | 6.5 / **9.7** / 62k | 19.1 / **28.4** / 152k | 49.6 / **98.2** / 466k |
| base + `--exclude-small-lanes` | 1 | 6.1 / 10.4 / 63k | 19.7 / 27.2 / 156k | 49.6 / 101.5 / 465k |
| base + `--redundant used` (u_m aux) | 1 | 5.9 / 9.7 / 62k | – | – |
| base + `--redundant used starts` | 1 | 5.9 / 10.7 / 67k | – | – |
| `--symmetry` (d = 1) | 1 | 10.2 / 12.3 / 71k | 26.0 / 32.3 / 167k | – |
| `--symmetry` + `symmetry_level=0` | 1 | 8.7 / 12.3 / 71k | 24.6 / 32.3 / 167k | – |
| `linearization_level=0` | 1 | 8.0 / 9.7 / 62k (same search as base) | 25.2 / 28.4 / 152k | – |
| `linearization_level=2` | 1 | UNKNO (14k conflicts in 120 s) | UNKNO | – |
| `--strategy start_order` (fixed search) | 1 | UNKNO | UNKNO | – |
| `search_branching=PORTFOLIO_WITH_QUICK_RESTART_SEARCH` | 1 | UNKNO | UNKNO | – |
| base | 2 | 5.6 / 15.4 / 64k | 14.1 / 45.3 / 161k | – |
| `--exclude-small-lanes` | 2 | 4.6 / 14.7 / 61k | 12.1 / 42.6 / 152k | – |
| `--symmetry` (d = 1) | 2 | 5.7 / 19.6 / 69k | 16.6 / 58.0 / 179k | – |
| `--symmetry --symmetry-depth 4` | 2 | 8.2 / 24.5 / 71k | 26.0 / 62.7 / 163k | – |
| `--exclude-small-lanes --symmetry` | 2 | 7.1 / 19.6 / 72k | 21.4 / 56.1 / 177k | – |
| linear `== 1` / `<= 1` instead of ExactlyOne/AtMostOne | 2 | 9.8 / 18.4 / 64k | 24.3 / 43.3 / 156k | – |
| `--redundant hits count` | 2 | **184.7** / 234 / 81k | **308.4** / 493 / 34k | – |
| `--redundant prefix suffix` | 2 | > 300 s (killed; ledger UNKNOWN) | – | – |
| `symmetry_level=0` | 2 | 22.6 / 26.8 / 96k | 68.3 / 74.5 / 232k | – |
| `symmetry_level=4`, `linearization_level=0/2`, `start_order` | 2 | identical search to base (64k / 161k conflicts) | | |

Other measurements:

* `--split-jobs 1` (34 first-modulus cubes, sequential) at n = 72: 15.6 s total
  vs about 6 s monolithic, i.e. ~2.6x more work.  Cubes are for checkpointing /
  spreading one hard n over several machines, not for speed.
* Same model as pure SAT (pysat CaDiCaL 1.5.3, pairwise at-most-one; scratch
  script, shares `candidates.py`): n = 72 / 76 / 80 in 3.8 / 12.6 / 45.3 s
  (151k / 314k / 857k conflicts), i.e. about as fast as CP-SAT single-worker.
* Growth: det time 9.7 -> 28.4 -> 98.2 for n = 72 -> 76 -> 80, about **1.34x per unit n**.
  Extrapolation (rough; single worker, unloaded ~0.5 s per det unit): n = 85 ~ 4 min,
  n = 90 ~ 15 min, n = 95 ~ 1 h, n = 100 ~ 5 h, n = 105 ~ 20 h.

Findings:

1. With 2 workers CP-SAT runs exactly one full-problem search (`default_lp`)
   plus first-solution / LNS helpers that cannot help an infeasible instance
   (log: `1 full problem subsolver: [default_lp]`).  One worker does the same
   search with less total CPU, so **one worker per n, several n in parallel**
   gives ~2x throughput at the same CPU budget.
2. CP-SAT's built-in symmetry detection (`symmetry_level` 2, default) already
   exploits the reflection (with `symmetry_level=0` conflicts rise 50%).  Adding
   our explicit lex-leader on top *hurts* (+15-40% work): leave `--symmetry` off.
3. Implied linear constraints (`hits`, `count`, `prefix`, `suffix`) and a
   stronger LP (`linearization_level=2`) are 10-30x slower: do not use.
4. `--exclude-small-lanes` is neutral to slightly positive (moduli 2, 3 are only
   ~2% of the variables).  It is sound only with its prerequisites, so it is
   optional.
5. Nothing tried changes the exponential growth rate; CP-SAT alone should reach
   about n = 100 in a multi-hour sweep.

### Recommended configuration for the long exhaustive sweep

    # two processes, one CPU each, interleaved n; --resume skips n already UNSAT in the
    # ledger and supplies the (<= n/2) lane prerequisites from earlier cpsat_v1 lines
    python3 -m src.p04.cpsat_solver --range 81 110 --step 2 --min-hits 3 --threads 1 --exclude-small-lanes --resume
    python3 -m src.p04.cpsat_solver --range 82 110 --step 2 --min-hits 3 --threads 1 --exclude-small-lanes --resume

(add `--time-limit` in seconds to bound a single n; a timeout is recorded as
UNKNOWN.)  Drop `--exclude-small-lanes` for a fully unconditional run; the
measured cost is within noise.  The sweep stops at the first SAT, whose
certificate has then already been accepted by `verifiers/p04_verify.py`.
