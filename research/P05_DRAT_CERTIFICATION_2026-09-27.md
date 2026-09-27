# P05: DRAT certification of the non-existence side (2026-09-27)

**Scope.** This note is supplementary. It changes nothing in the frozen P05 expert-review package, the Main Theorem, its
wording or its only computational input (H351). The two statements certified here are not used in the proof of the
Main Theorem or of Theorem M3. They are used only in the candidate characterisation
(`research/P05_M3_THEOREM.md` §6.4) and in the remarks on why the base ranges start where they do.

## 1. What is certified

Definitions are those of `research/P05_M3_THEOREM.md` §1. **M3(n)** is the set of IRDCS of length n in which every
modulus is divisible by 3. **N3(a)** is the set of IRDCS of length a in which no modulus is divisible by 3; modulus 2
is allowed.

| statement | new label | evidence |
|---|---|---|
| **(F)** M3(n) = ∅ for 3 ≤ n ≤ 97 and n = 108 | **`DRAT_CERTIFIED_FINITE_RESULT`** (encoding trusted; see §4) | 96 CNFs, each UNSAT with a CaDiCaL 3.0.0 DRAT proof that drat-trim reports as `s VERIFIED` |
| **N3(a) = ∅ for 2 ≤ a ≤ 33, a = 35 and a = 40** | **`DRAT_CERTIFIED_FINITE_RESULT`** (encoding trusted; see §4) | 34 CNFs, same method |

For n ≤ 2 there is nothing to check: a class with two hits needs a + m ≤ n with a ≥ 1 and m ≥ 2. So M3(n) = ∅ now
holds with certificates for every n ≤ 97 and for n = 108. N3(a) = ∅ holds for every a ≤ 40 except a = 34 and
36 ≤ a ≤ 39. Those five lengths were run as controls, and the solver found N3 covers there, as expected (§3).

Together with Theorem M3, this gives the candidate characterisation "M3(n) ≠ ∅ exactly when n ≥ 98 and n ≠ 108". Its
"⇒" direction is now DRAT-certified, not just a `TWO_SOLVER_FINITE_RESULT`. The "⇐" direction still rests on (H) and
on the proof, which awaits human review. The characterisation remains a candidate for that reason only.

**No discrepancy.** Every instance expected to be UNSAT was UNSAT, and drat-trim verified every proof. Every instance
expected to be SAT was SAT. No SAT result appeared where UNSAT was expected.

## 2. Method

* **Encoder** (`scripts/p05/drat/p05_cnf.py`). There is one variable per admissible class (a, m): the family allows m,
  1 ≤ a ≤ m, and a + m ≤ n (at least two hits). For each point x there is an at-least-one clause over the classes
  containing x, followed by pairwise at-most-one clauses. For each modulus m there are pairwise at-most-one clauses.
  There are no auxiliary variables and no symmetry breaking.
  * The script reconstructs audit A4's lost `m3_sat_own.py` byte for byte. Its M3, n = 108 CNF has SHA-256
    `8837513649522c739d5e6d14e5632e64b220de1cf0b1c57c59aa6fd40fbe4a98`, with 972 variables and 55 089 clauses, exactly
    as cited in `research/P05_M3_THEOREM.md` §6.2.
  * The earlier A4 re-run proofs (`a4/run3/`) are lost (`take2/T2-R05_irdcs-min-modulus-3/AUDIT.md`, G2). This run
    regenerated them from scratch on the same CNF.
* **Solver.** CaDiCaL 3.0.0 (git `7b99c07f0bca`, tag `rel-3.0.0`), run as `cadical -q --unsat CNF PROOF`. It writes a
  binary DRAT proof.
* **Checker.** drat-trim (git `2e3b2dc0ecf9`, github.com/marijnheule/drat-trim), default backward mode, timeout
  40 000 s. Its output line `s VERIFIED` is recorded per instance.
* **Trivial instances.** For M3 at n = 3, 4, 5 and N3 at a = 2, 3, some point has no admissible class, so the CNF
  contains the empty clause. drat-trim reports "trivial UNSAT". These rows are marked in the manifest.
* **Parallelism.** 2 jobs on 2 cores, run on 2026-09-27 between 01:00 and 01:19 UTC.
* **CPU time.**
  * M3: 605 s solving and 988 s checking in total. n = 108 alone took 407 s to solve and 668 s to check, with a
    586 MB proof. n = 97 took 37 s and 50 s, with a 68 MB proof.
  * N3: under 5 s in total. The largest proof is for a = 40: 835 kB, 0.96 s to check.
* **Second solver on n = 108.** Kissat 4.0.4 (git `8af8e56f174b`) solved the same CNF, and drat-trim checked its DRAT
  proof.
  * Kissat solved it (UNSAT) in 486 s with a 1.08 GB binary DRAT proof (SHA-256 `97a50468bd71…`).
  * drat-trim reported `s VERIFIED` in 937 s. This proof is not archived.
  * So n = 108, the one length without a SAT-free argument, has DRAT proofs from two different solvers, each checked by
    drat-trim.
* **Reproduction.** The one-command script `bash scripts/p05/drat/run.sh` was then run from scratch with 1 job
  (02:00–02:12 UTC for the certification part). It passed all sanity checks and produced a manifest identical to the
  committed one in every CNF hash, status and drat-trim result. CaDiCaL was deterministic here: all proof SHA-256
  values were identical too, and the n = 108 proof was again 586 392 280 bytes and again VERIFIED.

## 3. Sanity checks of the encoding (`results/P05/drat/sanity.json`)

The encoder is the thing being certified, so the run checks it three ways. All checks passed.

1. **Exact model sets against brute force.** An independent enumerator (`brute_force`) branches on the least
   uncovered point and does not use the CNF. For each small instance, the check computes the set of all CNF models
   (CaDiCaL solve-and-block loop) and requires it to equal the brute-force set. Each brute-force cover must also
   satisfy every clause and pass a literal definition check. This was done 84 times:
   * family ANY (all moduli ≥ 2) for 1 ≤ n ≤ 24;
   * M3 and N3 for 1 ≤ n ≤ 30.

   For ANY, the counts are 2 at n = 11; 4, 6, 18, 14, 26, 84, 88 and 46 at n = 17..24; and 0 elsewhere. They equal
   OEIS A123298 as quoted in `research/P05_M3_THEOREM.md` §6.3. The M3 and N3 encodings differ from ANY only by the
   modulus predicate.
2. **Positive controls.** The known SAT lengths gave SAT, and each decoded cover was accepted by this directory's
   literal checker and by `src/p05/families.definition_check`:
   * M3 at n = 98..107, 109 and 110;
   * N3 at a = 34, 36..39, 41 and 42 (a = 34 and 36..39 also appear as rows in the manifest).
3. **Mutation controls.** Six UNSAT instances were mutated: M3 at n = 50, 97, 108 and N3 at a = 20, 35, 40.
   * Dropping the distinct-moduli constraints gave SAT in every case. So did dropping the per-point at-most-one
     constraints. Each decoded model violated the dropped property; that is, it was not a genuine cover.
   * Relaxing the family to ANY gave SAT with a genuine cover wherever n ≥ 17.

   So the UNSAT answers depend on the constraints that encode the definition.

## 4. What is trusted, and limitations

* **Trusted: the CNF encodes the statement.** DRAT certifies only "this CNF is unsatisfiable". The step from that
  to "M3(n) = ∅" relies on the encoder, which is 30 lines of Python, together with the reduction argument in the
  `p05_cnf.py` docstring. The argument restricts to 1 ≤ a ≤ m (least representatives) and a + m ≤ n (at least two
  hits).
  * The encoder was checked exhaustively only for n ≤ 24 (ANY) and n ≤ 30 (M3, N3). The encoder is uniform in n, but
    no independent check covers the larger n.
  * A human should read `classes` and `encode`, which take about 30 lines.
* **Trusted: the tools.** The run trusts drat-trim, the DRAT checker, which has no formally verified checker such as
  cake_lpr behind it here. It also trusts the Python that computes the CNF hashes and the build of drat-trim.
* **Proof files are not all archived.**
  * The repository keeps 92 small proofs (xz-compressed, 1.5 MB in total): M3 for n = 3..60 and every N3 instance.
    Re-check them with `python3 scripts/p05/drat/p05_certify.py check-archived` (with `DRAT_TRIM` set). This command
    regenerates each CNF, compares the CNF and proof hashes with the manifest, and reruns drat-trim.
  * The larger proofs (up to 586 MB for n = 108) are not committed. Their SHA-256 values are in the manifest, but a
    fresh CaDiCaL run may produce a different proof. They are reproduced, not archived, by `scripts/p05/drat/run.sh`,
    which takes about 20 minutes on 2 cores.
* **Independence.** The encoder, the brute force and this note were written by an agent (same-LLM caveat). The
  structurally different SAT-free lane-mask method (A4, n ≤ 97) and the hand proof for n ≤ 49 remain as independent
  evidence. They were not re-run here.

## 5. Files

| path | contents |
|---|---|
| `scripts/p05/drat/p05_cnf.py` | encoder, brute-force enumerator, literal checker |
| `scripts/p05/drat/p05_certify.py` | subcommands `sanity`, `certify` and `check-archived` |
| `scripts/p05/drat/run.sh` | one command: builds CaDiCaL and drat-trim at the pinned commits, then runs sanity and certification |
| `results/P05/drat/manifest.csv` | 135 rows: 130 UNSAT and 5 SAT controls. Columns: family, n, vars, clauses, CNF bytes and SHA-256, status, solver and version, solve time, proof format, bytes and SHA-256, xz bytes, drat-trim result and version, check time, note, UTC |
| `results/P05/drat/sanity.json` | encoder sanity report (§3) |
| `results/P05/drat/proofs/*.drat.xz` | 92 archived proofs (M3 n = 3..60, N3 all) |

## 6. Independent re-check (scheduled run, 2026-09-27 ~04:10 UTC)

A later session re-checked PR #100 before merging it:

* `check-archived` was re-run with drat-trim built from scratch at the pinned commit `2e3b2dc`. Result: **92 archived
  proofs, 0 failed.**
* **SAT-free cross-check of the encoder for n > 30.** `scripts/p05/drat/independent_backtrack_check.c` is a new
  60-line C backtracker. It shares no code with `p05_cnf.py`. It branches on the least uncovered point x, which forces
  the class (m, x) with m ≥ x and x + m ≤ n. Run as `./a.out 3 55 1` (M3), it reports **no M3 cover for every
  n = 3..55**. That agrees with the DRAT results and extends the encoder cross-check from n ≤ 30 to n ≤ 55. Run as
  `./a.out 10 20 0` (unrestricted), it finds IRDCS exactly at n = 11 and 17–20 (none at 10 or 12–16), which matches the brute-force
  existence pattern in `results/P05/drat/sanity.json`. The run for n = 56..97 was stopped at the 5-minute budget; the node count grows about 1.6× per step.
