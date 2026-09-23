# P04 certificate verifiers

P04 asks whether some `n` admits an exact congruence cover of `[1,n]` in which
every class is hit at least 3 times (see `research/P04_SOURCE_DOSSIER.md`).
This directory holds two verifiers that were written independently of each
other and of every solver. A claimed P04 certificate should be accepted by
**both** before anyone looks at it further.

| file | language | algorithm |
|---|---|---|
| `p04_verify.py` | Python 3 | definition-only: loops over every `x` in `[1,n]` and every congruence |
| `p04_verify.c` | C99, no dependencies | its own strict JSON parser; sorts the moduli to find duplicates; walks each class through a bitset over `[1,n]` (overlaps and gaps come out of the bitset); checks each walked hit count against `floor((n-t)/m)+1` |

The C verifier was written from the mathematical definition alone. Only the
docstring of `p04_verify.py` was read (for the certificate format); none of
its code was.

## Certificate format

```json
{"n": 11, "classes": [[3, 3], [4, 4], [2, 5], [5, 6], [1, 9]], "note": "optional"}
```

Each pair `[a, m]` means `x == a (mod m)`. The residue `a` can be any integer,
including negative values or values `>= m`, and is reduced mod `m`. Extra
top-level keys such as `min_hits` or `note` are ignored.

## Acceptance (with `--min-hits H`, default 3)

A certificate is accepted only if all of the following hold:

1. `n >= 1` and the class list is non-empty.
2. Every modulus is an integer `>= 2`, and all moduli are pairwise distinct.
3. Every `x` in `{1..n}` satisfies exactly one congruence.
4. Every congruence is satisfied by at least `H` integers of `{1..n}`.

`H = 3` is the P04 condition. `H = 2` is the ordinary IRDCS
(Myerson–Poon–Simpson 2009).

## Build and run

```sh
gcc -O2 -std=c99 -Wall -Wextra -o verifiers/p04_verify verifiers/p04_verify.c
verifiers/p04_verify               CERT.json   # H = 3
verifiers/p04_verify --min-hits 2  CERT.json   # ordinary IRDCS
verifiers/p04_verify --verbose     CERT.json   # also prints every class: least member, hits
cat CERT.json | verifiers/p04_verify -         # read from stdin
python3 verifiers/p04_verify.py --min-hits 3 CERT.json
```

The binary `verifiers/p04_verify` is git-ignored (`verifiers/.gitignore`).

Exit codes of `p04_verify.c`:

| code | meaning |
|---|---|
| 0 | `ACCEPT` |
| 1 | `REJECT`: the certificate is well-formed but fails the definition; every violation is listed (up to 20 of each kind) |
| 2 | `MALFORMED` or cannot verify: bad JSON, wrong schema, a non-integer number (`11.0` and `1e1` count as non-integers), a number outside the signed 64-bit range, a duplicate JSON key, `n > --max-n` (default 10^9, which needs a 125 MB bitset), a usage error, or an internal consistency failure |

The Python verifier also exits 0 only on `ACCEPT`. On malformed JSON it exits 1
with a Python traceback. That is safe, because malformed input is never
accepted, but it is not a clean error message.

### Intentional differences between the two verifiers

These are pinned in `tests/p04/data/manifest.json` under `known_differences`.
In every case the C verifier is the stricter one and never accepts what the
Python one rejects.

| input | C | Python |
|---|---|---|
| `NaN` / `Infinity` in an ignored field (not valid JSON) | MALFORMED | accepts |
| duplicate JSON key (e.g. two `"n"` entries) | MALFORMED (ambiguous) | uses the last value |
| integer beyond 64 bits, e.g. residue `3*2^64+3` | MALFORMED (cannot verify) | exact big-integer check |
| ignored field nested more than 256 levels deep | MALFORMED | accepts |

Moduli can never exceed 64 bits in a valid certificate: a class whose modulus
is at least `n` has at most one hit.

## Tests: `tests/p04/`

```sh
python3 tests/p04/test_verifiers.py            # full run, about 20-40 s, no pytest needed
python3 tests/p04/test_verifiers.py --quick    # about 10 s
python3 tests/p04/test_verifiers.py --asan     # every C call uses an ASan+UBSan build
python3 tests/p04/test_verifiers.py --py-subprocess   # Python verifier as a black box
python3 tests/p04/test_verifiers.py --regenerate      # rebuild tests/p04/data/ (deterministic)
```

`--py-subprocess` also runs the Python verifier as a subprocess in the
randomized tests; by default those tests call its `main(argv)` in-process.

What the suite checks:

* **Corpus** (`tests/p04/data/`, 63 files + 4 documented differences,
  SHA-256 pinned in `manifest.json`). Every file is run through both
  verifiers as subprocesses for H = 1, 2, 3. The C verifier must give the
  exact expected category. The Python verifier must exit 0 exactly when the
  expected category is ACCEPT.
  * Positives (H=2):
    * the task's covers for n=11 and n=17;
    * one cover for each n = 17..30, found by `bruteforce_count.py`;
    * n=11 rewritten with non-normalized residues, shuffled, with extra keys;
    * the decoded Q3 certificate (n=344, 50 moduli all divisible by 4; 27 of
      the 50 classes have exactly 2 hits, so it is an H=3 negative).
  * Negatives:
    * a single overlap only;
    * a single gap (uncovered integers) only;
    * duplicate modulus only (H=2 and H=3 versions);
    * `m = 1` (the trivial one-class system with 3 hits);
    * `m = 0` and negative modulus;
    * empty class list, `n = 0`, negative `n`;
    * modulus `2^63-1` and residue `-2^63`;
    * the H=2 cover with the fewest exactly-2-hit classes among all n ≤ 24
      (n=24, 3 such classes);
    * a certificate with several violations at once.
  * Malformed: 29 files (truncated, trailing comma, empty, BOM, invalid
    UTF-8, NaN, floats, exponents, strings/booleans/null as numbers, wrong
    arity, overflow, duplicate keys, ...).
* **Mutation tests.** Every positive is perturbed in these ways:
  * residue shift, and swapping residues between two classes;
  * modulus ±k, or replaced by a random value;
  * dropping, adding or duplicating a class;
  * swapping moduli between two classes;
  * changing `n`.

  The representation-preserving transforms (`a + k*m`, shuffle, reflection
  `x -> n+1-x`) must keep the certificate valid. Both verifiers and the
  inline reference must agree on every mutant, for H = 2 and H = 3.
* **Property tests.**
  * random class lists with random H in 1..4;
  * every H=2 cover enumerated for n ∈ {11, 17, ..., 22} (154 covers), with
    random residue representations; each must be accepted exactly when
    H ≤ its smallest class size;
  * differential fuzzing of the C JSON parser against Python's strict
    `json`. Byte-level mutations of corpus files: the C verifier must never
    crash, must report MALFORMED exactly when strict parsing or the schema
    fails, and must otherwise match the reference.
* **Count cross-check** (when ortools is installed): the brute-force counts in
  `data/p04/bruteforce_counts.json` must match OR-tools CP-SAT solution
  enumeration.
* **Bug injection** (checked once by hand during development, not part of the
  suite). Six deliberately broken copies of `p04_verify.c` were each
  rejected by the suite:
  * hits compared with `<=` instead of `<`;
  * no duplicate-modulus check;
  * wrong least member for residue 0;
  * overlaps ignored;
  * uncovered scan starting at 2;
  * `m = 1` allowed.

## Reference counts: `tests/p04/bruteforce_count.py`

`bruteforce_count.py` is a deliberately plain counter. It takes the smallest
uncovered `x`, tries every unused modulus `m = 2..n` with the residue forced
by `x`, and keeps a class only if it has at least `H` hits and is disjoint
from what is already covered. There is no other pruning. Covers are counted
as unordered sets. Output: `data/p04/bruteforce_counts.json`, plus one line
per `n` in `results/P04/ledger.jsonl` when `--ledger` is given.

The `--method right` run is the mirror image of the default run (it branches
on the largest uncovered integer). Its node counts equal the default run's,
so it only checks reflection consistency; it is not an independent
algorithm. The independent check is CP-SAT enumeration (see above).

| H | n | number of covers |
|---|---|---|
| 2 | 3..10 | 0 |
| 2 | 11 | 2 |
| 2 | 12..16 | 0 |
| 2 | 17..28 | 4, 6, 18, 14, 26, 84, 88, 46, 176, 380, 812, 844 |
| 2 | 29..32 | 1770, 2164, 5554, 9244 (CP-SAT enumeration only; the brute force stopped at its 590 s limit for n=29 after finding 1752 covers, a consistent lower bound) |
| 3 | 3..61 | **0** (exhaustive brute force, 213 s for n=61) |
| 3 | 3..50 | 0 (CP-SAT enumeration, independent) |

These are `VERIFIED_FINITE_RESULT`s for the stated ranges only: no H=3 cover
exists for any n ≤ 61. They say nothing about larger n. To extend the tables:

```sh
python3 tests/p04/bruteforce_count.py --table --tables 3 --start 62 --h3-max 70 --per-n-limit 3600 --budget 36000 --ledger
python3 tests/p04/bruteforce_count.py --table --tables 2 --start 29 --h2-max 30 --per-n-limit 3600 --ledger
python3 tests/p04/test_verifiers.py --cpsat-counts 32 60 --ledger   # CP-SAT count cross-check
```

Runtime grows by about 1.5x per n for H=3 and about 2.5x per n for H=2, on a
single thread.
