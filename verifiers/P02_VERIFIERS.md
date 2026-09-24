# P02 certificate verifiers (rational Diophantine m-tuples)

P02 asks for seven pairwise-distinct nonzero rationals `a1..a7` such that
`a_i*a_j + 1` is the square of a rational for all 21 pairs `i < j`. See
`prompts/P02_RATIONAL_DIOPHANTINE_SEPTUPLE.md` and the frozen conventions in
`research/P02_FROZEN_STATEMENT.md`.

This directory has two P02 verifiers. They were written independently of each
other and of every search program. A claimed septuple counts only if **both**
accept it, under the default options and under `--strict`. Both verifiers work
for any `m >= 2`, so they also check quintuples, sextuples and near-septuples.

| file | language | how it checks |
|---|---|---|
| `p02_verify.py` (verifier A) | Python 3, stdlib only | `json.loads` with strict hooks. Elements become reduced `fractions.Fraction`s. For each pair the reduced value `v = a_i*a_j + 1` counts as a square iff `v >= 0` and its numerator and denominator are both perfect squares (`math.isqrt(n)**2 == n`). The root is `Fraction(isqrt(num), isqrt(den))`. |
| `p02_verify.c` (verifier B) | C99 + GMP (`mpz_t` only) | Its own strict JSON parser, with UTF-8 validated byte by byte. It never reduces anything: each element stays as the pair `(p, q)` as written, `q != 0`, and `q` may be negative. Zero: `p == 0`. Equality: `p1*q2 == p2*q1`. Square: `a1*a2 + 1 = N/D` with `N = p1 p2 + q1 q2` and `D = q1 q2`. `N/D = (N*D)/D^2`, so it is a rational square iff `T = N*D` is a perfect square integer. `T < 0`: not a square. `T == 0`: the ZERO_SQUARE case. `T > 0`: `mpz_sqrtrem`, cross-checked against `mpz_perfect_square_p`. The root is `sqrt(T)/abs(D)`. |

## Independence

* The two verifiers share no code, parser or arithmetic routine. A uses
  Python's `json` module, `Fraction` and `isqrt`. B uses a hand-written parser
  and GMP integers. Only the certificate format below, the verdict rules and
  the output line format are common.
* Neither verifier imports or reads anything under `src/p02/`, or any triage
  code.
* The test oracle (`oracle()` in `tests/p02/test_verifiers.py`) is a third
  path. It uses gmpy2 `mpq` and `is_square` on values the test generates
  itself, so it never parses a certificate.
* The test suite enforces some of this. A may import only `json`, `re`, `sys`,
  `fractions.Fraction` and `math.isqrt`, and must contain no `float(`. B's
  source, with comments removed, must contain no `double`, `float`, `mpq_`,
  `mpf_` or `sqrt(`.

## Certificate format

```json
{"elements": ["243/560", "1147/5040", "1100/63", "7820/567", "95/112", "38269/6480", "196/45"],
 "note": "free text, optional"}
```

* The input must be one strict JSON document (RFC 8259) in UTF-8 whose top
  level is an object. Both verifiers reject: a BOM; invalid UTF-8 (overlong
  forms, encoded surrogates, code points above U+10FFFF, truncated sequences);
  `NaN`, `Infinity` and `-Infinity`; comments; trailing commas; trailing data;
  a duplicate key in **any** object, with keys compared after escapes are
  decoded (so `"elements"` and `"elements"` clash); nesting deeper than
  128 levels (the top object is level 1).
* `"elements"` is required and must be an array of at least 2 elements. Other
  keys, such as `"note"`, are ignored but must still be valid JSON.
* Each element is one of:
  * a JSON integer, `-?(0|[1-9][0-9]*)`, of any size (`-0` is the value 0);
  * a JSON string whose decoded text matches `[+-]?[0-9]+(/[+-]?[0-9]+)?`
    using ASCII digits only. JSON escapes are decoded first, so `"1/2"`
    is `1/2`. Leading zeros, a `+` sign and a negative denominator are allowed:
    `"0003/-0004"` is `-3/4`. The denominator must be nonzero, so `"1/0"`,
    `"0/0"`, `"1/-0"` and `"5/000"` are MALFORMED.
* Not elements (all MALFORMED): JSON numbers with a fraction or exponent
  (`1.0`, `1e0`, `-0.0`), booleans, `null`, arrays, objects, and strings with
  spaces, decimals, exponents, hex, underscores, non-ASCII digits, a missing
  numerator or denominator, or two slashes.
* Fractions need not be reduced. Every comparison is by value: `"2/4"`,
  `"-1/-2"` and `"0001/2"` are the same element.

## What is checked (the same in both)

A well-formed certificate with elements `a1..am` is **ACCEPTED** iff all of
the following hold:

1. `m == --size` (default 7). `--size any` allows any `m >= 2`.
2. No element is 0 (`ZERO_ELEMENT`).
3. The elements are pairwise distinct by value (`DUPLICATE`).
4. For every `i < j`, `a_i*a_j + 1` is the square of a rational (`NOT_SQUARE`).
   Reduced, `v = n/d` with `d > 0` is a square iff `n >= 0` and `n` and `d` are
   both perfect squares. A value with a square numerator but not a square
   denominator (such as `4/3`) is not a square. Neither is a negative value
   whose absolute value is a square (such as `-4`).
5. With `--positive`: every element is `> 0` (`NEGATIVE_ELEMENT`). This is off
   by default, because P02 allows any signs (see the frozen statement).

The **`a_i*a_j + 1 = 0` convention.** `0 = 0^2` is literally the square of a
rational, so by default such a pair is **accepted**. It is flagged in three
places: the pair line ends in `ZERO_SQUARE`; the line
`WARNING ZERO_SQUARE pair i j: ... accepted by default (--strict rejects it)`
is printed; and the summary has `"flags":["ZERO_SQUARE"]` and
`"zero_square_list"`. With `--strict` such a pair is **rejected**
(`ZERO_SQUARE_STRICT`). A claimed septuple must report both verdicts. Side
remark: in a set of distinct nonzero rationals of any size, at most one pair
can have `a_i*a_j = -1`. Two such pairs `{a,-1/a}` and `{b,-1/b}` would need
`ab = square` (from `ab+1` and `(ab+1)/(ab)`) and `-ab = square` (from the
product of `(b-a)/b` and `(a-b)/a`, which is `-(a-b)^2/(ab)`). Together these
force `-1` to be a rational square.

Every violation is reported, not only the first. Reasons appear in this fixed
order: `SIZE_MISMATCH`, `ZERO_ELEMENT`, `NEGATIVE_ELEMENT` (only with
`--positive`), `DUPLICATE`, `NOT_SQUARE`, `ZERO_SQUARE_STRICT` (only with
`--strict`).

## Exit codes

| exit | verdict | meaning |
|---|---|---|
| 0 | `ACCEPT` | all checks pass |
| 1 | `REJECT` | well-formed, but at least one check fails; every failing element and pair is listed |
| 2 | `MALFORMED` | not a certificate in the format above; also a usage error, an unreadable file, or a `--stream` input with no certificate |

## Output

The two programs print the same lines. Only these may differ: the first line
(`P02_VERIFIER A ...` or `P02_VERIFIER B ...`), the `"verifier"` field
(`A-python` or `B-c-gmp`), and the free-text detail of a MALFORMED verdict (the
`MALFORMED ...` line and the `"error"` field). The test suite compares the two
outputs line by line after removing exactly these differences.

```
P02_VERIFIER A python3 fractions.Fraction+math.isqrt
options size=7 strict=0 positive=0
m=7
a1 = 243/560                                   (canonical: reduced, denominator > 0)
...
pair 1 2: a1*a2+1 = 344569/313600 = (587/560)^2    (exact nonnegative root, reduced)
...
pair 6 7: a6*a7+1 = 1948081/72900 NOT_SQUARE
NOT_SQUARE pair 6 7
VERDICT REJECT
P02_SUMMARY {"verifier":"A-python","verdict":"REJECT","exit":1,"m":7,"size_required":7,"strict":false,"positive":false,"pairs":21,"square_pairs":20,"zero_square_pairs":0,"nonsquare_pairs":1,"flags":[],"reasons":["NOT_SQUARE"],"zero_elements":[],"negative_elements":[],"duplicate_pairs":[],"nonsquare_list":[[6,7]],"zero_square_list":[]}
```

(This is seed 1 of the almost-septuples. Its only failing pair is the two
extensions.) Pair lines end in `= (r)^2`, `= (0)^2 ZERO_SQUARE`,
`NOT_SQUARE`, or `NOT_SQUARE (negative)`. The last line for each certificate
is always the one-line JSON summary `P02_SUMMARY {...}`. Indices in it are
1-based and pairs are `[i, j]` with `i < j`. `negative_elements` is always
filled in, whether or not `--positive` is set, so the sign pattern is always
visible. `square_pairs` counts nonzero squares only, and zero squares are
counted in `zero_square_pairs`. `--quiet` omits the `a_i = ...` and `pair ...`
lines.

`--stream` reads one certificate per line and skips blank lines. Each
certificate's block starts with `=== certificate K` (K is the line number),
and the run ends with
`P02_STREAM_SUMMARY {"verifier":...,"certificates":N,"accept":..,"reject":..,"malformed":..,"exit":..}`.
The exit code is the worst verdict, or 2 if there is no certificate.

## Build and run (from the repository root)

```sh
# verifier B needs the GMP headers (Ubuntu: apt-get install -y libgmp-dev)
gcc -O2 -std=c99 -Wall -Wextra -o /tmp/p02_verify verifiers/p02_verify.c -lgmp

python3 verifiers/p02_verify.py CERT.json            # A: P02 as stated, exactly 7 elements
/tmp/p02_verify CERT.json                            # B: the same
python3 verifiers/p02_verify.py --strict CERT.json   # also reject a_i*a_j+1 = 0
/tmp/p02_verify --strict CERT.json
python3 verifiers/p02_verify.py --size 6 CERT.json   # exactly 6 elements (--size any: any m >= 2)
python3 verifiers/p02_verify.py --positive CERT.json # also require every a_i > 0
/tmp/p02_verify --quiet --stream --size any CERTS.jsonl   # many certificates, one per line
cat CERT.json | /tmp/p02_verify -                    # stdin
```

Both programs take the same options: `--size N|any` (or `--size=N`, where `N`
is 1 to 7 digits with value 2..1000000), `--strict`, `--positive`, `--quiet`,
`--stream` and `-h/--help`. Exactly one input path is required, and `-` means
stdin. The test suite builds B with `-Werror` and also with `-pedantic`,
`-O0 -Wshadow -Wconversion`, clang, and AddressSanitizer/UBSan. All of these
builds must be warning-free.

For a claimed septuple, run all four of these and keep the outputs:

```sh
python3 verifiers/p02_verify.py CERT.json;          /tmp/p02_verify CERT.json
python3 verifiers/p02_verify.py --strict CERT.json; /tmp/p02_verify --strict CERT.json
sha256sum CERT.json
```

## Tests

`tests/p02/test_verifiers.py` runs under `python3 -m pytest` or plain
`python3`. It compiles B into a temporary directory. Every check sends the
same bytes to A (in process, and through its CLI for the corpus) and to B (as
a subprocess). The two outputs must agree line by line. For well-formed input,
the summary must also equal the oracle's.

| test | content |
|---|---|
| `TestKnownTuples` | Gibbs 1999 sextuple; seed quintuples 1 and 2 and all four seed sextuples (quintuple + one extension); Euler quintuple `{1,3,8,120,777480/8288641}`; `{1,3,8,120}`. Each is checked under `--size m`, `--size any`, `--size any --strict --positive` (all ACCEPT) and the default (REJECT, reason `SIZE_MISMATCH` only). The printed roots are checked exactly. The two seed 7-sets are REJECTED in the original order and 20 random orders: reason `NOT_SQUARE` only, exactly one failing pair (the two extensions, wherever they land), and 20 square pairs. `x*y+1` has a square denominator (270^2 and 445^2) but a non-square numerator. The Dujella extension formula reproduces 777480/8288641. |
| `TestDegenerate` | Zero written 6 ways; duplicates by value under 8 spellings (`1/2` vs `2/4`, `-1/2` vs `1/-2`, `7/1` vs `7`, ...); negative denominators and signs; square numerator only (`4/3`), square denominator only (`2/9`), and cases `2`, `29/5`; 300-digit integer and rational tuples, a quintuple whose fifth element has 6,303 characters, and each of these mutated by `+1/q^2` (REJECT); `ab = -1` pairs under both conventions; `--size` handling. |
| `TestCorpus` | 125 files in `tests/p02/data/` (28 positive, 16 negative, 81 malformed), each run under 4 option sets (500 runs per verifier). Also: SHA-256 check, byte-identical regeneration of the corpus, and an ASan+UBSan build of B run on every file under 3 option sets and on 2,000 fuzz mutants. |
| `TestMutations` | Each element of each of the 5 known sextuples perturbed 12 ways (`+-1/q^2`, `+-1`, `*2`, `/2`, `*4`, numerator+1, denominator+1, negation, reciprocal, `+10^-30`): 360 certificates, all REJECTED by both, with summaries equal to the oracle's. Also 320 re-spellings (shuffled, unreduced, signs, escapes, whitespace) of known tuples, all ACCEPTED under `--strict --positive`. |
| `TestRandomAgreement` | 24,000 sets (seed 20260924): 8,000 random small-height sets (heights 2..30, m = 2..8), 8,000 tuples built with the regular, Arkin-Hoggatt-Straus and Dujella extensions and the `{k-1,k+1,4k,16k^3-4k}` and `{a,-1/a,a-1/a}` families, and 8,000 near-tuples (one of 16 mutations of a known or constructed tuple). Each set is run under 3 option sets (72,000 checks per verifier). Every summary must equal the oracle's. |
| `TestFuzzAndCli` | 20,000 byte-level mutants of the corpus and of 200 constructed certificates, under 2 option sets. A and B must agree on every line. Also: stream-mode details, `--quiet`, usage errors, unreadable files and `--help`. |

## Recorded results

Run on 2026-09-24 on a VM with 4 vCPUs (Intel Xeon @ 2.10GHz), shared with
four nice-19 jobs. Software: Python 3.11.15, gcc 13.3.0, clang 18.1.3,
GMP 6.3.0, gmpy2 2.3.1, pytest 9.1.1. The tree was commit `508d25c` plus the
uncommitted P02 verifier files.

| command | result | wall |
|---|---|---|
| `python3 -m pytest -q tests/p02/test_verifiers.py` | 24 passed, 551 subtests passed | 29 s |
| `P02_QUICK=1 python3 -m pytest -q tests/p02/test_verifiers.py` | 24 passed, 551 subtests passed | 18 s |
| random agreement, `--size any` | constructed 7,059 ACCEPT / 941 REJECT; near 1,246 / 6,754; random 117 / 7,883; 5,478 sets contain a zero square | |
| random agreement, `--size any --strict --positive` | constructed 2,243 / 5,757; near 702 / 7,298; random 14 / 7,986 | |
| JSON fuzz, `--size any` | 19,983 certificates: 431 ACCEPT, 608 REJECT, 18,944 MALFORMED; A and B agree on every line | |

Set `P02_TEST_VERBOSE=1` and run the file with plain `python3` to print these
counts.

**Bug-injection check.** Twelve single-line bugs were planted, six in each
verifier. `P02_VERIFY_PY=... P02_VERIFY_C=...` run the suite against another
source. The quick suite **failed on all 12**, so every planted bug was caught:

| mutant | planted bug |
|---|---|
| A: numerator only | a square numerator is enough |
| A: no sign test | `abs(v)` is tested instead of `v` |
| A: no duplicate test | the value-equality test is removed |
| A: zero allowed | the zero-element test is removed |
| A: strict ignored | `--strict` has no effect |
| A: floats accepted | `1.0` / `1e0` become elements |
| B: raw numerator | `T = N` instead of `T = N*D` |
| B: zero not special | `T == 0` goes to the `sqrtrem` branch |
| B: no sign test | `abs(T)` is tested |
| B: duplicates by token | a pair counts as equal only if the numerators are also equal as written |
| B: duplicate keys allowed | the duplicate-key test is removed |
| B: denominator sign lost | a `-` in the denominator is ignored |

## Limitations and open points

* The ZERO_SQUARE convention is not settled against Dujella's current wording
  (see `research/P02_FROZEN_STATEMENT.md` section 2). Report both the default
  and the `--strict` verdict.
* `m < 2` is MALFORMED, not REJECT, because a 0- or 1-element "tuple" has no
  pair to check.
* Both verifiers read the whole input into memory and check all `m(m-1)/2`
  pairs. They are meant for certificates, not for search. With 40 elements
  whose numerators and denominators have 300 digits (780 pairs), A takes
  0.05 s and B 0.006 s.
* A's JSON layer is CPython's `json` module (with strict hooks), not a
  hand-written parser. The two parsers still agree on 20,000 fuzzed inputs and
  on 81 hand-made malformed files.
* No genuine septuple is known, so the default (m = 7) ACCEPT path is
  exercised only through `--size m` with known smaller tuples. The size check
  is a plain comparison `m == size`.
