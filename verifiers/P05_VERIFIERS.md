# P05 certificate verifiers

P05 asks whether every `n >= 17` has an exact cover of `[1, n]` by congruence
classes with distinct moduli, where every class hits at least two elements of
`[1, n]` and every modulus is at least 3. See
`prompts/P05_EXACT_CONGRUENCE_COVER_MIN_MODULUS.md`.

This directory has three P05 verifiers. The first two below were written
independently of each other and of every solver, and this file documents them.
The third, `p05_verify_rs/`, was written later by a different author (reviewer
R3) and is documented in `p05_verify_rs/README.md`. A claimed P05 certificate
should be accepted by **all three** before anyone relies on it.

| file | language | algorithm |
|---|---|---|
| `p05_verify.py` | Python 3, stdlib only | default: definition-only, tests `(x - a) % m == 0` for every `x` in `1..n` and every class, O(n·r). `--fast`: for each class, steps through its points `t, t+m, ... <= n` in a saturating byte array and counts the points stepped, O(n + r). |
| `p05_verify.c` | C (C99 plus `getline` and `__builtin_popcountll`), no dependencies | its own strict JSON parser; integers kept as digit strings; residues of any size reduced exactly mod `m`; moduli sorted to find duplicates; each class walked over two bitsets ("hit once" and "hit twice"); hit count cross-checked against `(n-t)/m + 1`; `--stream` for many certificates in one process |
| `p05_verify_rs/` | Rust, no external crates | third author (R3), who did not read the other verifiers, `src/p05` or `tests/p05`; own strict JSON parser and SHA-256; coverage decided by up to three algorithms (byte array, pairwise CRT, literal) that must agree; optional `--family-check`, `--path-check`, `--require-normalized` |

**Same-LLM caveat.** All three verifiers, and every other checker of the P05
certificates, were written by instances of the same LLM. What is independent is
the code, the language and the algorithms, not the underlying model.

**The verifiers as checkers of hypothesis (H).** (H) is the set of 351
certificate files that `research/P05_PROOF.md` depends on (N3 41–81, M3
109–326, P 17–108; manifest SHA-256
`f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b`).
All three verifiers accept all 351 files: C and Python in the proof writer's
re-check (`research/P05_PROOF.md` §11.2) and in `results/P05/verification/`;
Rust with `--path-check --family-check --require-normalized` in reviewer R3's
run; and all three again in a clean clone in audit A3
(`results/P05/reproduction/`), which also regenerated all 351 certificates
from scratch. Only the Rust verifier checks the family predicates (3 ∤ m for N3,
3 | m for M3) itself; the C and Python verifiers check a minimum modulus, and
the family predicates were checked by separate code (§11.2 of the proof).

## Independence

Both verifiers were written only from the definition in the task statement.
Nothing under `src/p05/` or `results/P05/` was read or imported while writing
the verifiers, the tests, or the fixtures. The test fixtures come from a
hand-checked cover (the task's `n = 17` example, with every point list written
out), from a tiny brute-force enumerator in `tests/p05/test_verifiers.py`, and
from hand-built edge cases. The only other repository code the tests use is
`verifiers/p04_verify.py`, whose `verify(n, classes, min_hits, min_modulus)` is
an extra oracle in the cross-checks. The C and Python verifiers share no code,
and neither depends on the other's parsing.

## Definition and certificate format

```json
{"n": 17, "classes": [[3, 4], [4, 5], [6, 7], [8, 8], [1, 9], [2, 10], [5, 12]], "note": "optional"}
```

Each pair `[a, m]` stands for the congruence `x == a (mod m)`. The residue `a`
can be any integer, of any sign or size, and is reduced mod `m`. Extra
top-level keys are ignored, but they must still be valid JSON.

With `--min-hits H` (default 2) and `--min-modulus M` (default 3), a
certificate is **accepted** only if all of the following hold:

1. `n` is an integer and `n >= 1`, and the class list is non-empty.
2. Every modulus is an integer and `>= M`, and the moduli are pairwise distinct.
3. Every `x` in `{1..n}` satisfies exactly one congruence.
4. Every congruence is satisfied by at least `H` integers in `{1..n}`.

`H = 2, M = 3` is P05. `H = 2, M = 2` is the ordinary IRDCS or "cover" (P04 with `H = 2`).

## Verdicts and exit codes (the same for both verifiers)

| exit | verdict | meaning |
|---|---|---|
| 0 | `ACCEPT` | all four conditions hold |
| 1 | `REJECT` | well-formed, but some condition fails. The reasons are printed: up to 20 uncovered and 20 multiply covered `x`, their totals, every class with too few hits, and every duplicate or too-small modulus. |
| 2 | `MALFORMED` | not strict JSON (RFC 8259): input not valid UTF-8 (overlongs and encoded surrogates are rejected), a BOM, `NaN`/`Infinity`, a duplicate key in *any* object (keys compared after decoding escapes, so `"n"` and `"n"` clash), or nesting deeper than 128. Also a wrong schema: a missing `n` or `classes`, a class that is not a 2-element array, or a float, exponent, bool, null or string where an integer is required (`17.0` and `17e0` are rejected). |
| 2 | `CANNOT_VERIFY` | `n > --max-n` (default 10^9) and no cheaper rejection applies; also a usage error, an unreadable file, or an empty `--stream` |

Both verifiers apply the checks in the same order, so they give the same
verdict: parse, then `n < 1`, then an empty list, then `m < M` (stop), then
duplicate moduli, then `n > max_n`, then coverage and hits.

`--stream` reads one certificate per line, skips blank lines, prints
`line K: VERDICT ...` for each certificate and a final `SUMMARY` line, and
exits with the worst verdict (2 if the stream holds no certificate). `--quiet`
prints only the lines that are not `ACCEPT`. The C verifier accepts `--fast`
and ignores it.

### The one documented difference

A modulus `>= 2^63` does not fit in the C verifier's 64-bit arithmetic. Such a
class has at most one hit, because the modulus is larger than `n`. With
`--min-hits >= 2`, which includes the P05 default, the C verifier therefore
rejects the certificate exactly, just as Python does. With `--min-hits <= 1`,
C returns `CANNOT_VERIFY` (exit 2) while Python computes the answer exactly.
This case is pinned in `tests/p05/data/manifest.json` under
`known_differences`, and the fuzz test allows exactly this case and nothing
else. Residues have no size limit in either verifier. `n` beyond `--max-n` is
`CANNOT_VERIFY` in both.

## Commands

```sh
gcc -O2 -Wall -Wextra -o /tmp/p05_verify verifiers/p05_verify.c   # warning-free (also -std=c99 -pedantic, clang)
/tmp/p05_verify CERT.json                     # P05 defaults: --min-hits 2 --min-modulus 3
/tmp/p05_verify --min-modulus 2 CERT.json     # ordinary cover (IRDCS)
/tmp/p05_verify --stream --quiet CERTS.jsonl  # one certificate per line
cat CERT.json | /tmp/p05_verify -             # stdin
python3 verifiers/p05_verify.py CERT.json            # definition-only, O(n*r): small n
python3 verifiers/p05_verify.py --fast CERT.json     # step-through, O(n + r): large n
python3 verifiers/p05_verify.py --stream --fast CERTS.jsonl
python3 -c "import sys; sys.path.insert(0,'verifiers'); import p05_verify as v; print(v.verify(17, [[3,4],[4,5],[6,7],[8,8],[1,9],[2,10],[5,12]]))"
```

The commands build the binary outside the repository on purpose:
`verifiers/.gitignore` only lists `p04_verify`.

Measured speed on the shared 4-CPU Xeon at 2.8 GHz:

| workload | time |
|---|---|
| C, one certificate with `n = 10^8` | 0.2 s |
| C, 10^5 certificates (n ≤ 56) in one `--stream` process | 0.35 s |
| Python `--fast`, `n = 10^7` | 0.1 s |
| Python `--fast`, `n = 10^8` | 0.6 s (100 MB byte array) |
| Python definition-only, `n = 10^5` and r = 20 | 0.15 s |

## Tests: `tests/p05/test_verifiers.py`

```sh
python3 tests/p05/test_verifiers.py               # full run, about 30 s (plain unittest)
python3 tests/p05/test_verifiers.py --quick       # about 15 s
python3 tests/p05/test_verifiers.py --slow        # also brute-force counts for n = 22..24
python3 tests/p05/test_verifiers.py --big         # also Python --fast at n = 10^8
python3 tests/p05/test_verifiers.py --regenerate  # rebuild tests/p05/data/ (deterministic, about 40 s)
P05_VERIFY_C=/path/bug.c P05_VERIFY_PY=/path/bug.py python3 tests/p05/test_verifiers.py --quick   # bug injection
```

The suite builds the C verifier with `gcc -O2 -Wall -Wextra -Werror` in a
temporary directory. It then checks the following.

* **Builds.** The C file must compile without warnings under gcc, under gcc
  `-std=c99 -pedantic`, and under clang.
* **Hand checks.** The task's `n = 17` cover: the point list of every class is
  written out by hand, and these lists must partition `1..17`. Small hand
  cases: a duplicate modulus only, `m = 1`, one-hit classes, and the `n = 11`
  cover plus a variant.
* **Corpus.** `tests/p05/data/`, SHA-256 pinned in `manifest.json`:
  * 47 P05 positives:
    * `n = 11`;
    * `n = 17..56`, the first cover found by the enumerator;
    * the `n = 17` cover in other forms: residues shifted by `k·m` (with `k` up
      to 10^400), shuffled, pretty-printed, `-0`, residues at the int64
      extremes, escaped keys, lone surrogates, an ignored field nested 128
      deep.
  * 2 positives outside P05: a cover with `m = 2`, and the trivial class
    `[0, 1]`.
  * 23 negatives: overlap only, gap only, a gap at `x = 1` only (with H = 1)
    or at `x = n` only, duplicate modulus only, `n ± 1`,
    `m ∈ {1, 0, <0, -2^63, -2^70}`, an empty class list, `n ≤ 0`, one-hit and
    zero-hit classes, `m = 2^70`, multiple violations at once.
  * 4 `CANNOT_VERIFY` cases.
  * 62 malformed files.
  * Every file is run through C, Python and Python `--fast` under 4 parameter
    sets: (H, M) = (2, 3), (2, 2), (3, 3), (1, 1). The verdict must equal the
    manifest's expected verdict, which comes from a third, set-based
    `reference()` or is stated explicitly. The default parameter set is also
    run through the Python CLI as a subprocess.
* **Counts.** Two independent enumerations of all covers:
  * my brute force (branch on the smallest uncovered `x`; the class through
    `x` must have least member `x`);
  * CP-SAT (one Boolean per least member and modulus; exactly one per `x`, at
    most one per modulus).

  Both must match the pinned table. P05 covers must equal the ordinary covers
  that do not use modulus 2, and every enumerated cover, re-represented, must
  get the right verdict from all verifiers and from `p04_verify.verify`.
* **Mutations.** Every P05 positive is perturbed:
  * a residue shifted (+1 or random);
  * a class dropped or duplicated;
  * a modulus set to 2, changed by ±1, or set at random;
  * a modulus duplicated;
  * residues swapped;
  * `n` changed by +1, −1 or at random;
  * a random class added;
  * the class list emptied.

  Changes that keep the same cover must still be accepted: residue `+ k·m`,
  shuffling, and reflection `x -> n+1-x`. For (H, M) = (2, 3), (2, 2) and
  (3, 3), `reference`, Python, Python `--fast`, C and `p04_verify.verify` must
  all agree. The mutations that provably break a cover are also asserted to
  be rejected: residue shift, drop, modulus set to 2, duplicate modulus.
* **Random inputs.** 6000 inputs checked against `p04_verify.verify(n,
  classes, min_hits=2, min_modulus=3)`: a third are representations of known
  covers, a third are mutants, and a third are unstructured.
* **Residues and int64 boundaries.** Residues shifted by `k·m`, with
  `|k|` up to 10^200, must keep the same verdict. Also tested: moduli
  `2^63-1`, `2^63` and `2^64`, and residues `-2^63` and `2^63-1`.
* **JSON fuzz.**
  * 30000 byte-level mutants of the corpus go through one C `--stream` run
    under two parameter sets. The C verdict must equal Python's verdict for
    every line; the only allowed exception is the documented difference.
  * 250 mutants go through single-file mode.
* **Stream.** 10^5 certificates (valid, mutated and malformed) go through one
  C process. The per-line verdicts and the `SUMMARY` totals must match Python.
  The suite also checks CLI details: `--opt=value`, bad options, a missing
  file, an empty stream and `--max-n`.
* **Large n.** Covers with `M = 2` built by doubling: `(1, 2)` plus
  `2·cover(n//2)`, where the base covers for `17..34` come from the
  enumerator. The doubling step is proved correct in the docstring.
  * `n` up to 10^8: C accepts with `--min-modulus 2` and rejects with the P05
    default (modulus 2 < 3). Python `--fast` also accepts, up to `10^7 + 3`
    (10^8 with `--big`).
  * Exact counts in the reasons: moving the class `(1, 2)` to `(0, 2)` must
    report `ceil(n/2)` uncovered and `floor(n/2)` doubly covered integers.
    Shifting a deep class by one residue must report exactly its old hits as
    uncovered.
* **Sanitizers.** An ASan+UBSan build (`-fno-sanitize-recover=all`) runs every
  corpus file in three modes and 10000 fuzz lines, and must print nothing to
  stderr (so no memory leaks either).

### Results (commit e040691 + this change; Python 3.11.15, gcc 13.3.0, clang 18.1.3, ortools 9.15.6755)

* `python3 tests/p05/test_verifiers.py`: all 23 tests pass, about 26 s (seed 20260923).
* `--slow --big` also passes, in 62 s.
* **Disagreements found: none** between C, Python, Python `--fast`,
  `reference()` and `p04_verify.verify`, on any corpus file, mutant, random
  input or fuzz line, apart from the one documented difference above.
* Bug injection: each of 18 deliberately broken copies (12 of the C
  verifier, 6 of the Python one) was run through the suite with
  `P05_VERIFY_C` or `P05_VERIFY_PY`, and every one was caught (the number of
  failing tests is in brackets):
  * C:
    * hits `<` weakened (7);
    * no duplicate-modulus check (5);
    * wrong least member for residue 0 (12);
    * overlaps ignored (6);
    * `x = 1` never reported uncovered (2, after adding `neg_gap_only_at_1.json`);
    * `m >= M - 1` accepted (6);
    * sign of negative residues dropped (9);
    * floats accepted as integers (3);
    * duplicate JSON keys accepted (4);
    * `x = n` never reported uncovered (5);
    * no UTF-8 validation (4);
    * huge moduli treated as fine (4).
  * Python:
    * hits `<` weakened (7);
    * wrong least member in `--fast` (3);
    * duplicate moduli only caught when used three times (4);
    * double coverage allowed (3);
    * `true` accepted as an integer (3);
    * `--fast` saturating counter broken (6).

### Cover counts, H = 2 (sets of classes)

| n | 3..10 | 11 | 12..16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M = 2 (ordinary) | 0 | 2 | 0 | 4 | 6 | 18 | 14 | 26 | 84 | 88 | 46 |
| M = 3 (P05) | 0 | 2 | 0 | 4 | 6 | 18 | 14 | 24 | 80 | 86 | 46 |

Label: `VERIFIED_FINITE_RESULT` for `n <= 24` only. Two independent complete
enumerations agree: the brute force (whose completeness argument is in the
`enumerate_covers` docstring) and CP-SAT solution enumeration with 1 worker.
The zeros for `n` in `3..10` and `12..16` (in both rows) were reproduced on
2026-09-24 by two further methods, reviewer R2's C enumerator (`enum_x.c`) and
a CaDiCaL 1.5.3 model count (`sat_count.py`), and recorded in
`results/P05/ledger.jsonl` (one appended line for each of `n = 12..16`, family
P). The CP-SAT INFEASIBLE lines for those `n` are therefore no longer
single-solver results.
The M = 2 row also matches the independently produced P04 table in
`verifiers/README.md`. For P05 the table says: covers with every modulus
`>= 3` exist for `n = 11` and for every `n` in `17..24`, and none exist for
`n` in `3..10` or `12..16`. It says nothing about `n > 24`, apart from the
single covers stored for `n = 25..56` (each accepted by both verifiers).
