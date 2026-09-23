# P04 CP-SAT solver and sweep driver

Component: production CP-SAT model for P04 (exact congruence covers of `[1, n]`
in which every class is hit at least `H` times; `H = 3` is the open question,
`H = 2` is the ordinary IRDCS of Myerson–Poon–Simpson 2009).

Files

| path | content |
|---|---|
| `src/p04/candidates.py` | candidate classes `(a, m)`, `1 <= a <= m`, with `>= H` hits; cover index; reflection |
| `src/p04/cpsat_solver.py` | CP-SAT model, library API (`solve_n`, `enumerate_n`, `sweep`) and CLI |
| `tests/p04/test_cpsat.py` | unit tests incl. cross-check against an independent definition-level DFS |

Run the tests (no pytest on the box; plain unittest, ~1.5 min single-threaded):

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

Take `H = 3` and suppose modulus `p ∈ {2, 3}` is used by `A`.  Any other class
`B` has `|B| >= 3 >= p = p/gcd(p, m')` when `gcd(p, m') = 1`, which the lemma
forbids; so `p | m'` for every other modulus `m'`, and `m' >= 2p`.  Every other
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

### `--redundant hits count prefix suffix`

Linear consequences of the exact-cover rows (each is a sum of rows, or follows
from `hits >= H`), so they never remove a solution:

* `hits`:   `sum_c |S_c| y_c = n` (sum of all rows);
* `count`:  `sum_c y_c <= floor(n/H)` (from `hits` and `|S_c| >= H`);
* `prefix`: `sum_c |S_c ∩ [1,k]| y_c = k` for `k < n` (sum of rows `1..k`; only
  classes with `a <= k` meet `[1, k]`);
* `suffix`: mirror image on `(n-k, n]`.

Tests check that enumerated solution sets are unchanged by them.

### `--first-modulus M` (cube)

Forces the class containing 1 to have modulus `M`.  The cubes `M = 2 .. (n-1)/2`
partition the solution space (tested).  A single INFEASIBLE cube is recorded in
the ledger as `UNKNOWN` with a `PARTIAL` note, never as `UNSAT` for `n`.

### Other knobs

`--cover-encoding linear`, `--modulus-encoding linear`, `--strategy start_order`
(decision order by least element, like Algorithm X), `--param NAME=VALUE`
(any CP-SAT parameter, e.g. `linearization_level=2`).  `--threads` defaults to 2.

## `--enumerate`

Counts **all** covers: `enumerate_all_solutions = true`,
`keep_all_feasible_solutions_in_presolve = true`, `num_workers = 1`,
`symmetry_level = 0`; `--symmetry`, `--exclude-small-lanes` and cubes are
refused.  The count is labelled `complete` only when CP-SAT ends with
`OPTIMAL`/`INFEASIBLE` (and `--max-solutions` was not hit).  Every enumerated
solution is checked with `p04_verify.verify` (imported from the verifier file);
for `H >= 3` each is also written as a certificate and checked in a subprocess.

H = 2 counts, `n = 3..22`, identical to the independent DFS in the test
(`dfs_covers`) and to the solution *sets* it returns:

| n | 3–10 | 11 | 12–16 | 17 | 18 | 19 | 20 | 21 | 22 |
|---|---|---|---|---|---|---|---|---|---|
| #covers | 0 | 2 | 0 | 4 | 6 | 18 | 14 | 26 | 84 |

(covers counted as sets of congruences; the set is closed under reflection.)

## Ledger and certificates

* ledger: `results/P04/ledger.jsonl`, append-only (`fcntl` lock), one line per
  run and `n`, keys `n, min_hits, solver, status, seconds, threads, params, note`.
  `solver` is `cpsat_v1` (decision) or `cpsat_v1_enumerate`.  `params` holds the
  model options, CP-SAT parameters, time limit, seed, OR-Tools version, git
  commit, UTC timestamp, CPU count and search statistics; `note` states every
  condition an UNSAT depends on.
* certificates: `results/P04/candidates/cpsat_H{H}_n{n}_{utc}_{sha12}.json`,
  format `{"n": n, "classes": [[a, m], ...], "min_hits": H, "note": ...}`.
* `--ledger none` disables ledger writes (tests use a temporary ledger).

## CLI examples

    # single n, P04 setting
    python3 -m src.p04.cpsat_solver --n 80 --min-hits 3 --threads 2
    # upward sweep (stops at the first SAT, which is verified and certified)
    python3 -m src.p04.cpsat_solver --range 81 100 --min-hits 3 --threads 2 --time-limit 3600
    # recommended long-sweep configuration (see below)
    python3 -m src.p04.cpsat_solver --range 5 120 --min-hits 3 --threads 2 --exclude-small-lanes
    # H = 2 counts
    python3 -m src.p04.cpsat_solver --range 3 22 --min-hits 2 --enumerate

## Benchmarks (2026-09-23, 4-CPU VM shared with ~6 other agents; wall times noisy)

BENCHMARK_PLACEHOLDER
