# P02 certificate verifiers (rational Diophantine m-tuples)

P02 asks for seven pairwise-distinct nonzero rationals `a1..a7` such that
`a_i*a_j + 1` is the square of a rational for all 21 pairs `i < j`. See
`prompts/P02_RATIONAL_DIOPHANTINE_SEPTUPLE.md` and the frozen conventions in
`research/P02_FROZEN_STATEMENT.md`.

This directory has two P02 verifiers. They were written independently of each
other and of every search program. A claimed septuple counts as a solution only
if **both** verifiers give `ACCEPT` (exit 0), under the default options and
under `--strict`. Both verifiers work for any `m >= 2`, so they also check
quintuples, sextuples and near-septuples.

| file | language | how it checks |
|---|---|---|
| `p02_verify.py` (verifier A) | Python 3, stdlib only | CPython's `json` module with its C scanner and strict hooks. Elements become reduced `fractions.Fraction`s. For each pair the reduced value `v = a_i*a_j + 1` counts as a square iff `v >= 0` and its numerator and denominator are both perfect squares (`math.isqrt(n)**2 == n`). The root is `Fraction(isqrt(num), isqrt(den))`. |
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
* The test suite enforces some of this. A may import only `json`,
  `json.scanner`, `re`, `sys`, `fractions.Fraction` and `math.isqrt`, and must
  contain no `float(`. B's source, with comments removed, must contain no
  `double`, `float`, `mpq_`, `mpf_` or `sqrt(`.

## Certificate format

```json
{"elements": ["243/560", "1147/5040", "1100/63", "7820/567", "95/112", "38269/6480", "196/45"],
 "note": "free text, optional"}
```

* The input must be one strict JSON document (RFC 8259) in UTF-8 whose top
  level is an object. Both verifiers reject: a BOM; invalid UTF-8 (overlong
  forms, encoded surrogates, code points above U+10FFFF, truncated sequences);
  `NaN`, `Infinity` and `-Infinity`; comments; trailing commas; trailing data;
  a `\u` escape without exactly four hex digits (`"\u1_23"`, `"\u12"`);
  a duplicate key in **any** object, with keys compared after escapes are
  decoded (so `"elements"` and `"\u0065lements"` clash, and so do `"/"` and
  `"\/"`, or `"\u00E9"` and `"\u00e9"`); nesting deeper than 128
  levels, counting arrays and objects alike (the top object is level 1).
  Whitespace is only space, tab, LF and CR.
* The top-level key `"elements"` is required and must be an array of at least
  2 elements. Only this key is read. Other keys, such as `"note"`, are ignored
  but must still be valid JSON. An `"elements"` key inside a nested object is
  just another ignored key: it never adds to, replaces or stands in for the
  top-level one.
* Each element is one of:
  * a JSON integer, `-?(0|[1-9][0-9]*)`, of any size (`-0` is the value 0);
  * a JSON string whose decoded text matches `[+-]?[0-9]+(/[+-]?[0-9]+)?`
    using ASCII digits only, with nothing before or after. JSON escapes are
    decoded first, so `"\u0031/2"` is `1/2`, and `"1\n"` or `"\t1"`
    (an escaped newline or tab) is MALFORMED. Leading zeros, a `+` sign and a
    negative denominator are allowed: `"0003/-0004"` is `-3/4`. The
    denominator must be nonzero, so `"1/0"`, `"0/0"`, `"1/-0"` and `"5/000"`
    are MALFORMED.
* Not elements (all MALFORMED): JSON numbers with a fraction or exponent
  (`1.0`, `1e0`, `-0.0`), booleans, `null`, arrays, objects, and strings with
  spaces, decimals, exponents, hex, underscores, non-ASCII digits, a missing
  numerator or denominator, or two slashes.
* Fractions need not be reduced. Every comparison is by value: `"2/4"`,
  `"-1/-2"` and `"0001/2"` are the same element.

The docstring of `verifiers/p02_verify.py` states the same format in full
(`research/P02_FROZEN_STATEMENT.md` points there). `TestDocumentation` in
the test suite checks that the examples quoted above (the escapes, key
clashes and element spellings) appear in both texts and give the stated
results in both verifiers.

## What is checked (the same in both)

A well-formed certificate with elements `a1..am` passes iff all of the
following hold:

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

**The `a_i*a_j + 1 = 0` convention.** `0 = 0^2` is literally the square of a
rational, but whether P02 allows it is not settled (frozen statement, section
2). A certificate that passes all checks only because some `a_i*a_j + 1 = 0`
counts as a square therefore gets its own verdict, **`ACCEPT_ZERO_SQUARE`,
with exit code 3**. Exit 0 (`ACCEPT`) always means that the strict definition
holds. Such a pair is also flagged in three places: the pair line ends in
`ZERO_SQUARE`; the line
`WARNING ZERO_SQUARE pair i j: ... accepted only under the literal convention (--strict rejects it)`
is printed; and the summary has `"flags":["ZERO_SQUARE"]` and
`"zero_square_list"`. With `--strict` such a pair is **rejected**
(`ZERO_SQUARE_STRICT`, exit 1). A certificate that also fails another check is
a plain `REJECT` (exit 1), still flagged. Under the frozen statement, a
septuple with verdict `ACCEPT_ZERO_SQUARE` is a
`CANDIDATE_CONSTRUCTION (ZERO_SQUARE)`, not a solution.

Side remark: in a set of distinct nonzero rationals in which **every**
`a_i*a_j + 1` is a rational square (0 allowed), at most one pair has
`a_i*a_j = -1`. So an `ACCEPT_ZERO_SQUARE` certificate has exactly one zero
square. Without that hypothesis the statement is false: `{1, -1, 2, -1/2}` has
two such pairs. Proof: two such pairs cannot share an element, because
`ab = ac = -1` forces `b = c`. Suppose there are two disjoint pairs `{a, -1/a}`
and `{b, -1/b}`. Then `ab + 1` and `(-1/a)(-1/b) + 1 = (ab+1)/(ab)` are squares,
both nonzero (`ab = -1` would make `b = -1/a`), so `ab` is a nonzero square.
Also `a(-1/b) + 1 = (b-a)/b` and `b(-1/a) + 1 = (a-b)/a` are squares, and their
product is `-(a-b)^2/(ab)`, which is nonzero because `a != b`. So `-ab` is a
nonzero square too, and `-1 = (-ab)/(ab)` would be a rational square.

Every violation is reported, not only the first. Reasons appear in this fixed
order: `SIZE_MISMATCH`, `ZERO_ELEMENT`, `NEGATIVE_ELEMENT` (only with
`--positive`), `DUPLICATE`, `NOT_SQUARE`, `ZERO_SQUARE_STRICT` (only with
`--strict`).

## Exit codes

| exit | verdict | meaning |
|---|---|---|
| 0 | `ACCEPT` | all checks pass, and no `a_i*a_j + 1` is 0 |
| 3 | `ACCEPT_ZERO_SQUARE` | all checks pass, but only because at least one `a_i*a_j + 1 = 0` counts as `0^2` (never with `--strict`) |
| 1 | `REJECT` | well-formed, but at least one check fails; every failing element and pair is listed |
| 2 | `MALFORMED`, or no verdict | not a certificate in the format above; also a usage error (`USAGE_ERROR`), an unreadable file or a closed standard input (`CANNOT_READ`), a failed write to stdout such as a full disk, a closed pipe or a closed standard output (`OUTPUT_ERROR`), out of memory (`OUT_OF_MEMORY`), an internal error (`INTERNAL_ERROR`, A only), or a `--stream` input with no certificate |

The words in brackets are printed on stderr. After an `OUTPUT_ERROR`,
`OUT_OF_MEMORY` or `INTERNAL_ERROR` the stdout text is incomplete and carries
no verdict. On a closed output pipe B is killed by `SIGPIPE` (the Unix
default; shell status 141), while A exits 2 with `OUTPUT_ERROR`. No failure of
this kind ever exits 0, 1 or 3. A writes its output unbuffered and checks
every write count, so a short write (possible with `PYTHONUNBUFFERED=1`) is
detected instead of being dropped.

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
`NOT_SQUARE`, or `NOT_SQUARE (negative)`. The verdict line is
`VERDICT ACCEPT`, `VERDICT ACCEPT_ZERO_SQUARE`, `VERDICT REJECT` or
`VERDICT MALFORMED`. The last line for each certificate is always the one-line
JSON summary `P02_SUMMARY {...}`, whose `"verdict"` and `"exit"` match. Indices
in it are 1-based and pairs are `[i, j]` with `i < j`. `negative_elements` is
always filled in, whether or not `--positive` is set, so the sign pattern is
always visible. `square_pairs` counts nonzero squares only, and zero squares
are counted in `zero_square_pairs`. `--quiet` omits the `a_i = ...` and
`pair ...` lines.

`--stream` reads one certificate per line (lines end at LF) and skips blank
lines. A blank line contains only spaces, tabs and CRs; a line of only VT or
FF is a (MALFORMED) certificate. Each certificate's block starts with
`=== certificate K` (K is the line number), and the run ends with
`P02_STREAM_SUMMARY {"verifier":...,"certificates":N,"accept":..,"accept_zero_square":..,"reject":..,"malformed":..,"exit":..}`.
The exit code is the worst verdict in the order
`ACCEPT < ACCEPT_ZERO_SQUARE < REJECT < MALFORMED` (so 0, 3, 1, 2), or 2 if
there is no certificate.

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
stdin.

The test suite builds B with `-Werror` in five ways: gcc `-O2`, gcc
`-pedantic`, gcc `-O0 -Wshadow -Wconversion`, clang `-pedantic` (if clang is
installed), and gcc with AddressSanitizer + UBSan. Any error or warning in any
of these builds fails the suite. The only exception: the sanitizer test is
reported as *skipped* (not passed) when the toolchain cannot build and run a
trivial program with `-fsanitize=address,undefined`.

For a claimed septuple, run all four of these and keep the outputs:

```sh
python3 verifiers/p02_verify.py CERT.json;          /tmp/p02_verify CERT.json
python3 verifiers/p02_verify.py --strict CERT.json; /tmp/p02_verify --strict CERT.json
sha256sum CERT.json
```

It is a solution only if all four exit 0. If the default runs exit 3 and the
`--strict` runs exit 1, it is a `CANDIDATE_CONSTRUCTION (ZERO_SQUARE)`.

## Tests

`tests/p02/test_verifiers.py` runs under `python3 -m pytest` or plain
`python3`. It compiles B into a temporary directory. Every check sends the
same bytes to A (in process, and through its CLI where exit codes or streams
matter) and to B (as a subprocess). The two outputs must agree line by line.
For well-formed input, the summary must also equal the oracle's.

| test | content |
|---|---|
| `TestBuildAndIndependence` | The five builds of B above, without warnings; A's import list; no floating point in either. |
| `TestKnownTuples` | Gibbs 1999 sextuple; seed quintuples 1 and 2 and all four seed sextuples (quintuple + one extension); Euler quintuple `{1,3,8,120,777480/8288641}`; `{1,3,8,120}`. Each is checked under `--size m`, `--size any`, `--size any --strict --positive` (all ACCEPT) and the default (REJECT, reason `SIZE_MISMATCH` only). The printed roots are checked exactly. The two seed 7-sets are REJECTED in the original order and 20 random orders: reason `NOT_SQUARE` only, exactly one failing pair (the two extensions, wherever they land), and 20 square pairs. `x*y+1` has a square denominator (270^2 and 445^2) but a non-square numerator. The Dujella extension formula reproduces 777480/8288641. |
| `TestDegenerate` | Zero written 6 ways; duplicates by value under 8 spellings (`1/2` vs `2/4`, `-1/2` vs `1/-2`, `7/1` vs `7`, ...); negative denominators and signs; square numerator only (`4/3`), square denominator only (`2/9`), and cases `2`, `29/5`; 300-digit integer and rational tuples, a quintuple whose fifth element has 6,303 characters, and each of these mutated by `+1/q^2` (REJECT); `ab = -1` pairs: `ACCEPT_ZERO_SQUARE` with exit 3 by default (A's CLI and B), REJECT under `--strict` and `--positive`, REJECT when another check also fails; `--size` handling. |
| `TestCorpus` | 161 files in `tests/p02/data/` (37 positive, 18 negative, 106 malformed), each run under 4 option sets (644 runs per verifier), plus A's CLI on every file. The corpus includes the review cases: `"elements"` keys nested in objects and in arrays of objects, with wrong types, before and after the top-level key, a valid nested tuple under an invalid top-level list (REJECT), and only a nested key (MALFORMED); every short escape and uppercase `\u` hex in ignored strings and keys, each short escape clashing with its `\u` form as a duplicate key; object-only and mixed array/object nesting at depths 128 (ACCEPT), 129 and 5001 (MALFORMED); escaped `\n`, `\t`, `\r`, `\f` and `\u000A` inside element strings (MALFORMED). Also: SHA-256 check, byte-identical regeneration of the corpus, and an ASan+UBSan build of B run on every file under 3 option sets, on the 98 JSON edge cases below and on 2,000 fuzz mutants. |
| `TestMutations` | Each element of each of the 5 known sextuples perturbed 12 ways (`+-1/q^2`, `+-1`, `*2`, `/2`, `*4`, numerator+1, denominator+1, negation, reciprocal, `+10^-30`): 360 certificates, all REJECTED by both, with summaries equal to the oracle's. Also 320 re-spellings (shuffled, unreduced, signs, escapes, whitespace) of known tuples, all ACCEPTED under `--strict --positive`. |
| `TestRandomAgreement` | 24,000 sets (seed 20260924): 8,000 random small-height sets (heights 2..30, m = 2..8), 8,000 tuples built with the regular, Arkin-Hoggatt-Straus and Dujella extensions and the `{k-1,k+1,4k,16k^3-4k}` and `{a,-1/a,a-1/a}` families, and 8,000 near-tuples (one of 16 mutations of a known or constructed tuple). Each set is run under 3 option sets (72,000 checks per verifier). Every summary must equal the oracle's. |
| `TestFuzzAndCli` | 98 hand-made strict-JSON edge cases (`JSON_EDGE_CASES`: escapes, surrogates and duplicate keys, UTF-8 boundaries and overlong forms, VT/FF/NBSP as whitespace, numbers and literals in ignored fields, element spellings, and truncation at every parser state), each with its exact exit code in both verifiers. 20,000 byte-level mutants (40% from corpus files, 60% from 200 constructed certificates) under 2 option sets; A and B must agree on every line. Stream mode: blank lines are only space/tab/CR (VT- and FF-only lines are MALFORMED certificates), and the exit code is the worst verdict in the order above (9 combinations, both CLIs). Only the top-level `"elements"` key sets `m` and the element lines. A refuses to run (exit 2, `INTERNAL_ERROR`) when CPython's pure-Python JSON scanner is forced, with and without `_json`, on 5 inputs including `"\u1_23"` and non-ASCII digits. Output errors: `> /dev/full` (for a certificate and for `--help`) exits 2 with `OUTPUT_ERROR` in both, with and without `PYTHONUNBUFFERED`; a pipe closed after 10 bytes makes A exit 2 and kills B with `SIGPIPE`; a closed file descriptor 1 gives exit 2 with `OUTPUT_ERROR`, and a closed file descriptor 0 with input `-` gives exit 2 with `CANNOT_READ`, in both. Also `--quiet`, usage errors, unreadable files and `--help`. |
| `TestMutantCatalogue` | Every planted bug in `MUTANTS` (see below) still applies to the current sources. |
| `TestDocumentation` | The examples quoted in the certificate format (element spellings, key clashes, bad `\u` escapes) appear in this file and in A's docstring and give the stated verdict or value in both verifiers; the bug-injection table below lists exactly the `MUTANTS` ids; the counts of corpus files, edge cases and mutants stated in this file match the test file and the manifest. |

## Recorded results

Run on 2026-09-24 on a VM with 4 vCPUs (Intel Xeon @ 2.80GHz), with no other
jobs running at the time (load average below 2.5). Software: Python 3.11.15,
gcc 13.3.0, clang 18.1.3, GMP 6.3.0, gmpy2 2.3.1, pytest 9.1.1. The tree was
commit `f601108` plus the uncommitted changes to the P02 verifier files (A's
docstring and closed-descriptor handling, `JSON_EDGE_CASES`,
`TestDocumentation` and three more mutants).

| command | result | wall |
|---|---|---|
| `python3 -m pytest -q -p no:cacheprovider tests/p02/test_verifiers.py` | 34 passed, 867 subtests passed | 36 s |
| `P02_TEST_VERBOSE=1 python3 tests/p02/test_verifiers.py` | 34 tests OK | 36 s |
| `P02_QUICK=1 python3 tests/p02/test_verifiers.py` | 34 tests OK | 23 s |
| `python3 tests/p02/test_verifiers.py --mutants` | 35 of 35 mutants killed | 3 min 7 s |
| random agreement, `--size any` | constructed 5,780 ACCEPT / 1,279 ACCEPT_ZERO_SQUARE / 941 REJECT; near 1,052 / 194 / 6,754; random 40 / 77 / 7,883; 5,478 sets contain a zero square | |
| random agreement, `--size any --strict --positive` | constructed 2,243 ACCEPT / 5,757 REJECT; near 702 / 7,298; random 14 / 7,986 | |
| JSON fuzz, `--size any` | 20,000 mutants, of which 16 became blank lines and are skipped by `--stream`: 19,984 certificates, 365 ACCEPT, 65 ACCEPT_ZERO_SQUARE, 590 REJECT, 18,964 MALFORMED; A and B agree on every line | |

Set `P02_TEST_VERBOSE=1` and run the file with plain `python3` to print these
counts.

**Bug injection.** `MUTANTS` in `tests/p02/test_verifiers.py` lists 35
planted single bugs (14 in A, 21 in B) as text substitutions of the current
sources, so the check can be re-run at any time:

```sh
python3 tests/p02/test_verifiers.py --mutants              # all, 2 at a time
python3 tests/p02/test_verifiers.py --mutants B_no_sign    # selected ids
```

Each mutant is written to a temporary directory. A C mutant must first compile
without warnings under all five builds, so that no mutant is killed by
`-Werror` alone (it would be reported `INVALID`). Then the quick suite runs
against it (`P02_QUICK=1`, failfast, through `P02_VERIFY_PY` or
`P02_VERIFY_C`). A mutant is `KILLED` when a test fails (or when the quick
suite does not finish within 30 minutes). In the run above all 35 were killed,
each by a behavioural test:

| mutant | planted bug | first failing test (corpus file, option set) |
|---|---|---|
| `A_num_only` | a square numerator is enough | corpus (`neg_m40_random.json`, default) |
| `A_no_sign` | `abs(v)` is tested instead of `v` | corpus (`neg_m40_random.json`, default) |
| `A_no_duplicate` | the value-equality test is removed | corpus (`neg_duplicate_by_value.json`, default) |
| `A_zero_allowed` | the zero-element test is removed | corpus (`neg_many_violations.json`, default) |
| `A_strict_ignored` | `--strict` has no effect | corpus (`neg_m40_random.json`, any_strict) |
| `A_zero_square_exit_0` | an accept that needs `a_i*a_j+1 = 0` exits 0 | corpus (`pos_zero_square_2.json`, any) |
| `A_floats_accepted` | `1.0` and `1e0` become elements | corpus (`bad_exponent_element.json`, default) |
| `A_depth_lists_only` | the nesting limit counts arrays only | corpus (`bad_mixed_nesting_129.json`, default) |
| `A_regex_dollar` | an element regex with `$` accepts a trailing newline | corpus (`bad_escaped_newline_denominator.json`, default) |
| `A_stream_strip_all_ws` | `--stream` skips VT- or FF-only lines as blank | `test_stream_blank_is_space_tab_cr_only` |
| `A_stream_numeric_max` | `--stream` exits with the largest code | `test_json_fuzz_agreement` |
| `A_scanner_unchecked` | the pure-Python JSON scanner is allowed | `test_a_refuses_pure_python_json_scanner` |
| `A_failure_exit_1` | an output or internal error exits 1, the REJECT code | `test_a_refuses_pure_python_json_scanner` |
| `A_short_write_dropped` | the rest of a short write to stdout is dropped | `test_output_errors_are_not_verdicts` |
| `B_raw_numerator` | `T = N` instead of `T = N*D` | corpus (`neg_duplicate_by_value.json`, default) |
| `B_zero_not_special` | `T == 0` goes to the `sqrtrem` branch | corpus (`neg_m40_random.json`, default) |
| `B_no_sign` | `abs(T)` is tested | corpus (`neg_m40_random.json`, default) |
| `B_dup_by_token` | equal values count as duplicates only if the numerators are equal as written | corpus (`neg_duplicate_by_value.json`, default) |
| `B_den_sign_lost` | a `-` in the denominator is ignored | corpus (`neg_duplicate_by_value.json`, default) |
| `B_zero_square_exit_0` | an accept that needs `a_i*a_j+1 = 0` exits 0 | corpus (`pos_zero_square_2.json`, any) |
| `B_dupkey_ok` | the duplicate-key test is removed | corpus (`bad_duplicate_key.json`, default) |
| `B_nested_elements_appended` | nested `"elements"` arrays are appended to the top-level one | corpus (`bad_nested_elements_in_array_only.json`, default) |
| `B_nested_elements_replace` | the last `"elements"` array at any depth wins | corpus (`bad_nested_elements_in_array_only.json`, default) |
| `B_upper_hex_rejected` | uppercase `\u` hex digits are rejected | corpus (`pos_short_escape_keys.json`, default) |
| `B_no_formfeed_escape` | `\f` is rejected | corpus (`pos_all_short_escapes.json`, default) |
| `B_formfeed_as_letter` | `\f` decodes to the letter f | corpus (`bad_duplicate_key_escape_f.json`, default) |
| `B_object_depth_unchecked` | objects do not count toward the nesting limit | corpus (`bad_mixed_nesting_129.json`, default) |
| `B_element_tail_unchecked` | text after the denominator is ignored | corpus (`bad_double_slash.json`, default) |
| `B_overlong_utf8_accepted` | overlong 3- and 4-byte UTF-8 forms are accepted | `test_sanitizers` (JSON edge cases) |
| `B_formfeed_whitespace` | form feed counts as JSON whitespace | `test_sanitizers` (JSON edge cases) |
| `B_escape_a_accepted` | the escape `\a` is accepted | `test_sanitizers` (JSON edge cases) |
| `B_cr_not_blank` | `--stream` treats a CR-only line as a certificate | `test_json_fuzz_agreement` |
| `B_vt_ff_blank` | `--stream` skips VT- or FF-only lines as blank | `test_stream_blank_is_space_tab_cr_only` |
| `B_stream_numeric_max` | `--stream` exits with the largest code | `test_stream_exit_is_worst_verdict` |
| `B_output_error_ignored` | a failed write to stdout keeps the verdict's exit code | `test_output_errors_are_not_verdicts` |

"corpus" is `TestCorpus.test_every_file_every_option_set`. Twelve of these
(`A_num_only`, `A_no_sign`, `A_no_duplicate`, `A_zero_allowed`,
`A_strict_ignored`, `A_floats_accepted`, `B_raw_numerator`,
`B_zero_not_special`, `B_no_sign`, `B_dup_by_token`, `B_dupkey_ok`,
`B_den_sign_lost`) are the original builder mutants. Nine
(`A_depth_lists_only`, `A_regex_dollar`, `A_stream_strip_all_ws`,
`B_nested_elements_appended`, `B_nested_elements_replace`,
`B_upper_hex_rejected`, `B_no_formfeed_escape`, `B_object_depth_unchecked`,
`B_cr_not_blank`) are the planted bugs of the adversarial review of
2026-09-24, with the same edits; six of them had survived the earlier full
suite. The others guard the fixes made after that review (the
`ACCEPT_ZERO_SQUARE` exit code, the stream exit order, the C-scanner check,
output errors) and the JSON edge cases. Without `JSON_EDGE_CASES`,
`B_overlong_utf8_accepted` and `B_escape_a_accepted` survive the full suite,
and `B_formfeed_whitespace` survives the quick suite (the full fuzz run
catches it).

## Limitations and open points

* The ZERO_SQUARE convention is not settled against Dujella's current wording
  (see `research/P02_FROZEN_STATEMENT.md` section 2). Report both the default
  and the `--strict` verdict.
* `m < 2` is MALFORMED, not REJECT, because a 0- or 1-element "tuple" has no
  pair to check.
* Both verifiers read the whole input into memory and check all `m(m-1)/2`
  pairs. They are meant for certificates, not for search. With 40 elements
  whose numerators and denominators have 300 digits (780 pairs), A takes
  0.07 s and B 0.03 s, including process start (on the VM above).
* A slows down quadratically on huge numbers, because CPython 3.11 converts
  between `int` and decimal text in quadratic time (both when parsing and when
  printing). A valid pair `{k-1, k+1}` with `k` of 50,000 / 100,000 / 200,000
  digits takes A 0.39 / 1.40 / 5.56 s (0.30 / 1.11 / 4.18 s with `--quiet`)
  and B 0.01 / 0.03 / 0.09 s. By extrapolation A needs about 2 to 3 minutes
  at 10^6 digits. For such certificates run B first, use `--quiet` for A, and
  give A time. A's verdict is still exact.
* A's JSON layer is CPython's `json` module with strict hooks, not a
  hand-written parser. Its strictness relies on the C scanner in `_json`: the
  pure-Python fallback accepts `"\u1_23"` and non-ASCII digits after an ASCII
  one. A therefore checks, on every parse, that the decoder really uses the C
  scanner, and otherwise stops with `INTERNAL_ERROR` (exit 2). On an
  interpreter without `_json`, use B. The two parsers agree on 20,000 fuzzed
  inputs, on the 106 malformed corpus files and on the 98 hand-made JSON edge
  cases.
* No genuine septuple is known, so the default (m = 7) ACCEPT path is
  exercised only through `--size m` with known smaller tuples. The size check
  is a plain comparison `m == size`.
