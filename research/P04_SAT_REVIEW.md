# P04 SAT component: adversarial review

**Component:** `src/p04/sat_solver.py` (CNF encoding, pysat back ends, the embedded
forward DRAT checker `CHECKER_C`/`drat_fwd`), `src/p04/SAT_README.md`,
`tests/p04/test_sat.py`.
**Reviewer artefacts:** `tests/p04/test_sat_review.py` (16 tests, ~2 min, single thread),
scratch in `/tmp/p04_sat_review/`.
**Date:** 2026-09-23. Working tree clean at the start; no component file was modified.

## Verdict

I found **no soundness bug**. The recorded SAT-side claims hold:

* **n ≤ 80 unconditional.** Plain CaDiCaL 1.5.3 was run with pairwise encodings, no
  symmetry breaking and no restrictions. Every n has a DRAT proof that `drat_fwd`
  VERIFIED against the generated CNF. For n = 5..72 there is also a verified Glucose 4
  DRUP proof.
* **n = 81..84.** These runs used `--cnc 3 --sym-depth 200`. The stitched proofs were
  VERIFIED against the CNF, and that CNF includes the reflection lex-leader clauses. So
  these four results depend on the reflection argument as well. I re-derived that argument
  and found it sound; it is tested by enumeration.

The remaining trust sits in two places:

1. **The self-written checker.** It is small and reads correctly. I tested it against an
   independent reference checker, with adversarial proofs, and with checker copies that
   contain planted bugs; details below. `drat-trim` is still not available here, so an
   external re-check remains advisable before publication.
2. **The encoding.** For every configuration behind a claim, the CNF is identical (as a
   multiset of clauses) to one derived independently from the problem definition.

None of the 178 VERIFIED proofs in the ledger contains a RAT lemma
(`rat_lemmas = 0` in every record). So every claim is a pure RUP (DRUP) refutation, and
the checker's RAT code path is not on the critical path. It was tested anyway.

## What was checked

### 1. Encoding

| check | result |
|---|---|
| `enumerate_classes` vs. brute force over every residue `r mod m`, H = 2, 3, n = 1..59, 84, 97, 112, 120 | identical (classes and point sets) |
| Whole CNF vs. independent from-definition derivation (candidates, at-least-one per point, pairwise at-most-one per point, pairwise at-most-one per modulus, uncovered-point `(z),(¬z)`, lex-leader with `e_i` chain), compared **as a clause multiset** after mapping variables to `(a, m)` / `z` / `e_i` | identical for H=3, n=1..84 with sym 0; n=81..84 with sym 200; n ∈ {56,60,61,76} × d ∈ {1,2,3,28}; H=2, n=1..30 with sym 0 and n |
| Points with one candidate (e.g. n=5: 1,3,5 only in `(1,2)`) | forced by a unit clause in all 9 `--eo` encodings |
| Points with no candidate (n=5: 2,4; n ≤ 4: all) | `(z)` and `(¬z)` present, so the instance is trivially UNSAT |
| pysat.card encodings (`seqcounter`, `ladder`, `totalizer`, `mtotalizer`, `kmtotalizer`, `sortnetwrk`, `cardnetwrk`, `bitwise`), equals-1 and at-most-1 | projection onto the input literals is exactly "= 1" / "≤ 1" (all assignments, k ≤ 6); aux variables lie in `(top, nv]` |
| `top_id` threading (spy on `_card` inside `build_cnf`, all 81 eo×amo combinations) | each call starts at or above the previous call's top; aux ranges are disjoint; max var ≤ `nvars`; the `e_i` variables come after all card aux variables |
| All 81 eo×amo combinations | H=2 n=19 count 18; H=3 n=33 UNSAT |
| Ledger CNF hashes: all 183 H=3 `sat_cnf_v1*` records with n ≤ 84 | reproduced bit for bit by the current `build_cnf` (so the encoding has not changed since the claims) |
| Planted encoding bugs (hit-count off-by-one, residue-range off-by-one, missing ALO for single-candidate points, AMO missing for one modulus, lex direction flipped, lex guard dropped) | all 6 caught by the multiset comparison |

**Reflection symmetry (only needed for n = 81..84).** Let `R(x) = n+1−x`. `R` maps a
class mod `m` with `k` hits to a class mod `m` with `k` hits, so it maps covers to
covers. For a cover `K`, let `A = (M_K(1..d))` and `B = (M_K(n..n+1−d))`. Then `K`
satisfies `A ≤lex B` and `RK` satisfies `B ≤lex A`, so one of the two does.

Take that one and set `e_i = [prefix 1..i equal]`. Every clause of (S) is then
satisfied:

* A guard clause fires only when the prefix is equal and `M(i) > M(j)`, which
  contradicts the lex choice.
* An `e`-clause forces `e_i` only when the same class covers `i` and `j`. By (M) this is
  exactly `M(i) = M(j)`.

Positions satisfy `i ≤ ⌊n/2⌋ < j`. Hence (S) removes no orbit, and the SAT/UNSAT answer is
unchanged.

Enumeration check: for H=2, n = 25..28 (176/380/812/844 covers, equal to
`data/p04/bruteforce_counts.json`), every orbit is kept at d ∈ {1, 2, 4, n/2, 200}, and
full depth keeps exactly one cover per orbit. The existing test does the same for n ≤ 23.

### 2. Proof checker (`drat_fwd`)

Code reading (all ~320 lines):

* two-watched-literal propagation with blocking literals, and lazy removal of deleted
  watches;
* RUP by assigning the negated lemma on top of the root trail;
* RAT on the first literal as written, over all live clauses containing `¬p`;
* root-level deletions of satisfied clauses ignored (this includes every reason clause,
  so the root trail stays implied by `D`);
* tautologies dropped and duplicate literals merged;
* `VERIFIED` only on a genuine root conflict. An empty lemma can never pass RUP, because
  the root is already fully propagated.

The invariant "F SAT ⇒ D SAT" holds step by step. I found no defect.

Tests:

| test | result |
|---|---|
| **Reference checker** `REF` (Python, written from the DRAT definition, no shared code) vs. `drat_fwd` on genuine proofs (CaDiCaL 1.5.3/1.9.5 binary, Glucose text, cnc+sym stitched) | same verdict and same lemma index at which the root conflict is reached |
| **Differential mutation run** (scratch harness): 16 mutation kinds (delete lemma, flip literal, replace literal incl. fresh vars, drop literal, insert bogus clause, truncate, swap, reverse block, early empty clause, toggle add/delete, drop all deletions, delete an original clause, fresh `v`/`¬v` pair, duplicate a lemma early, multi) × 8 genuine proofs × binary+text | **3,870 checker runs, 0 disagreements** (verdict and failing-lemma index); in-test version: 40 mutations per proof |
| Same proofs and mutations against **satisfiable weakenings** (the CNF without its (M) clauses; the CNF minus a single clause, where the result is SAT) | **0 VERIFIED** (≈1,900 runs in the harness, >500 in the test) |
| Hand-made adversarial proofs: deleting a root unit or reason and then asserting its negation (the classic unit-deletion hole); RAT valid only on a non-first literal; RAT with a fresh variable followed by its negation; genuine extended-resolution definitions; empty clause claimed early; tautological lemma; duplicate literals; deletion of absent clauses; deletion of a needed clause; header clause count too large; CNF containing the empty clause; varint overflow, variable 0, oversized variable, garbage bytes, mid-step truncation | all as expected: unsound attempts → FAILED; malformed input → ERROR; genuine RAT/ER → accepted |
| Truncation at **every byte** of the small binary proofs (and 400 sampled offsets of the larger ones) | never VERIFIED unless the prefix already contains the step that closes the refutation; mid-step truncation gives ERROR; verdicts equal REF's |
| Random 1–3 byte corruptions of binary proofs | verdicts equal REF's; never VERIFIED unless the corruption lies after the refutation point |
| Garbage-collection path (normally only reached after 2^24 dead literals): checker recompiled with threshold 16 | thousands of GCs; identical verdicts on the n=50, 60, 64 (Glucose) and n=60 cnc proofs and on 480 mutated proofs |
| **Planted checker bugs** (honour deletions of root-satisfied clauses; RAT on any literal; propagate through deleted clauses; RAT check skips one clause) | every one is caught by `TestCheckerAdversarial` |

**The CNF that is checked is the generated one.** `solve_instance` writes the DIMACS file
from the same `CNFInstance` object whose clauses are passed to the solver (`run_sat`,
`run_cnc`). This happens after any cube units are appended. The ledger hash is the
comment-free text of that same object. The test parses the written file: its clauses
equal `build_cnf(...)` (plus the units), and its comment-free SHA-256 equals
`res["cnf"]["sha256"]`. The checker never sees a solver-rewritten formula. It checks the
proof against the original DIMACS.

A truncated or short CNF file can only drop whole clauses (a DIMACS token `0` cannot
arise from a cut). Dropping clauses weakens the formula, so it is sound.

### 3. End-to-end re-runs

These used `--no-ledger` and scratch directories only.

| run | result |
|---|---|
| n=60, H=3, CaDiCaL 1.5.3 plain | UNSAT, VERIFIED; CNF hash and **proof SHA-256 identical to the ledger** (`ac42976f…`, 550,825 B) |
| n=70, H=3, CaDiCaL 1.5.3 plain | UNSAT, VERIFIED, 114,593 lemmas, 0 RAT; proof identical to the ledger (`0785b385…`, 10,405,158 B) |
| n=60, H=3, Glucose 4 | UNSAT, VERIFIED |
| n=81, H=3, `--cnc 3 --sym-depth 200` | UNSAT, VERIFIED, 672,576 lemmas; stitched proof identical to the ledger (`99d12410…`, 27,395,988 B) |
| n=84, H=3, `--cnc 3 --sym-depth 200` | UNSAT, VERIFIED, 1,416,504 lemmas, 0 RAT; CNF hash and stitched proof identical to the ledger (`a13a9f3b…`, 66,371,662 B); 166 s total, 64 s check |
| H=2, n = 11 and 17..40, CaDiCaL and Glucose | every model accepted by `verifiers/p04_verify.py` run as a subprocess; H=2 UNSAT exactly for n = 3..10, 12..16 |
| `tests/p04/test_sat.py` | 23/23 pass |
| Ledger audit | every n in 1..84 has an H=3 UNSAT record whose proof the **current** checker source VERIFIED (`checker_source_sha256 = 3ce54fb6…`); for n ≤ 80 such a record uses sym 0 with no exclusions, min modulus 2 and no units; no `sat_cnf` record has a FAILED/TIMEOUT/ERROR check or an UNKNOWN status |

## Minor issues (none affects any recorded UNSAT claim)

**M1. Scratch filenames can collide, a provenance and robustness issue.**
`solve_instance` names its files `tag = f"n{n}_H{H}_{solver}_{cnf_sha[:12]}"`. The tag
contains neither the mode (`--cnc`) nor the process. So these runs share one `.cnf` and
one proof path in `/tmp/p04_sat/proofs`:

* a plain run and a `--cnc` run of the same CNF;
* two concurrent runs of the same instance.

One run can then overwrite the other's proof between the copy (hashed into the ledger)
and the check. With `--delete-proof`, one run can delete the other's proof. The possible
outcomes are:

* a check of the other run's proof, which refutes the *same* CNF and is therefore still
  sound, though the recorded proof hash could describe a different file;
* an `ERROR` result, which is never VERIFIED.

It cannot produce a false UNSAT claim. The n = 60, 70 and 81 proofs I reproduced match
their ledger hashes. Proposed minimal patch:

```python
tag = f"n{n}_H{H}_{solver}_{cnf_sha[:12]}" + (f"_cnc{int(cnc_depth)}" if cnc_depth else "") + f"_{os.getpid()}"
```

**M2. A failed proof check still reports `status: UNSAT`, a reporting hazard.**
If the check returns FAILED, TIMEOUT or ERROR, `solve_instance` keeps `status = "UNSAT"`,
and `sweep` carries on. The check result is written to the ledger
(`params.proof_check`, and the note "DRAT proof check: …"), so no information is lost.
But a consumer that filters on `status` alone would count an unchecked run. No such
record exists today. Proposed patch: after `check_drat`, if the result is not
`VERIFIED`, append "PROOF NOT VERIFIED" to the note, or set
`res["status"] = "UNSAT_UNVERIFIED"`.

**M3. The README is slightly stale.** It says the DLX component "reached n ≤ 105"; the
ledger now has n ≤ 112. This is documentation only.

**M4. Documented checker behaviours (sound, but worth knowing):**

* the header's clause count is only a warning;
* the checker stops reading at the first root conflict, so trailing garbage is ignored;
* RAT is tried only on the first literal, so some valid DRAT proofs may be rejected;
  this affects completeness only.

**M5. `--cubes` (point-1 split) exhaustiveness is argued outside the checker.** Each cube
proof refutes F plus the cube unit. That is sound, and for every `--eo` the cube
literals are exactly the variables of the exactly-one constraint of point 1. No
recorded claim relies on `--cubes`. `--cnc`, by contrast, needs no trust in the cube
tree, because the stitched proof ends with the empty clause and is checked against F.

## Residual risk and recommendation

The claims n ≤ 80 (unconditional) and n ≤ 84 (with the reflection argument) are as
trustworthy as a self-written forward DRUP checker plus an independently re-derived
encoding can make them. I rate them **trustworthy**.

For publication, re-check a sample of the CNFs and proofs with `drat-trim` or `cake_lpr`
off-box. The CNFs rebuild with `sat_solver.py dimacs`, and CaDiCaL proofs reproduce
byte for byte, as shown above for n = 60, 70 and 81. The SAT component still says
nothing about n ≥ 85; above 84 the frontier rests on the DLX and endsearch components.

## Reproduce

    python3 tests/p04/test_sat_review.py          # 16 tests, ~2 min, 1 core
    python3 tests/p04/test_sat.py                 # component's own tests, 23, ~35 s
