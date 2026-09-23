# P04 SAT (CNF) formulation: independent confirmation solver

Component: an independent SAT (CNF) formulation of P04, meant to confirm
the UNSAT/SAT answers of the CP-SAT (`cpsat_solver.py`) and DLX (`dlx.c`)
solvers. P04 asks about exact congruence covers of `[1, n]` in which
every class is hit at least `H` times. `H = 3` is the open question and
`H = 2` is the ordinary IRDCS.

| path | content |
|---|---|
| `src/p04/sat_solver.py` | candidate enumeration, CNF builder, pysat drivers, embedded forward DRAT checker (C source in `CHECKER_C`), ledger writer, CLI |
| `src/p04/SAT_README.md` | this file |
| `tests/p04/test_sat.py` | unit tests (plain `unittest`, 23 tests, about 30 s): `python3 tests/p04/test_sat.py` |

The component is independent of the other solvers:

* It does not import `src/p04/candidates.py` or `cpsat_solver.py`. The
  candidate classes are enumerated again from the definition in
  `enumerate_classes`, and a test checks this enumeration against a brute
  force over every residue `r mod m`.
* The encoding is plain CNF, and the solver is CaDiCaL 1.5.3 by default.
  Glucose 4, CaDiCaL 1.9.5 and Kissat 4.0.4 are available as second and third
  opinions.
* Every SAT model is decoded to `(a, m)` pairs and accepted only if
  `verifiers/p04_verify.py` accepts it. An `H >= 3` certificate would also be
  written to `results/P04/candidates/` and re-verified by running the verifier
  in a subprocess.
* Each UNSAT answer can come with a DRAT proof that is checked by a separate
  forward checker (see below). An UNSAT claim then does not depend on
  trusting the SAT solver. It still depends on trusting the encoding, which the
  tests cover.

## Encoding

Fix `n` and `H >= 2`.

**Variables.** There is one variable `x_c` for each candidate class
`c = (a, m)` with `m >= 2`, `1 <= a <= m` and `a + (H-1) m <= n`. The class
covers `S(a, m) = {a, a+m, ...} ∩ [1, n]`. The variables are numbered
`1..K` in `(m, a)` order.

*Completeness of the candidate set.* A congruence `x ≡ r (mod m)` that meets
`[1, n]` has a least element `a` in `[1, n]`, and `a - m < 1`, so `a <= m`.
So `(a, m)` names that congruence uniquely, and it has
`floor((n-a)/m) + 1 >= H` hits exactly when `a + (H-1) m <= n`. A congruence
that misses `[1, n]` has 0 hits and cannot be used. Modulus 1 is excluded by
the problem statement. Two classes with the same modulus stay separate
variables and are never merged.

**Clauses.**

* **(P) Each point is covered exactly once.** For every `x` in `[1, n]` this
  is an "exactly one" constraint over `{x_c : x ∈ S(c)}`. The encoding is set
  with `--eo`:
  * `pairwise` (the default, our own code): one at-least-one clause per point,
    plus one binary clause `(-x_c ∨ -x_d)` for each pair of classes that share
    a point. These binary clauses are the edges of the conflict graph, with
    duplicates removed.
  * any `pysat.card` encoding, applied as `CardEnc.equals(lits, 1)`:
    `seqcounter`, `ladder`, `totalizer`, `mtotalizer`, `kmtotalizer`,
    `sortnetwrk`, `cardnetwrk` or `bitwise`.

  If no candidate covers some point, the instance gets the clauses `(z)` and
  `(-z)` for a fresh variable `z`, which makes it trivially UNSAT.
* **(M) Moduli are distinct.** For every modulus, at most one of its classes is
  selected. The encoding is set with `--amo` (pairwise by default). Classes
  with the same modulus never intersect, so (P) does not imply (M).
* **(S) Optional reflection symmetry breaking** (`--sym-depth d`, off by
  default), described next.

A satisfying assignment restricted to the class variables is exactly a
P04 cover. A set of classes satisfies (P) and (M) if and only if it
partitions `[1, n]` with distinct moduli and at least `H` hits per class.
The at-least-`H` condition is built into the candidate set.

### Reflection symmetry breaking (`--sym-depth d`): why it is sound

Let `R(x) = n + 1 - x`. For a class `C` with modulus `m`, the image `R(C)` is
the set of all points of `[1, n]` in one residue class mod `m`, because `R`
maps residue classes mod `m` to residue classes mod `m`. So `R(C)` is again
a candidate class with the same modulus and the same number of hits, and `R`
maps covers to covers.

Let `M_K(x)` be the modulus of the class of cover `K` that contains `x`. Then
`M_{R K}(x) = M_K(n + 1 - x)`. The added constraint is

    (M(1), ..., M(d))  <=_lex  (M(n), ..., M(n+1-d)),      d <= n/2.

If `K` violates it, then `R K` satisfies it. So a cover exists if and only if
a cover satisfying the constraint exists, and SAT/UNSAT answers are
unchanged. Counts do change. With `d = floor(n/2)` exactly one cover per
reflection orbit is kept, because the sequence `M` determines the cover.

The encoding uses these ingredients:

* auxiliary `e_i` means "positions `1..i` are equal";
* the clause `(-e_{i-1} ∨ -x_c ∨ -x_d)` is added for each class `c ∋ i` and
  `d ∋ n+1-i` with `m_c > m_d`;
* the clause `(-e_{i-1} ∨ -x_c ∨ e_i)` is added for each class `c` that
  contains both `i` and `n+1-i`.

Two different selected classes cannot have the same modulus because of (M).
So "equal at position `i`" means that the same class covers `i` and
`n+1-i`.

Tests check these properties by enumeration for n = 11, 17, 19, 22, 23 (H=2):

* the kept set is a subset of all covers;
* every orbit is represented at every depth;
* at full depth, the number of kept covers equals the number of orbits.

The CP-SAT component uses the same lex-leader, so symmetry-broken runs of
the two solvers rely on the same symmetry argument. The confirmation sweep
below uses **no** symmetry breaking.

### Optional restrictions (recorded in the ledger)

* `--exclude-moduli 2,3` makes the result **CONDITIONAL**. For `H = 3`, using
  modulus 2 or 3 splits the cover into lanes, and each lane that is not
  covered by a single class is a smaller `H = 3` cover. The CP-SAT README
  gives the lemma. The excluded moduli are written to `params.encoding` and
  the ledger note says "RESTRICTED/CONDITIONAL". This component does not
  check the prerequisites itself.
* `--min-modulus k > 2` makes the search **RESTRICTED**.

## Cube-and-conquer (`--cnc DEPTH`) and the point-1 cube split (`--cubes`)

### `--cnc DEPTH`: incremental cube-and-conquer

This mode needs the pairwise encodings and a CaDiCaL back end when proofs
are logged. It runs in three steps.

1. **Build the cube tree.** `cube_tree(inst, DEPTH)` builds the exact-cover
   branching tree to depth `DEPTH`, in the style of DLX. At each node it
   branches on the uncovered point that has the fewest compatible classes.
   Each child selects one of those classes. A class is compatible if it is
   disjoint from the classes already chosen and has an unused modulus.
2. **Solve every leaf.** The leaves are solved in DFS order, as assumptions,
   on one incremental CaDiCaL instance. Variable elimination is turned off
   because later cubes assume class variables. Learnt clauses are shared
   between cubes.
3. **Complete the proof.** The solver's DRAT proof is completed by inserting
   these lemmas:
   * after each UNSAT cube, the lemma `-cube`, at the byte offset where the
     solver's proof stood at that moment (the C streams are flushed first);
   * at the end, `-cube` for each "dead" cube, meaning a cube after which
     some point has no compatible class;
   * at the end, `-P` for each inner node `P` in post-order. The root comes
     last, and its lemma is the empty clause.

Why each inserted lemma is RUP. Take an inner node `P` that branches on point
`x`. Every class that covers `x` is one of the following:

* a child option, whose lemma `-(P + [o])` is already present;
* a class that meets a class of `P`, which a binary clause of (P) refutes;
* a class that repeats a modulus of `P`, which a clause of (M) refutes.

The CNF also contains the at-least-one clause of `x`. So unit propagation
from `P` reaches a conflict.

A dead cube is refuted by the CNF alone. A leaf lemma is RUP with respect to
the solver's clause database at the moment it returned UNSAT under those
assumptions.

None of this needs to be trusted: the DRAT checker verifies the stitched proof.

Glucose writes an empty clause `0` every time a solve under assumptions
returns UNSAT. That makes its incremental proofs invalid, so `--cnc` with
proofs refuses Glucose.

The tests check that:

* the tree partitions the covers: every cover contains exactly one leaf
  cube and no dead cube;
* `--cnc` agrees with a plain solve for H=2 n=3..30 and for H=3;
* the stitched proofs verify;
* removing the stitched tail makes the proof `NOT VERIFIED`.

### `--cubes [--jobs J]`: independent cubes on the class covering point 1

There is one child process for each class `(1, m)`, and each child solves
the CNF plus the unit clause `(x_(1,m))`. These cubes are exhaustive because
their literals are exactly the literals of the at-least-one clause of point 1,
which is in the CNF. Each cube has its own proof, which is checked against
that cube's own CNF (the CNF plus the unit).

This mode wastes CPU. At n=76 the cubes used 41.6 s of CPU in total, against
11.2 s for a single solve; with the symmetry breaking the figures were 15.3 s
against 7.0–10.4 s. It is only worth using when idle cores are available.

## DRAT proofs and the embedded checker

`--proof` logs the solver's DRAT proof into the scratch directory
(`/tmp/p04_sat/proofs`, or `$P04_SAT_SCRATCH`). CaDiCaL writes binary DRAT
and Glucose writes text DRUP. `--check-proof` also runs `drat_fwd`, a small
forward DRAT checker. Its C source is the string `CHECKER_C` in
`sat_solver.py`. It is compiled with `gcc -O2` on first use into
`/tmp/p04_sat/bin/drat_fwd_<sha>`.

The checker works as follows:

* It reads the DIMACS CNF and then each proof step in order. It keeps its own
  clause database `D`: the original clauses, plus accepted lemmas, minus
  honoured deletions. Propagation uses two watched literals.
* A lemma is accepted if it is **RUP** (unit propagation on `D` plus the
  negated lemma gives a conflict) or **RAT** on its first literal. A lemma
  that is neither makes the result `FAILED`.
* A deletion of a clause that a root-level literal satisfies is **ignored**
  (the clause is kept). A deletion of a clause that is not in `D` is ignored.
* `VERIFIED` means that `D` reached a root-level conflict.

This is sound even with the ignored deletions. Every step keeps the
invariant "F satisfiable ⟹ D satisfiable": RUP adds an implied clause, RAT
adds a clause that preserves satisfiability with respect to `D` itself, and a
deletion only removes clauses. So a root conflict in `D` proves F UNSAT.

The checker is a forward checker. It checks every lemma, including unused
ones, and trims nothing. On these instances it takes about as long as
solving did.

The tests exercise the checker on genuine proofs:

* CaDiCaL 1.5.3 and 1.9.5 proofs, in binary format;
* Glucose 4 proofs, in text format;
* a proof for an instance with symmetry breaking.

They also check that it rejects bad proofs:

* a truncated proof is never `VERIFIED`;
* a lone empty clause gives `FAILED`;
* a genuine proof checked against a satisfiable formula is never `VERIFIED`;
* ten random mutations never give `VERIFIED` on the satisfiable formula;
* the RAT semantics: `(3)` is accepted on `{1 ∨ 2}`, but `(-3)` after it
  gives `FAILED`;
* a hand-made binary proof is checked correctly.

`drat-trim` is not installed on the box and there is no network, so a
second, standard checker has not been run. Each ledger line records the
proof's size and SHA-256 and the CNF's SHA-256. The CNFs can be rebuilt
with `sat_solver.py dimacs`, and CaDiCaL is deterministic, so anyone with
`drat-trim` can reproduce and re-check the proofs.

### pysat proof-logging bug (worked around)

With `pysat 1.9.dev15`, **every CaDiCaL proof obtained through
`with_proof=True` was truncated**:

* for n=30, H=3 the proof was 0 bytes;
* for n=40 it stopped in the middle of a clause.

The cause is that pysat gives CaDiCaL a C stdio stream on its temporary proof
file and never flushes that stream. `get_proof()` and `delete()` both lose the
buffered tail, and so does process exit.

`run_sat()` works around this:

* it keeps a `dup()` of the proof file descriptor;
* it calls libc `fflush(NULL)` after `solve()` and before `delete()`;
* it copies the file from the duplicated descriptor.

After this fix, every proof checked so far is `VERIFIED`, and the regression
is covered by `test_real_proofs_verify`. Glucose proofs were not affected.
**Other P04 components that use pysat proofs should apply the same fix.**

## Command line

Run from the repository root. Every run is appended to
`results/P04/ledger.jsonl` unless `--no-ledger` is given. The solver name is
`sat_cnf_v1/<backend>`, `sat_cnf_v1_cnc/<backend>` with `--cnc`, or
`sat_cnf_v1_cubes/<backend>` with `--cubes`.

    # recommended settings for long confirmation sweeps: one core, about 2x faster than a plain solve, DRAT-checked
    python3 src/p04/sat_solver.py sweep --H 3 --from 85 --to 90 --cnc 3 --sym-depth 200 \
            --check-proof --delete-proof --time-limit 3600 --check-timeout 7200

    # one or several n
    python3 src/p04/sat_solver.py solve --n 70 --H 3 --check-proof --time-limit 600
    # a range, stopping on an error; the SAT model is verified, H>=3 SAT is written to results/P04/candidates/
    python3 src/p04/sat_solver.py sweep --H 3 --from 5 --to 80 --check-proof --delete-proof --time-limit 600
    # second back end
    python3 src/p04/sat_solver.py sweep --H 3 --from 5 --to 70 --solver glucose4 --time-limit 600
    # split on the class covering 1, 2 parallel child processes, symmetry breaking
    python3 src/p04/sat_solver.py solve --n 84 --H 3 --cubes --jobs 2 --sym-depth 42 --check-proof --delete-proof
    # encoding / back-end comparison
    python3 src/p04/sat_solver.py compare --H 3 --n 68 --eo-list pairwise seqcounter ladder totalizer bitwise
    python3 src/p04/sat_solver.py compare --H 3 --n 74 --solvers cadical153 cadical195 glucose4 kissat404 --sym-list 0 2
    # counting covers by blocking clauses (small n only)
    python3 src/p04/sat_solver.py count --n 22 --H 2
    # write the CNF; the 'c v <var> <a> <m>' comment lines give the class of each variable
    python3 src/p04/sat_solver.py dimacs --n 80 --H 3 -o /tmp/p04_sat/n80.cnf
    # check a proof
    python3 src/p04/sat_solver.py check --cnf F.cnf --proof F.drat

`--time-limit` runs the instance in a child process and kills it when the
limit is reached, and the result is recorded as `UNKNOWN`. pysat's CaDiCaL
cannot be interrupted. `--conflict-limit` is a deterministic alternative that
also gives `UNKNOWN`. Each run uses one thread. `--cubes --jobs J` uses `J`
child processes.

## Results

All the numbers below are in `results/P04/ledger.jsonl` (solver prefix
`sat_cnf_v1`) and were measured on 2026-09-23. The box has 4 cores, and
about 6 other agents were running at the same time (load average 6–7), so
the times are wall-clock, single-thread and noisy. Status labels follow
`prompts/00_VERIFICATION_PROTOCOL.md`.

### H = 2 cross-check (n = 3..40)

VERIFIED_FINITE_RESULT: CaDiCaL 1.5.3 and Glucose 4 were each run on every
n from 3 to 40.

* Both give UNSAT exactly for n = 3..10 and 12..16, and SAT for n = 11 and
  17..40. This matches Myerson–Poon–Simpson and the other components.
* `verifiers/p04_verify.py` accepted all 26 + 26 SAT models.
* Every UNSAT answer has a proof that `drat_fwd` verified (DRAT from
  CaDiCaL, DRUP from Glucose).

Counting by blocking clauses (`tests/p04/test_sat.py`) gives these numbers of
covers:

| n | 11 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 |
|---|---|---|---|---|---|---|---|---|---|
| covers | 2 | 4 | 6 | 18 | 14 | 26 | 84 | 88 | 46 |

They are equal to the counts from `bruteforce_count.py`,
`cpsat_v1_enumerate` and `dlx.c/inc` in the ledger. The counts agree across
three encodings and two back ends. No palindromic cover occurs for these n.

### H = 3 (P04)

VERIFIED_FINITE_RESULT, with two caveats. First, it depends on the encoding
being correct (see the tests). Second, the checker is our own: `drat-trim`
was not available.

There is **no H = 3 cover for any n ≤ 84.** Every n in 1..84 has an UNSAT
answer backed by a DRAT proof that `drat_fwd` verified:

* **n = 1..4.** There is no candidate class, so the CNF is trivially UNSAT.
* **n = 5..80.** CaDiCaL 1.5.3 was run with pairwise encodings and **no
  symmetry breaking and no lane restriction**, so the result is
  unconditional. The proofs needed no RAT lemmas. The total was 166 s of
  solving and 222 s of proof checking.
* **n = 5..72.** Glucose 4 was run as well, and every run gave UNSAT with a
  verified DRUP proof. This is a second opinion from a different back end.
* **n = 81..84.** These runs used `--cnc 3 --sym-depth 200`: incremental
  cube-and-conquer with the full reflection lex-leader. The stitched proofs
  were VERIFIED. These four results also rely on the reflection argument in
  the section on symmetry breaking above.

No run ended SAT, UNKNOWN or ERROR, so no candidate was found. The DLX
component has independently reached n ≤ 113 (fast mode; see the ledger), and this component agrees
wherever the two overlap.

### Timings (seconds, 1 thread)

"plain" is CaDiCaL 1.5.3 with pairwise encodings and no symmetry breaking.

| n | plain | DRAT check | proof size | cnc3 | cnc3 + full sym | CP-SAT (ledger) | DLX inc (ledger) |
|---|---|---|---|---|---|---|---|
| 60 | 0.18 | 0.14 | 0.55 MB | | | | 0.002 |
| 70 | 2.5 | 3.0 | 10 MB | | | | 0.05 |
| 72 | 3.4 | 3.0 | 10 MB | | | 6.5 | 0.10 |
| 74 | 6.8 | 7.9 | 21 MB | | | | 0.14 |
| 76 | 11.2 | 14.6 | 37 MB | 6.8 | 5.8 | 19.1 | 0.25 |
| 78 | 22.8 | 32.3 | 59 MB | | | | 0.41 |
| 80 | 48.7 | 67.1 | 109 MB | 23.4 | 19.5 | 49.6 (27 on 4 threads) | 0.55 |
| 81 | | | | | 19.8 (check 19.6, 27 MB) | | 1.1 |
| 82 | | | | | 26.9 (check 28.3, 39 MB) | | 1.3 |
| 83 | | | | | 32.4 (check 38.9, 50 MB) | | 1.5 |
| 84 | | | | | 45.6 (check 64.1, 66 MB) | | 2.1 |

The CP-SAT times are single-thread `cpsat_v1` runs without symmetry
breaking; the task context also reported about 27 s on 4 threads at n=80.

From these timings:

* Plain CaDiCaL takes about the same time as single-thread CP-SAT: faster at
  n=72..76 and about equal at n=80.
* `--cnc 3` is about 2x faster than plain, and adding the symmetry breaking
  gives about 2.5x.
* The DLX solver with probing is 50–100x faster than any CDCL setup here. The
  SAT component is therefore a **confirmation tool, not a frontier tool**.
* From n=66 to 80, the number of conflicts grows by about 1.26x per unit of
  n, so it doubles roughly every 3 n.
* A forward DRAT check costs 1–1.5x the solve time.

Extrapolating, `--cnc 3` with full symmetry breaking should need about 1–2
min per n around n=86 and about 10 min around n=93, plus the proof check.

**Encodings.** Tested at n=68 with CaDiCaL 1.5.3 and pairwise `--amo`.
Pairwise `--eo` was the fastest:

| `--eo` | seconds |
|---|---|
| pairwise | 1.28 |
| bitwise | 1.56 |
| totalizer | 1.91 |
| mtotalizer | 1.91 |
| ladder | 1.98 |
| seqcounter | 2.01 |
| cardnetwrk | 2.38 |

**Back ends.** Tested at n=74, without symmetry breaking and with
`--sym-depth 2`:

| back end | sym 0 | sym 2 |
|---|---|---|
| CaDiCaL 1.9.5 | 5.6 | 3.8 |
| CaDiCaL 1.5.3 | 6.1 | 3.8 |
| Glucose 4 | 8.5 | 6.6 |
| Kissat 4.0.4 | 11.4 | 8.3 |

**Symmetry depth.** Tested at n=76 with CaDiCaL 1.5.3:

| `--sym-depth` | 0 | 1 | 3 | 6 | 38 (full) |
|---|---|---|---|---|---|
| seconds | 11.2 | 9.5 | 8.0 | 7.2 | 7.0 |

**Cube-and-conquer depth.** At n=82 with full symmetry breaking, depths 2,
3 and 4 took 26.3, 26.9 and 26.0 s.

## Known limitations

* The proof checker is our own, about 320 lines of C. It is tested on
  genuine and corrupted proofs, but it is not a certified checker such as
  `cake_lpr`. For a publication-grade claim, re-check the proofs with
  `drat-trim` (backward mode, core extraction) on a machine that has it.
  The CNFs can be rebuilt with `sat_solver.py dimacs`, and the SHA-256 of
  every CNF and proof is in the ledger.
* The encoding is trusted as follows:
  * candidate enumeration is compared with a brute force over residues;
  * H=2 and H=3 statuses are compared with a definition-level DFS for small n;
  * H=2 counts are compared with three other solvers;
  * the reflection symmetry is tested by enumeration.

  The CNF is not formally verified.
* `--sym-depth` and `--cnc` answer SAT/UNSAT only, not counts.
* `--exclude-moduli` results are conditional.
* The Glucose back end cannot give checked proofs together with `--cnc`.
* Finite search cannot decide P04: these results say nothing about n > 84.
