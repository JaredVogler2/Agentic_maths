# P04 adversarial review: CP-SAT model and certificate verifiers

**Date:** 2026-09-23 (review done against HEAD `dd5a6fc`, OR-Tools 9.15.6755, gcc 13.3, Python 3.11)
**Scope:**
(a) `src/p04/candidates.py`, `src/p04/cpsat_solver.py`, `src/p04/README.md`, `tests/p04/test_cpsat.py`;
(b) `verifiers/p04_verify.py`, `verifiers/p04_verify.c`, `tests/p04/test_verifiers.py`, corpus `tests/p04/data/`.
**New test file:** `tests/p04/test_cpsat_verifier_review.py` (26 tests, about 45 s to 2 min on one core,
writes only to `/tmp/p04_cv_review/`).
**Result of the existing suites (re-run):** `tests/p04/test_cpsat.py` 20/20 OK;
`tests/p04/test_verifiers.py --quick` ALL PASSED.

## Verdict

**I found no soundness bug.** Nothing here can turn a feasible `n` into a recorded UNSAT, and
nothing can turn a wrong certificate into an ACCEPT.

* **CP-SAT, H = 3, n <= 80: trustworthy.** The ledger has CP-SAT UNSAT lines for every
  `n = 1..80`.
  * `n = 1..70, 72, 76, 80` have **unconditional** lines, run on the plain model with no lane
    exclusion, no symmetry, no assumption and default CP-SAT parameters.
  * `n = 71, 73, 74, 75, 77, 78, 79` are recorded **only** with `--exclude-small-lanes
    --symmetry`. The note on those lines carries an `ASSUMPTION` covering `n <= 70` (or
    `<= 40`), and that assumption is itself covered by the unconditional lines. I re-derived
    both options below and they are sound.
  * This review also re-ran those seven `n` on the **plain unconditional model**. All seven
    came back INFEASIBLE (numbers in §5). They are **not** in the ledger: I was not allowed to
    write there, but the lines can be added.
* **The model is the definition, exactly.** I parsed the CP-SAT proto for H = 2 and 3, n = 1..45,
  64 and 80. It contains:
  * one `ExactlyOne` row per `x` whose literal set equals `{(a, m) : x ∈ S(a, m)}`, where the
    classes are derived independently by looping over all residues `0..m-1`;
  * one `AtMostOne` per modulus that has more than one class;
  * nothing else.

  A point with no class gets an empty clause, and the instance is INFEASIBLE. Such a point is
  never dropped.
* **The verifiers are correct and agree.** On every corpus file, and on 47 new hostile files,
  both verifiers accept exactly when the definition holds. The only exceptions are cases where
  Python's `json` module is more permissive than the C parser. In those cases C answers
  MALFORMED, never a wrong ACCEPT, and never for H = 3.
  * All 14 C source mutants are killed. Two of them are killed only by the new hostile cases,
    not by the existing corpus.
  * All 5 non-equivalent Python mutants are killed.
  * The ASan/UBSan build is clean on everything.
* **The known Python traceback issue does not matter for any claim.** On malformed JSON the
  Python verifier exits with a traceback (exit 1). That can never be read as ACCEPT:
  * every consumer requires exit 0, and `cpsat_solver` also requires stdout to start with
    `ACCEPT`;
  * all recorded P04 claims are UNSAT claims, and the verifier has no role in any of them.
* **One low-severity provenance defect (D1), with a failing test and a patch.**
  `ledger_unsat_set()` (which `--resume` uses) treats UNSAT lines that depend on an unchecked
  `--assume-unsat-upto K` as established. **No recorded claim is affected.** The only such
  lines use `K = 70` or lane lengths `<= 40`, and all of those are proven unconditionally.

## 1. Candidate generation (`candidates.py`)

* `generate_candidates(n, H)` equals an independent brute force over all residues `r = 0..m-1`,
  `m = 2..n`, for H = 2, 3, 4 and n = 1..100 (test), and for n = 1..130 (one-off). The comparison
  covers every class and its exact point set, with no duplicates.
* Boundaries I tested explicitly:
  * `a + (H-1)m = n` is included, `= n+1` is excluded (`(2,4)` versus `(3,4)` at n = 10);
  * `a = m` (residue 0) is included (`(3,3)` at n = 9, absent at n = 8);
  * the largest modulus is `floor((n-1)/(H-1))` and is attained by `(1, M)`;
  * there are no classes for `n <= 4` (H = 3); the only class at n = 5 is `(1,2)`;
  * `m = 1` is never generated, even with `min_modulus = 0`.
* Normalisation to `1 <= a <= m` puts the congruences that meet `[1, n]` in bijection with the
  candidates. Congruences with fewer than `H` hits can never appear in a cover.

## 2. Model, statuses, split and cube handling (`cpsat_solver.py`)

| check | result |
|---|---|
| proto of the base model = definition (rows, AMO groups, no other constraints), H = 2, 3, n = 1..45, 64, 80 | identical |
| uncoverable point, e.g. n = 1..5 (H = 3), `--exclude-small-lanes` at n = 9, `min_modulus = 6` at n = 13, cube `(1,11)` at n = 11 | `AddBoolOr([])` emitted; CP-SAT INFEASIBLE in both solve and enumerate mode (OR-Tools 9.15 treats the empty clause as false) |
| `STATUS_MAP`: which CP-SAT status maps to UNSAT | only `INFEASIBLE`; `UNKNOWN`, `MODEL_INVALID`, `FEASIBLE`, `OPTIMAL` and anything unknown map to something else |
| single cube (`--first-modulus`) | always UNKNOWN with a `PARTIAL` note; never enters `ledger_unsat_set` |
| `solve_n_split` with one cube faked as UNKNOWN, as ERROR, or lost (exception) | never UNSAT; no UNSAT ledger line |
| `first_modulus_cubes(n)` = moduli M with `(1, M)` a class | equal to the independent set; cubes partition the covers (existing test) |
| time-limited solve or enumerate (1 ms, n = 74) | UNKNOWN, unless CP-SAT really returned INFEASIBLE |
| enumerate stopped by `--max-solutions` | `complete = False` |
| restricted runs (`min_modulus > 2`, `max_modulus`), cube lines, incomplete enumerations | never used as lane prerequisites and never returned by `ledger_unsat_set` |

`--redundant` (hits, count, prefix, suffix, used, starts): each is a sum of exact-cover rows, a
consequence of `|S| >= H`, or a functionally determined auxiliary variable. I enumerated with
each kind alone and with all six together at n = 21, 22 (H = 2). The solution sets were
identical to the independent enumerator.

## 3. `--symmetry` (reflection lex-leader)

The proof in the README is correct. `R(x) = n+1-x` maps classes to classes of the same modulus
and hit count, so `u(RK) = v(K)`. The reified chain `lt_i <-> u_i < v_i`,
`eq_i <-> eq_{i-1} & !lt_i`, `eq_{i-1} -> u_i <= v_i` encodes `u <=_lex v` exactly, and all
auxiliary variables are determined, so no solution is lost beyond the lex condition.

I checked this by exact enumeration with `symmetry_level = 0`:

* n = 22, 23, 24 at depths 1, 2, 4 and 1000 (clamped to n/2). The kept set equals
  `{K : u(K) <=_lex v(K)}` from the independent enumerator, and every cover or its mirror
  survives. The existing test covers n <= 21.
* Symmetry together with every first-modulus cube and with `--redundant hits used starts`: the
  union over cubes equals the set of covers with `mod(1) <= mod(n)`. This matters because split
  and symmetry are used together.
* Symmetry on top of CP-SAT's own presolve symmetry detection (default `symmetry_level`), for
  H = 2, n = 12..16 and 23..28: the SAT/UNSAT decision matches the reference. CP-SAT computes its
  symmetry group on the model after our lex constraints are added, so the two cannot conflict.

## 4. `--exclude-small-lanes` (lane lemma), H = 3

**Lemma.** `A = (a, m)` and `B = (b, m')` are classes of an exact cover, `g = gcd(m, m')`. If
`|B| >= m/g` then `a ≢ b (mod g)`.

*Proof check.* The points `b + j m'`, `j < m/g`, lie in `B` because `b` is B's least element and
`|B| >= m/g`. They are pairwise incongruent mod `m` and all `≡ b (mod g)`, so they meet all `m/g`
residue classes mod `m` that are `≡ b (mod g)`. If `a ≡ b (mod g)`, one of them is `≡ a (mod m)`.
`A` covers every such point of `[1, n]`, which contradicts exactness. The proof is correct.

* **p = 2 or 3, H = 3.** `|B| >= 3 >= p` and `g = 1` for `p ∤ m'`, so every other modulus is a
  multiple of p. Because moduli are distinct, every other modulus is at least `2p`.
* **Reduction to lanes.** Each lane not covered by `A`, restricted and rescaled, is an H = 3
  cover of length `ceil((n-r+1)/p) < n` with distinct moduli `>= 2`. The code requires **every**
  lane length for **both** primes to be proven infeasible, which is stronger than needed and
  therefore sound.
* **`small_lane_prerequisites(n, 3)`** equals the brute-force lane lengths for n = 1..200.
* **Empirical check.** On all *relaxed* H = 3 covers (repeated moduli allowed, n = 6..28):
  * whenever 2 or 3 is used, every modulus is a multiple of it;
  * every other lane, rescaled, is an exact cover with at least 3 hits per class.
* **Why H = 2 is refused.** For H = 2 the p = 3 statement is false: the n = 11 cover uses moduli
  3, 4 and 5. `build_model` raises for H < 3, as it should.
* **Guard.**
  * `solve_n` and `solve_n_split` raise `RuntimeError` when no, partial or insufficient
    prerequisites are given, and write no ledger line.
  * `sweep` drops the option (note `DROPPED`) when prerequisites are missing.
  * `enumerate_n` refuses the option.
* **Ledger audit.** Every recorded conditional cpsat UNSAT lists exactly
  `small_lane_prerequisites(n, 3)` of the current code. Each listed length has an unconditional
  plain cpsat UNSAT line (test `test_recorded_conditional_lines_are_backed_by_unconditional_ones`).
* **Code provenance.** Between the commits recorded in those ledger lines (`755cf17`, `bc52626`,
  `8d967ec`, `a32419a`, `61a60e3`, `e2147ff`) and HEAD, the only change to `build_model` and the
  lane helpers is the addition of the `used`/`starts` redundant kinds. I reproduced n = 70
  (plain), 71 and 73 (`--exclude-small-lanes --symmetry`) with the current code: all
  INFEASIBLE.

## 5. Unconditional re-runs of the conditional n (this review; not in the ledger)

Plain model, 1 worker, default parameters, `ledger=None`, HEAD `dd5a6fc`:

| n | status | seconds | conflicts |
|---|---|---|---|
| 71 | INFEASIBLE | 4.932 | 51744 |
| 73 | INFEASIBLE | 7.319 | 79633 |
| 74 | INFEASIBLE | 9.536 | 94936 |
| 75 | INFEASIBLE | 12.983 | 118620 |
| 77 | INFEASIBLE | 25.011 | 201517 |
| 78 | INFEASIBLE | 35.552 | 265054 |
| 79 | INFEASIBLE | 44.953 | 328157 |

These make CP-SAT's `n <= 80` independent of the lane lemma and of the explicit symmetry
breaking. If the ledger owner wants them recorded, the command is:
`python3 -m src.p04.cpsat_solver --n N --min-hits 3 --threads 1` (it appends one `cpsat_v1` line).

## 6. Enumeration counts

* H = 2, n = 1..24: `enumerate_n` gives **exactly the same solution sets** as an independent
  bitmask exact-cover enumerator written for this review. The counts also equal
  `data/p04/bruteforce_counts.json`:
  `0 (n <= 10), 2, 0×5, 4, 6, 18, 14, 26, 84, 88, 46`.
* One-off: the independent enumerator also reproduces the table for n = 25..28
  (`176, 380, 812, 844`), so the whole finished H = 2 table is confirmed.
* H = 3: enumeration is empty and complete for n = 1..36.

## 7. Verifiers

### 7.1 Acceptance condition, re-derived

A certificate is accepted iff all of the following hold:

* `n >= 1` and the class list is non-empty;
* every modulus is an integer `>= 2`, and the moduli are pairwise distinct;
* every `x ∈ [1, n]` lies in exactly one `{x : x ≡ a_i (mod m_i)}`;
* every class has at least `H` points in `[1, n]`.

Both implementations check exactly this.

* **Python** loops over each `x` and each class with exact integers.
* **C:**
  * reduces each residue with `a % m` plus a sign fix, giving the least member in `[1, m]`;
  * walks each class over a bitset, with the overflow-safe step test `m > n - x`;
  * finds duplicate moduli by sorting;
  * checks the closed-form hit count and the covered/overlap/uncovered totals as internal
    consistency checks.

The dossier lists `1 <= m_1`, but `m = 1` only admits the trivial single-class cover, so
`m >= 2`, as in the task statement and both verifiers, is the intended reading.

### 7.2 Hostile certificates (47 files, H = 0..3; all pass in both verifiers)

* **Residues:** the n = 11 cover rewritten as `a - 7m`, `a + 5m`, `a mod m`, `(a mod m) - m`,
  the largest and the smallest int64 representative, `-0`. The residue-0 class is written as
  `0, 3, -3, 9, -300`.
* **Single violations at the ends:**
  * overlap only at `x = 1`, and only at `x = n` (also with a negative residue);
  * uncovered only at `x = 1`, and only at `x = n`.
* **Duplicate moduli:** the same class in two forms, different residues, and four classes of
  modulus 4.
* **Bad and huge moduli:**
  * modulus 1 alone, and modulus 1 added to a valid cover (the junk `m = 1` class is the only
    violation);
  * modulus 0 and negative moduli;
  * `m = 2^63-1` with `a = 2^63-1` or `a = -2^63`;
  * accept/reject pairs at `H = 0/1` with `m = 2^63-1`.
* **`n` edge cases:** `n = 0` or negative with a non-empty class list at `H = 0`; an empty class
  list at `H = 0`.
* **Hit-count boundary:** the n = 17 cover is accepted at `H <= 2` and rejected at `H = 3`.
* **JSON:**
  * keys written with `\u` escapes (accepted);
  * CR/LF/tab whitespace;
  * a duplicate key hidden behind an escape (`"n"`);
  * `+11`, hex, `Infinity`, `30e-1`, `n = 2^63`, `n = 10^9+1`;
  * `{}`, null or string `classes`, a nested pair, a NUL byte, a lone-surrogate key.

**C verdicts.** Everything that is not a well-formed 64-bit certificate is MALFORMED (exit 2).
Everything else gets the reference category.

**Python verdicts.** Python accepts exactly when the reference does, with two exceptions, both in
the "Python more permissive, C refuses" direction and neither at H = 3:

* a duplicate key (Python keeps the last value; already documented in the manifest);
* **new:** a lone surrogate `"\ud800"` in an ignored key.

### 7.3 Corpus agreement

Every file in `tests/p04/data/` was run at H = 1, 2, 3.

* The C categories equal the manifest.
* The Python acceptance equals the C acceptance on all files except the four documented
  `diff_*` files. On those, at H = 1 and 2, Python accepts and C says MALFORMED; at H = 3 both
  reject.
* `bad_n_overflow.json` is C-only: the Python verifier would loop up to 2^64 (see O3).

### 7.4 Mutation testing

**C source mutants.** I built 14 mutants of `p04_verify.c` in `/tmp/p04_cv_review/verifiers/`
and ran each on the corpus plus the hostile set (355 file × H cases). **All were killed.**

| mutant | killed by (count) | false ACCEPTs it produces |
|---|---|---|
| residue sign fix removed | 36 (crash on negative residue) | 0 |
| residue 0 gives least member 0 instead of m | 168 | 0 |
| walk `x < n` | 181 | 0 |
| duplicate scan skips the first sorted pair | 9 | 9 (e.g. `neg_dup_modulus`) |
| hit threshold `< H-1` | 36 | 36 (every H = 2 cover at H = 3) |
| overlap not reported | 8 | 8 |
| **modulus 1 allowed in the check** | **3, only hostile `neg_m1_plus_cover`** | 3 |
| duplicate-key check removed | 6 | 3 |
| fraction parsed as integer | 9 | 6 |
| `INT64_MAX` treated as overflow | 31 | 0 |
| overlapping points not counted as hits | 25 | 0 |
| uncovered scan misses `x = n` | 38 | 0 |
| **`n = 0` allowed** | **1, only hostile `neg_n0_nonempty_H0` at H = 0** | 1 |
| ACCEPT despite reasons | 132 | 132 |

The two bold mutants survive the existing corpus. The m < 2 test sits in three places, and only
the "report" one is load-bearing when the `m = 1` class is redundant. I recommend adding
`neg_m1_plus_cover` to `tests/p04/data/`.

**Python mutants.** Six Python-verifier mutants: `!= 1` changed to `> 1`, duplicate check
removed, `h < H-1`, `m < 1`, `n < 0`, and an empty-list check.

* The first five are killed.
* The empty-list mutant is **equivalent**: `x = 1` is then uncovered anyway. It was dropped from
  the test. The C `r == 0` check is likewise redundant.

**Sanitizer build.** The ASan/UBSan build of the unmodified C verifier gives the expected
category on all 355 cases.

### 7.5 The Python traceback on malformed JSON: does it matter?

No. On malformed JSON, a missing key, or a non-list `classes`, `p04_verify.py` raises. The
process exits 1 (the REJECT code) with a traceback on stderr.

* **No consumer can read this as acceptance.** `cpsat_solver.verify_certificate_subprocess`
  requires `returncode == 0` **and** stdout starting with `ACCEPT`. `run_frontier.verify_both`,
  `construct/save_certs.verify` and the test harnesses require `returncode == 0`. Python exits 0
  only on the ACCEPT path.
* **The only possible effect is spurious.** A malformed certificate is reported as REJECT
  rather than MALFORMED. Certificates written by `json.dump` in the solvers are never malformed.
* **No recorded P04 claim uses the verifier.** They are all UNSAT claims.

Recommendation (cosmetic, for parity with the C verifier):

* wrap parsing and schema in `try/except` and exit 2 with `MALFORMED`;
* use `object_pairs_hook` to refuse duplicate keys;
* use `parse_constant` to refuse `NaN`/`Infinity`.

## 8. Findings

### D1 (low; provenance, not soundness): `ledger_unsat_set` trusts ASSUMPTION-conditioned lines

**Where.** `src/p04/cpsat_solver.py`, `ledger_unsat_set`. It skips notes containing `PARTIAL` or
`RESTRICTED`, but not `ASSUMPTION`.

**How it bites.** A line produced by
`--exclude-small-lanes --assume-unsat-upto K` (note:
`ASSUMPTION: no H=3 cover for n<=K (--assume-unsat-upto)`) is returned as established UNSAT.
`--resume` then does two things with it:

1. skips that `n` as done;
2. uses it as a lane prerequisite for larger `n`.

Lines derived that way carry only `lane prerequisites [...] taken from earlier cpsat_v1 UNSAT
ledger lines (--resume)`. The unchecked assumption is still traceable by following those lines
back, but it is no longer stated.

**Failing test.** `TestKnownDefects.test_resume_does_not_launder_assume_unsat_upto`. It is
expectedFailure by default and a plain FAIL with `P04_REVIEW_STRICT=1`. It runs `sweep(30, 30,
--exclude-small-lanes, assume_unsat_upto=29)` on an empty ledger, then asserts that 30 is not in
`ledger_unsat_set`. Current output: `AssertionError: 30 unexpectedly found in {30}`.

**Proposed minimal patch:**

```diff
@@ def ledger_unsat_set(ledger: Optional[Path], min_hits: int) -> Set[int]:
-            if "PARTIAL" in str(rec.get("note", "")) or "RESTRICTED" in str(rec.get("note", "")):
+            note = str(rec.get("note", ""))
+            if "PARTIAL" in note or "RESTRICTED" in note or "ASSUMPTION" in note:
                 continue
```

A more precise alternative: record `assume_unsat_upto` in `params`, and accept such a line only
if `{1..K}` is itself established.

**Effect on recorded claims: none.** The only ASSUMPTION lines in the ledger are cpsat
`n = 71..80`, and their assumptions are `n <= 70` and lane lengths `<= 40`. Every `n <= 70` has
an unconditional plain cpsat UNSAT line, and so do `n = 72, 76, 80`. With the patch, `--resume`
would re-run `71, 73, 74, 75, 77, 78, 79`. §5 shows those are INFEASIBLE unconditionally.

### Observations (no action needed for any claim)

* **O1.** New Python/C difference: Python accepts a lone surrogate `\ud800` in an ignored key;
  C refuses. It is in the permissive direction only. Add it to `known_differences`.
* **O2.** Two C mutants are killed only by the new hostile cases (§7.4). Add `neg_m1_plus_cover`
  (and optionally `neg_n0_nonempty_H0` with H = 0) to the corpus.
* **O3.** The Python verifier costs `O(n·r)` and keeps one reason per uncovered `x`. On huge `n`
  (e.g. `bad_n_overflow.json`, or `n = 10^9`) it effectively hangs and grows memory. The harness
  already skips it there. This is a denial of service only, never a wrong verdict.
* **O4.** CP-SAT ledger lines for `n <= 70` carry `git_commit 71f46098`, the dossier commit, so
  they came from an uncommitted working tree. `build_model` at every later recorded commit is
  identical to HEAD apart from additive redundant kinds, and n = 70 reproduces. I see no concern.
* **O5.** The README's benchmark note "adding `--symmetry` hurts" is consistent with its ledger
  lines. It does not affect soundness.

## 9. Reproduce

    python3 tests/p04/test_cpsat_verifier_review.py                 # 26 tests, OK (expected failures=1)
    P04_REVIEW_STRICT=1 python3 tests/p04/test_cpsat_verifier_review.py TestKnownDefects   # D1 fails
    python3 tests/p04/test_cpsat.py                                  # 20 tests OK
    python3 tests/p04/test_verifiers.py --quick                       # ALL PASSED
