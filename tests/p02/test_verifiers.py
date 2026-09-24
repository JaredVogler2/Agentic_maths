#!/usr/bin/env python3
"""Tests for the two P02 verifiers (rational Diophantine m-tuples).

* Verifier A: ``verifiers/p02_verify.py`` (Fraction + isqrt).
* Verifier B: ``verifiers/p02_verify.c`` (C + GMP, its own JSON parser,
  cross-multiplication).
* Oracle: ``oracle()`` in this file. It uses gmpy2 ``mpq`` and
  ``is_square``, or a pure-integer Newton square root when gmpy2 is missing.
  It works only on structured values that this file generates. It never
  parses a certificate, so it is independent of both parsers.

Every check runs certificate bytes through A and B. The two outputs must
agree line by line: the element lines, the pair values, the exact roots, the
problem lines, the verdict and the summary. The only allowed differences are
the ``P02_VERIFIER`` header, the ``verifier`` field and the free-text
MALFORMED detail. For well-formed input the summary must also equal the
oracle's.

Commands (run from the repository root)::

    python3 tests/p02/test_verifiers.py                   # full suite, plain unittest
    python3 -m pytest -q tests/p02/test_verifiers.py      # the same tests under pytest
    python3 tests/p02/test_verifiers.py --quick           # fewer random cases (also P02_QUICK=1)
    python3 tests/p02/test_verifiers.py --regenerate      # rebuild tests/p02/data/ (deterministic)
    python3 tests/p02/test_verifiers.py --mutants         # bug injection: every MUTANTS entry must fail
    P02_VERIFY_C=/path/bug.c P02_VERIFY_PY=/path/bug.py python3 tests/p02/test_verifiers.py --quick

The last two lines are for bug injection: the suite runs against other
verifier sources (``--mutants`` builds them from the ``MUTANTS`` catalogue,
2 at a time). The C source is compiled into a temporary directory with
``gcc -O2 -std=c99 -Wall -Wextra -Werror ... -lgmp``, which needs libgmp-dev.

Verdicts and exit codes: ACCEPT 0, REJECT 1, MALFORMED 2, ACCEPT_ZERO_SQUARE 3
(valid only if some a_i*a_j + 1 = 0 counts as 0^2; see verifiers/P02_VERIFIERS.md).
"""

import ast
import hashlib
import importlib.util
import itertools
import json
import math
import os
import random
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

try:
    import gmpy2
    from gmpy2 import mpq as Q

    HAVE_GMPY2 = True
except ImportError:  # pragma: no cover - gmpy2 is installed on the reference VM
    from fractions import Fraction as Q

    HAVE_GMPY2 = False

REPO = Path(__file__).resolve().parents[2]
DATA = REPO / "tests" / "p02" / "data"
PY_VERIFIER = Path(os.environ.get("P02_VERIFY_PY", REPO / "verifiers" / "p02_verify.py"))
C_SOURCE = Path(os.environ.get("P02_VERIFY_C", REPO / "verifiers" / "p02_verify.c"))
QUICK = os.environ.get("P02_QUICK", "") == "1"
SEED = 20260924
CFLAGS = ["-O2", "-std=c99", "-Wall", "-Wextra", "-Werror"]
# Further builds of B that must compile without any error or warning: (binary name, compiler, flags).
EXTRA_BUILDS = [
    ("p02_pedantic", "gcc", CFLAGS + ["-pedantic"]),
    ("p02_O0", "gcc", ["-O0", "-g", "-std=c99", "-Wall", "-Wextra", "-Werror", "-Wshadow", "-Wconversion",
                       "-Wno-sign-conversion"]),
    ("p02_clang", "clang", CFLAGS + ["-pedantic"]),
]
SANITIZER_FLAGS = ["-O1", "-g", "-std=c99", "-Wall", "-Wextra", "-Werror", "-fsanitize=address,undefined",
                   "-fno-sanitize-recover=all", "-fno-omit-frame-pointer"]

# Option sets under which every corpus file is checked.
OPTION_SETS = {
    "default": [],
    "any": ["--size", "any"],
    "any_strict": ["--size", "any", "--strict"],
    "any_positive": ["--size", "any", "--positive"],
}

# Verdict -> exit code. ACCEPT_ZERO_SQUARE: valid only if a_i*a_j + 1 = 0 counts as a square.
VERDICT_CODE = {"ACCEPT": 0, "REJECT": 1, "MALFORMED": 2, "ACCEPT_ZERO_SQUARE": 3}

# Random test sizes: full run (quick run in brackets).
FULL_N_RANDOM = 8000        # unstructured small-height sets (1500)
FULL_N_CONSTRUCTED = 8000   # Diophantine tuples from known constructions (1500)
FULL_N_NEAR = 8000          # near-tuples: one mutation of a known/constructed tuple (1500)
FULL_N_FUZZ = 20000         # byte-level JSON mutants (3000)
N_RANDOM = FULL_N_RANDOM if not QUICK else 1500
N_CONSTRUCTED = FULL_N_CONSTRUCTED if not QUICK else 1500
N_NEAR = FULL_N_NEAR if not QUICK else 1500
N_FUZZ = FULL_N_FUZZ if not QUICK else 3000


# ----------------------------------------------------------------- exact helpers

def int_sqrt(n):
    """floor(sqrt(n)) for n >= 0; gmpy2.isqrt, else Newton's method (not math.isqrt)."""
    if HAVE_GMPY2:
        return int(gmpy2.isqrt(n))
    if n < 2:
        return n
    x = 1 << ((n.bit_length() + 1) // 2)
    while True:
        y = (x + n // x) // 2
        if y >= x:
            return x
        x = y


def is_square_int(n):
    if n < 0:
        return False
    if HAVE_GMPY2:
        return bool(gmpy2.is_square(n))
    r = int_sqrt(n)
    return r * r == n


def num_den(v):
    return int(v.numerator), int(v.denominator)


def canon(v):
    """Canonical text of a rational: reduced, 'p' or 'p/q' with q > 0."""
    n, d = num_den(v)
    return str(n) if d == 1 else f"{n}/{d}"


def rsqrt(v):
    """Exact nonnegative root of a rational square, else None."""
    if v < 0:
        return None
    n, d = num_den(v)
    rn, rd = int_sqrt(n), int_sqrt(d)
    if rn * rn != n or rd * rd != d:
        return None
    return Q(rn, rd)


def R(x):
    """A test-internal rational from an int or 'p/q' string."""
    if isinstance(x, int):
        return Q(x)
    p, _, q = x.partition("/")
    return Q(int(p), int(q or 1))


def oracle(values, size=7, strict=False, positive=False):
    """Expected summary (minus the "verifier" key) for a list of rationals."""
    m = len(values)
    zero = [i + 1 for i, v in enumerate(values) if v == 0]
    negative = [i + 1 for i, v in enumerate(values) if v < 0]
    dup, nonsq, zsq, squares = [], [], [], 0
    for i, j in itertools.combinations(range(m), 2):
        if values[i] == values[j]:
            dup.append([i + 1, j + 1])
        v = values[i] * values[j] + 1
        n, d = num_den(v)
        if n == 0:
            zsq.append([i + 1, j + 1])
        elif n > 0 and is_square_int(n) and is_square_int(d):
            squares += 1
        else:
            nonsq.append([i + 1, j + 1])
    reasons = []
    if size is not None and m != size:
        reasons.append("SIZE_MISMATCH")
    if zero:
        reasons.append("ZERO_ELEMENT")
    if positive and negative:
        reasons.append("NEGATIVE_ELEMENT")
    if dup:
        reasons.append("DUPLICATE")
    if nonsq:
        reasons.append("NOT_SQUARE")
    if strict and zsq:
        reasons.append("ZERO_SQUARE_STRICT")
    verdict = "REJECT" if reasons else "ACCEPT_ZERO_SQUARE" if zsq else "ACCEPT"
    return {
        "verdict": verdict, "exit": VERDICT_CODE[verdict], "m": m,
        "size_required": size, "strict": bool(strict), "positive": bool(positive),
        "pairs": m * (m - 1) // 2, "square_pairs": squares,
        "zero_square_pairs": len(zsq), "nonsquare_pairs": len(nonsq),
        "flags": ["ZERO_SQUARE"] if zsq else [], "reasons": reasons,
        "zero_elements": zero, "negative_elements": negative, "duplicate_pairs": dup,
        "nonsquare_list": nonsq, "zero_square_list": zsq,
    }


def options_of(args):
    """CLI args -> keyword options for oracle() / A.render()."""
    size, strict, positive = 7, False, False
    k = 0
    while k < len(args):
        if args[k] == "--size":
            size = None if args[k + 1] == "any" else int(args[k + 1])
            k += 1
        elif args[k] == "--strict":
            strict = True
        elif args[k] == "--positive":
            positive = True
        k += 1
    return {"size": size, "strict": strict, "positive": positive}


# ------------------------------------------------------------- known tuples

GIBBS_1999 = ["11/192", "35/192", "155/27", "512/27", "1235/48", "180873/16"]
SEED1_Q = ["243/560", "1147/5040", "1100/63", "7820/567", "95/112"]
SEED1_EXT = ["38269/6480", "196/45"]
SEED2_Q = ["7657/420", "480/91", "441/260", "425/1092", "191840/273"]
SEED2_EXT = ["13/105", "43953/39605"]
EULER_QUINTUPLE = [1, 3, 8, 120, "777480/8288641"]
EULER_QUADRUPLE = [1, 3, 8, 120]

KNOWN_POSITIVES = {
    "gibbs1999_sextuple": GIBBS_1999,
    "seed1_quintuple": SEED1_Q,
    "seed1_sextuple_x": SEED1_Q + SEED1_EXT[:1],
    "seed1_sextuple_y": SEED1_Q + SEED1_EXT[1:],
    "seed2_quintuple": SEED2_Q,
    "seed2_sextuple_x": SEED2_Q + SEED2_EXT[:1],
    "seed2_sextuple_y": SEED2_Q + SEED2_EXT[1:],
    "euler_quintuple": EULER_QUINTUPLE,
    "euler_quadruple": EULER_QUADRUPLE,
}
SEED_SEPTUPLES = {"seed1_septuple": SEED1_Q + SEED1_EXT, "seed2_septuple": SEED2_Q + SEED2_EXT}
SEXTUPLES = ["gibbs1999_sextuple", "seed1_sextuple_x", "seed1_sextuple_y",
             "seed2_sextuple_x", "seed2_sextuple_y"]


def cert_bytes(tokens, note=None):
    """A certificate from tokens (int -> JSON integer, str -> JSON string)."""
    doc = {"elements": tokens}
    if note is not None:
        doc["note"] = note
    return (json.dumps(doc) + "\n").encode()


# ------------------------------------------------------------ constructions

def rand_rat(rng, height, nonzero=False):
    while True:
        p = rng.randint(-height, height)
        if p == 0 and nonzero:
            continue
        return Q(p, rng.randint(1, height))


def dio_pair(rng, height):
    """Random {a, b} with ab + 1 = r^2, r != +-1."""
    while True:
        a = rand_rat(rng, height, nonzero=True)
        r = rand_rat(rng, height)
        if r * r == 1:
            continue
        b = (r * r - 1) / a
        if b != 0 and b != a:
            return [a, b]


def regular_extension_3(a, b, sign):
    """c = a + b +- 2r gives ac + 1 = (a +- r)^2 and bc + 1 = (b +- r)^2."""
    r = rsqrt(a * b + 1)
    return a + b + sign * 2 * r


def regular_extension_4(a, b, c, sign):
    """d = a + b + c + 2abc +- 2rst (Arkin-Hoggatt-Straus)."""
    r, s, t = rsqrt(a * b + 1), rsqrt(a * c + 1), rsqrt(b * c + 1)
    return a + b + c + 2 * a * b * c + sign * 2 * r * s * t


def dujella_extension_5(quad, sign):
    """Dujella (1997): rational e extending a rational quadruple, abcd != 1."""
    a, b, c, d = quad
    prod = a * b * c * d
    if prod == 1:
        return None
    root = Q(1)
    for x, y in itertools.combinations(quad, 2):
        r = rsqrt(x * y + 1)
        if r is None:
            return None
        root *= r
    num = (a + b + c + d) * (prod + 1) + 2 * (a * b * c + a * b * d + a * c * d + b * c * d) + sign * 2 * root
    return num / (prod - 1) ** 2


def constructed_tuple(rng):
    """A random Diophantine tuple from a known construction (the oracle has the last word)."""
    kind = rng.random()
    height = rng.choice([3, 5, 10, 30])
    if kind < 0.15:
        return dio_pair(rng, height)
    if kind < 0.40:
        a, b = dio_pair(rng, height)
        return [a, b, regular_extension_3(a, b, rng.choice([1, -1]))]
    if kind < 0.65 or kind >= 0.95:
        a, b = dio_pair(rng, height)
        c = regular_extension_3(a, b, rng.choice([1, -1]))
        # With nonnegative roots one of the two signs gives d = 0 for a regular triple
        # (and e = 0 for a regular quadruple). Take the nonzero one 90% of the time;
        # the rest still tests ZERO_ELEMENT.
        ds = [regular_extension_4(a, b, c, 1), regular_extension_4(a, b, c, -1)]
        d = max(ds, key=lambda x: x != 0) if rng.random() < 0.9 else rng.choice(ds)
        quad = [a, b, c, d]
        if kind < 0.65:
            return quad
        es = [dujella_extension_5(quad, 1), dujella_extension_5(quad, -1)]
        e = max(es, key=lambda x: x is not None and x != 0) if rng.random() < 0.9 else rng.choice(es)
        return quad + ([e] if e is not None else [])
    if kind < 0.80:
        k = rng.choice([rng.randint(2, 50), rng.randint(2, 10**6), rng.randint(10**20, 10**21)])
        return [Q(k - 1), Q(k + 1), Q(4 * k), Q(16 * k ** 3 - 4 * k)][: rng.randint(2, 4)]
    # zero-square family: a * (-1/a) + 1 = 0, and c = a - 1/a is compatible with both.
    # (Its regular extension a+b+c+2abc is always 0, so it is not extended.)
    a = rand_rat(rng, height, nonzero=True)
    return [a, -1 / a, a - 1 / a]


def known_tuple_values():
    return [[R(x) for x in tup] for tup in KNOWN_POSITIVES.values()]


def mutate_tuple(rng, values, pool):
    """One random mutation of a tuple (the verdict comes from the oracle)."""
    t = list(values)
    k = rng.randrange(len(t))
    n, d = num_den(t[k])
    op = rng.randrange(16)
    if op == 0:
        t[k] += Q(1, d * d)
    elif op == 1:
        t[k] -= Q(1, d * d)
    elif op == 2:
        t[k] += 1
    elif op == 3:
        t[k] *= 2
    elif op == 4:
        t[k] = -t[k]
    elif op == 5 and t[k] != 0:
        t[k] = 1 / t[k]
    elif op == 6:
        t[k] = Q(n + 1, d)
    elif op == 7:
        t[k] = Q(n, d + 1)
    elif op == 8:
        t[k] = t[rng.randrange(len(t))]
    elif op == 9:
        t.insert(rng.randrange(len(t) + 1), Q(0))
    elif op == 10:
        t.append(rng.choice(rng.choice(pool)))
    elif op == 11 and t[(k + 1) % len(t)] != 0:
        t[k] = -1 / t[(k + 1) % len(t)]
    elif op == 12 and len(t) > 2:
        del t[k]
    elif op == 13:
        rng.shuffle(t)
    elif op == 14:
        t[k] += Q(1, 10 ** 30)
    else:
        t[k] = Q(n, d * 4) if rng.random() < 0.5 else Q(n * 4, d)
    return t


# ------------------------------------------------------------ JSON writing

def _sp(rng):
    return rng.choice(["", "", "", " ", "\t", "\r", "  "])


def token_text(rng, v, allow_int=True):
    """JSON text of a random representation of the rational v."""
    n, d = num_den(v)
    k = rng.choice([1, 1, 1, 1, 2, 3, -1, -1, -2, 7, rng.randint(2, 10 ** 6), -rng.randint(2, 999)])
    p, q = n * k, d * k
    if n == 0 and rng.random() < 0.3:
        return rng.choice(["-0", '"-0"', '"+0"', '"-0/-5"', '"0/-1"', "0"])
    if q == 1 and allow_int and rng.random() < 0.4:
        return str(p)
    if d == 1 and rng.random() < 0.3:  # integer as a string without a denominator
        p, q = n, 1
        s = ("-" if p < 0 else rng.choice(["", "", "+"])) + "0" * rng.choice([0, 0, 0, 1]) + str(abs(p))
    else:
        num = ("-" if p < 0 else rng.choice(["", "", "", "+"])) + "0" * rng.choice([0, 0, 0, 0, 2]) + str(abs(p))
        den = ("-" if q < 0 else rng.choice(["", "", "", "+"])) + "0" * rng.choice([0, 0, 0, 0, 1]) + str(abs(q))
        s = num + "/" + den
    out = []
    for c in s:
        if rng.random() < 0.02:
            out.append("\\/" if c == "/" and rng.random() < 0.5 else "\\u%04x" % ord(c))
        else:
            out.append(c)
    return '"' + "".join(out) + '"'


def random_cert_line(rng, values):
    """One-line certificate text (no '\\n') for the values, in a random form."""
    toks = [token_text(rng, v) for v in values]
    parts = ['"elements":' + _sp(rng) + "[" + _sp(rng) + ("," + _sp(rng)).join(toks) + _sp(rng) + "]"]
    if rng.random() < 0.3:
        parts.append('"note":' + json.dumps("random set " + str(rng.randrange(10 ** 6))))
    if rng.random() < 0.1:
        parts.append('"extra":{"x":[1,2.5,-3e7,null,true,false,{}],"y":"\\u00e9\\ud83d\\ude00"}')
    rng.shuffle(parts)
    return "{" + _sp(rng) + ("," + _sp(rng)).join(parts) + _sp(rng) + "}"


# ------------------------------------------------------------------ corpus

class Entry:
    def __init__(self, name, data, kind, desc, values=None, expect_any=None, check_any=None):
        self.name, self.data, self.kind, self.desc = name, data, kind, desc
        self.values = values            # list of rationals for well-formed files
        self.expect_any = expect_any    # hand-stated verdict under --size any
        self.check_any = check_any or {}  # hand-stated summary fields under --size any


def huge_examples():
    rng = random.Random(SEED + 300)
    n = rng.randrange(10 ** 299, 10 ** 300)
    k = n + 1
    int_quad = [Q(n), Q(n + 2), Q(4 * k), Q(16 * k ** 3 - 4 * k)]
    def coprime_300():  # a reduced fraction with 300-digit numerator and denominator
        while True:
            p, q = rng.randrange(10 ** 299, 10 ** 300), rng.randrange(10 ** 299, 10 ** 300)
            if math.gcd(p, q) == 1:
                return Q(p, q)

    while True:
        a, r = coprime_300(), coprime_300()
        b = (r * r - 1) / a
        if b != 0 and b != a:
            break
    rat_triple = [a, b, a + b + 2 * r]
    quint = int_quad + [dujella_extension_5(int_quad, 1)]
    return int_quad, rat_triple, quint


def corpus_entries():
    E = []

    def add(name, data, kind, desc, values=None, expect_any=None, check_any=None):
        if isinstance(data, str):
            data = data.encode()
        E.append(Entry(name, data, kind, desc, values, expect_any, check_any))

    # ---- known positives
    for name, tup in KNOWN_POSITIVES.items():
        add(f"pos_{name}.json", cert_bytes(tup, note=f"known tuple {name}"), "positive",
            f"known rational Diophantine {len(tup)}-tuple ({name})", [R(x) for x in tup], "ACCEPT")
    g = [R(x) for x in GIBBS_1999]
    add("pos_gibbs1999_rewritten.json",
        '{\r\n\t"source" : {"paper": "Gibbs 1999", "nested": [1, 2.5, -3e-7, null, true, false, {}]},\r\n'
        '\t"elements" : [ "2470/96" , "-35/-192", "0512/027",\n  "22/384", "+155/+27", '
        '"180873\\/16" ],\n\t"note": "values shuffled, unreduced, signed, escaped, pretty-printed"\n}\n',
        "positive", "Gibbs sextuple rewritten: unreduced, double negative, leading zeros, '+', '\\/', CRLF",
        [g[4], g[1], g[3], g[0], g[2], g[5]], "ACCEPT")
    add("pos_pair_1_3.json", cert_bytes([1, 3]), "positive", "smallest m: {1, 3}, 1*3+1 = 2^2",
        [Q(1), Q(3)], "ACCEPT")
    add("pos_unreduced_raw_nonsquare.json", cert_bytes(["6/2", 1]), "positive",
        "3*1+1 = 4; unreduced cross product is 8/2, whose raw parts are not squares",
        [Q(3), Q(1)], "ACCEPT")
    add("pos_negative_denominators.json", cert_bytes(["3/-1", -1, "16/-2"]), "positive",
        "{-3, -1, -8} written with negative denominators; all pairs squares (4, 25, 9)",
        [Q(-3), Q(-1), Q(-8)], "ACCEPT")
    add("pos_negative_elements.json", cert_bytes(["-1/3", "5/3", "8/3"]), "positive",
        "{-1/3, 5/3, 8/3}: valid; rejected only with --positive",
        [Q(-1, 3), Q(5, 3), Q(8, 3)], "ACCEPT")
    add("pos_zero_square_triple.json", cert_bytes([1, -1, "24/25"]), "positive",
        "1*(-1)+1 = 0 = 0^2: ACCEPT_ZERO_SQUARE (exit 3) by default, REJECT under --strict",
        [Q(1), Q(-1), Q(24, 25)], "ACCEPT_ZERO_SQUARE",
        {"flags": ["ZERO_SQUARE"], "zero_square_list": [[1, 2]], "exit": 3})
    add("pos_zero_square_2.json", cert_bytes([2, "-1/2", "3/2"]), "positive",
        "{a, -1/a, a-1/a} with a = 2: one zero square", [Q(2), Q(-1, 2), Q(3, 2)], "ACCEPT_ZERO_SQUARE",
        {"zero_square_list": [[1, 2]]})
    int_quad, rat_triple, quint = huge_examples()
    add("pos_huge_integer_quadruple.json",
        '{"elements": [' + ", ".join(str(int(v)) for v in int_quad) + '], "note": '
        '"{k-1, k+1, 4k, 16k^3-4k}, k-1 a 300-digit integer, JSON integers"}\n',
        "positive", "300-digit {k-1, k+1, 4k, 16k^3-4k} as JSON integers (up to 901 digits)",
        int_quad, "ACCEPT")
    add("pos_huge_rational_triple.json", cert_bytes([canon(v) for v in rat_triple]), "positive",
        "{a, (r^2-1)/a, a+b+2r} with 300-digit numerators and denominators", rat_triple, "ACCEPT")
    add("pos_huge_quintuple.json", cert_bytes([canon(v) for v in quint]), "positive",
        "Dujella extension of the 300-digit quadruple (element 5 has thousands of digits)", quint, "ACCEPT")
    add("pos_escaped_key.json", '{"\\u0065lements": [1, 3]}\n', "positive",
        'key written as "\\u0065lements" decodes to "elements"', [Q(1), Q(3)], "ACCEPT")
    add("pos_escaped_digits.json", '{"elements": ["\\u0031", "\\u0033/\\u0031"]}\n', "positive",
        "digits written as \\u escapes", [Q(1), Q(3)], "ACCEPT")
    add("pos_lone_surrogate_note.json", '{"elements": [1, 3], "note": "\\ud800 lone, \\udc00 lone"}\n',
        "positive", "lone surrogate escapes in an ignored string are valid JSON", [Q(1), Q(3)], "ACCEPT")
    add("pos_distinct_surrogate_keys.json",
        '{"elements": [1, 3], "x": {"\\ud83d": 1, "\\ude00": 2, "\\ud83d\\ude00x": 3}}\n',
        "positive", "keys that are distinct lone surrogates are not duplicates", [Q(1), Q(3)], "ACCEPT")
    add("pos_unicode_note.json", '{"note": "Gibbs — 1999 ✓ \U0001d53d", "elements": [1, 3]}\n',
        "positive", "raw multi-byte UTF-8 in an ignored string", [Q(1), Q(3)], "ACCEPT")
    add("pos_nesting_128.json", '{"elements": [1, 3], "note": ' + "[" * 127 + "]" * 127 + "}\n",
        "positive", "nesting depth exactly 128 (the limit)", [Q(1), Q(3)], "ACCEPT")
    add("pos_leading_zeros.json", cert_bytes(["001", "0003/0001"]), "positive",
        "leading zeros in string elements", [Q(1), Q(3)], "ACCEPT")
    add("pos_empty_key.json", '{"": 1, "elements": [1, 3], "Elements": "ignored"}\n', "positive",
        "empty key and a differently-cased key are ignored", [Q(1), Q(3)], "ACCEPT")
    add("pos_big_ignored_numbers.json",
        '{"elements": [1, 3], "x": [1e400, -1E-400, ' + "9" * 5000 + ", 0.000001]}\n", "positive",
        "huge/tiny numbers in ignored fields are valid JSON", [Q(1), Q(3)], "ACCEPT")

    # ---- negatives
    for name, tup in SEED_SEPTUPLES.items():
        add(f"neg_{name}.json", cert_bytes(tup, note="Gibbs 2016 almost-septuple"), "negative",
            f"{name}: quintuple + both extensions; only pair (6,7) fails", [R(x) for x in tup], "REJECT",
            {"reasons": ["NOT_SQUARE"], "nonsquare_list": [[6, 7]], "square_pairs": 20})
    s1 = SEED1_Q + SEED1_EXT
    order = [5, 0, 3, 6, 1, 4, 2]  # new position i holds old element order[i]
    add("neg_seed1_septuple_shuffled.json", cert_bytes([s1[i] for i in order]), "negative",
        "seed 1 septuple shuffled; the failing pair moves to positions (1,4)",
        [R(s1[i]) for i in order], "REJECT", {"nonsquare_list": [[1, 4]]})
    add("neg_zero_element.json", cert_bytes([1, 3, 8, 120, "0/7"]), "negative",
        "Euler quadruple plus 0: every pair is a square, but 0 is not allowed",
        [Q(1), Q(3), Q(8), Q(120), Q(0)], "REJECT", {"reasons": ["ZERO_ELEMENT"], "zero_elements": [5]})
    add("neg_zero_element_minus0.json", '{"elements": [1, 3, -0]}\n', "negative",
        "JSON integer -0 is the element 0", [Q(1), Q(3), Q(0)], "REJECT", {"reasons": ["ZERO_ELEMENT"]})
    add("neg_duplicate_by_value.json", cert_bytes(["3/4", "6/8", "-3/-4", 4]), "negative",
        "3/4 three times in different forms; every pair is a square, only DUPLICATE fails",
        [Q(3, 4)] * 3 + [Q(4)], "REJECT",
        {"reasons": ["DUPLICATE"], "duplicate_pairs": [[1, 2], [1, 3], [2, 3]]})
    add("neg_duplicate_negative_denominator.json", cert_bytes(["3/-4", "-3/4", "-6/8", "8/-2"]), "negative",
        "-3/4 three times (negative denominators); every pair is a square, only DUPLICATE fails",
        [Q(-3, 4)] * 3 + [Q(-4)], "REJECT", {"reasons": ["DUPLICATE"]})
    add("neg_square_numerator_only.json", cert_bytes([1, "1/3"]), "negative",
        "1*(1/3)+1 = 4/3: numerator square, denominator not", [Q(1), Q(1, 3)], "REJECT",
        {"reasons": ["NOT_SQUARE"]})
    add("neg_square_denominator_only.json", cert_bytes([1, "-7/9"]), "negative",
        "1*(-7/9)+1 = 2/9: denominator square, numerator not", [Q(1), Q(-7, 9)], "REJECT")
    add("neg_negative_square_abs.json", cert_bytes([-5, 1]), "negative",
        "-5*1+1 = -4: |value| is a square but the value is negative", [Q(-5), Q(1)], "REJECT")
    add("neg_negative_value_negative_den.json", cert_bytes(["-3/-1", -1]), "negative",
        "3*(-1)+1 = -2, written with a negative numerator and denominator", [Q(3), Q(-1)], "REJECT")
    add("neg_huge_integer_mutated.json",
        '{"elements": [' + ", ".join(str(int(v)) for v in int_quad[:3] + [int_quad[3] + 1]) + "]}\n",
        "negative", "huge integer quadruple with the last element + 1",
        int_quad[:3] + [int_quad[3] + 1], "REJECT")
    mutated = [rat_triple[0], rat_triple[1], rat_triple[2] + Q(1, num_den(rat_triple[2])[1] ** 2)]
    add("neg_huge_rational_mutated.json", cert_bytes([canon(v) for v in mutated]), "negative",
        "huge rational triple with c + 1/den(c)^2", mutated, "REJECT")
    gm = list(g)
    gm[0] += Q(1, 192 ** 2)
    add("neg_gibbs1999_eps.json", cert_bytes([canon(v) for v in gm]), "negative",
        "Gibbs sextuple with a1 + 1/192^2", gm, "REJECT")
    add("neg_many_violations.json", cert_bytes(["0", "1/2", "2/4", 2, "-1/2", 5]), "negative",
        "zero, duplicate, zero square and non-squares at once",
        [Q(0), Q(1, 2), Q(1, 2), Q(2), Q(-1, 2), Q(5)], "REJECT")
    rng = random.Random(SEED + 400)
    many = []
    while len(many) < 40:
        v = rand_rat(rng, 50, nonzero=True)
        if v not in many:
            many.append(v)
    add("neg_m40_random.json", cert_bytes([canon(v) for v in many]), "negative",
        "40 random rationals (780 pairs)", many, "REJECT")

    # ---- review finding F1: only the top-level "elements" key counts. An "elements" key in a
    # nested object is ignored JSON, wherever it is and whatever its value.
    top = {"m": 2}
    add("pos_nested_elements_after.json", '{"elements": [1, 3], "x": {"elements": [1, 2]}}\n', "positive",
        'nested "elements" [1, 2] after the top-level key is ignored', [Q(1), Q(3)], "ACCEPT", top)
    add("pos_nested_elements_before.json", '{"x": {"elements": [5, 7, 9]}, "elements": [1, 3]}\n', "positive",
        'nested "elements" [5, 7, 9] before the top-level key is ignored', [Q(1), Q(3)], "ACCEPT", top)
    add("pos_nested_elements_in_array.json",
        '{"elements": [1, 3], "x": [{"elements": [2, 4]}, {"elements": [8]}, [{"elements": []}]]}\n',
        "positive", 'nested "elements" keys in an array of objects are ignored', [Q(1), Q(3)], "ACCEPT", top)
    add("pos_nested_elements_wrong_types.json",
        '{"elements": [1, 3], "a": {"elements": "1,3"}, "b": {"elements": 2.5}, '
        '"c": {"elements": [1.5, null, true, "x", {}]}, "d": {"\\u0065lements": [1e3, -0.0]}}\n', "positive",
        'nested "elements" values of the wrong type (string, float, bad items, escaped key) are ignored',
        [Q(1), Q(3)], "ACCEPT", top)
    add("neg_nested_valid_under_invalid_top.json", '{"elements": [1, 2], "x": {"elements": [1, 3]}}\n',
        "negative", "top-level {1, 2} fails (1*2+1 = 3); the valid nested {1, 3} does not count",
        [Q(1), Q(2)], "REJECT", {"m": 2, "nonsquare_list": [[1, 2]]})
    add("neg_nested_valid_before_invalid_top.json",
        '{"x": {"elements": [1, 3, 8, 120]}, "elements": [1, 2], "y": [{"elements": [1, 3]}]}\n', "negative",
        "top-level {1, 2} fails; valid nested tuples before and after it do not count",
        [Q(1), Q(2)], "REJECT", {"m": 2, "nonsquare_list": [[1, 2]]})

    # ---- review finding F2: JSON string escapes, uppercase hex and object nesting.
    add("pos_all_short_escapes.json",
        r'{"elements": [1, 3], "note": "q\" b\\ s\/ \b \f \n \r \t end"}' + "\n", "positive",
        'every short escape `\\"` `\\\\` `\\/` `\\b` `\\f` `\\n` `\\r` `\\t` in an ignored string',
        [Q(1), Q(3)], "ACCEPT")
    add("pos_short_escape_keys.json",
        r'{"elements": [1, 3], "k": {"\b": 1, "\f": 2, "\n": 3, "\r": 4, "\t": 5, "\"": 6, "\\": 7, '
        r'"\/": 8, "b": 9, "f": 10, "n": 11, "r": 12, "t": 13, "u": 14, "\u005C\u005c": 15}}' + "\n",
        "positive", "keys that are distinct only if every short escape is decoded to its own character",
        [Q(1), Q(3)], "ACCEPT")
    add("pos_uppercase_hex_escapes.json",
        r'{"elements": ["\u0031", "\u0033\u002F\u0031"], "note": "\u00E9\u00C9\uABCD\uFFFF\uD83D\uDE00"}'
        + "\n", "positive", "uppercase \\u hex: '/' written as \\u002F in an element; A-F in an ignored string",
        [Q(1), Q(3)], "ACCEPT")
    add("pos_object_nesting_128.json", '{"elements": [1, 3], "n": ' + '{"a": ' * 127 + "0" + "}" * 127 + "}\n",
        "positive", "object-only nesting depth exactly 128 (the limit)", [Q(1), Q(3)], "ACCEPT")
    add("pos_mixed_nesting_128.json", '{"elements": [1, 3], "n": ' + '[{"a": ' * 63 + "[0]" + "}]" * 63 + "}\n",
        "positive", "alternating array/object nesting depth exactly 128", [Q(1), Q(3)], "ACCEPT")

    # ---- malformed
    bad = [
        ("bad_empty.json", b"", "empty input"),
        ("bad_whitespace_only.json", b" \n\t\r\n", "whitespace only"),
        ("bad_bom.json", b'\xef\xbb\xbf{"elements": [1, 3]}\n', "UTF-8 byte order mark"),
        ("bad_utf16.json", '{"elements": [1, 3]}'.encode("utf-16"), "UTF-16 encoded"),
        ("bad_invalid_utf8.json", b'{"elements": [1, 3], "note": "\xff"}\n', "byte 0xFF"),
        ("bad_overlong_utf8.json", b'{"elements": [1, 3], "note": "\xc0\xaf"}\n', "overlong encoding"),
        ("bad_surrogate_utf8.json", b'{"elements": [1, 3], "note": "\xed\xa0\x80"}\n', "encoded surrogate"),
        ("bad_above_10ffff.json", b'{"elements": [1, 3], "note": "\xf4\x90\x80\x80"}\n', "code point > U+10FFFF"),
        ("bad_truncated_utf8.json", b'{"elements": [1, 3], "note": "\xe2\x82"}\n', "truncated sequence"),
        ("bad_truncated.json", b'{"elements": [1, 3', "truncated document"),
        ("bad_trailing_comma_array.json", b'{"elements": [1, 3,]}', "trailing comma in array"),
        ("bad_trailing_comma_object.json", b'{"elements": [1, 3],}', "trailing comma in object"),
        ("bad_missing_comma.json", b'{"elements": [1 3]}', "missing comma"),
        ("bad_single_quotes.json", b"{'elements': [1, 3]}", "single quotes"),
        ("bad_unquoted_key.json", b"{elements: [1, 3]}", "unquoted key"),
        ("bad_comment.json", b'{"elements": [1, 3]} // comment', "comment"),
        ("bad_two_documents.json", b'{"elements": [1, 3]}{"elements": [1, 3]}', "two documents"),
        ("bad_trailing_garbage.json", b'{"elements": [1, 3]} x', "trailing garbage"),
        ("bad_nul_byte.json", b'{"elements": [1, 3]}\x00', "NUL byte after the document"),
        ("bad_nan_note.json", b'{"elements": [1, 3], "note": NaN}', "NaN (not JSON)"),
        ("bad_infinity_note.json", b'{"elements": [1, 3], "note": Infinity}', "Infinity (not JSON)"),
        ("bad_neg_infinity_element.json", b'{"elements": [-Infinity, 3]}', "-Infinity"),
        ("bad_nan_element.json", b'{"elements": [NaN, 3]}', "NaN element"),
        ("bad_float_element.json", b'{"elements": [1.0, 3]}', "1.0 is not an integer element"),
        ("bad_exponent_element.json", b'{"elements": [1e0, 3]}', "1e0 is not an integer element"),
        ("bad_negative_zero_float.json", b'{"elements": [-0.0, 3]}', "-0.0"),
        ("bad_huge_exponent_element.json", b'{"elements": [1E400, 3]}', "1E400"),
        ("bad_plus_json_number.json", b'{"elements": [+1, 3]}', "+1 is not JSON"),
        ("bad_leading_zero_json_number.json", b'{"elements": [01, 3]}', "01 is not JSON"),
        ("bad_space_in_json_number.json", b'{"elements": [- 1, 3]}', "- 1"),
        ("bad_fraction_json_number.json", b'{"elements": [1/2, 3]}', "1/2 unquoted"),
        ("bad_bool_element.json", b'{"elements": [true, 3]}', "boolean element"),
        ("bad_null_element.json", b'{"elements": [null, 3]}', "null element"),
        ("bad_array_element.json", b'{"elements": [[1], 3]}', "array element"),
        ("bad_object_element.json", b'{"elements": [{"p": 1}, 3]}', "object element"),
        ("bad_zero_denominator.json", b'{"elements": ["1/0", 3]}', "zero denominator"),
        ("bad_zero_over_zero.json", b'{"elements": ["0/0", 3]}', "0/0"),
        ("bad_negative_zero_denominator.json", b'{"elements": ["1/-0", 3]}', "denominator -0"),
        ("bad_zero_denominator_padded.json", b'{"elements": [1, "5/000"]}', "denominator 000"),
        ("bad_space_in_string.json", b'{"elements": [" 1", 3]}', "leading space in a string"),
        ("bad_trailing_space_in_string.json", b'{"elements": ["1 ", 3]}', "trailing space"),
        ("bad_space_around_slash.json", b'{"elements": ["1 / 2", 3]}', "spaces around '/'"),
        ("bad_double_slash.json", b'{"elements": ["1/2/3", 3]}', "two slashes"),
        ("bad_decimal_string.json", b'{"elements": ["0.5", 3]}', "decimal point"),
        ("bad_exponent_string.json", b'{"elements": ["1e3", 3]}', "exponent in a string"),
        ("bad_empty_string.json", b'{"elements": ["", 3]}', "empty string"),
        ("bad_sign_only.json", b'{"elements": ["-", 3]}', "sign only"),
        ("bad_double_sign.json", b'{"elements": ["--1", 3]}', "two signs"),
        ("bad_plus_minus.json", b'{"elements": ["+-1", 3]}', "+-"),
        ("bad_slash_no_denominator.json", b'{"elements": ["1/", 3]}', "missing denominator"),
        ("bad_slash_no_numerator.json", b'{"elements": ["/2", 3]}', "missing numerator"),
        ("bad_denominator_sign_only.json", b'{"elements": ["1/-", 3]}', "denominator is a sign"),
        ("bad_arabic_digit.json", '{"elements": ["١", 3]}'.encode(), "Arabic-indic digit"),
        ("bad_fullwidth_digit.json", '{"elements": ["１/2", 3]}'.encode(), "full-width digit"),
        ("bad_superscript_digit.json", '{"elements": ["²", 3]}'.encode(), "superscript two"),
        ("bad_underscore.json", b'{"elements": ["1_000", 3]}', "underscore"),
        ("bad_hex_string.json", b'{"elements": ["0x10", 3]}', "hex"),
        ("bad_escaped_nul_element.json", b'{"elements": ["1\\u0000", 3]}', "NUL inside an element"),
        ("bad_escaped_space_element.json", b'{"elements": ["1\\u0020", 3]}', "escaped space"),
        ("bad_control_char_in_string.json", b'{"elements": ["1\t", 3]}', "raw tab inside a string"),
        ("bad_raw_newline_in_string.json", b'{"elements": [1, 3], "note": "a\nb"}', "raw newline in a string"),
        ("bad_invalid_escape.json", b'{"elements": [1, 3], "note": "\\x41"}', "\\x escape"),
        ("bad_short_unicode_escape.json", b'{"elements": [1, 3], "note": "\\u12"}', "short \\u escape"),
        ("bad_uppercase_u_escape.json", b'{"elements": [1, 3], "note": "\\U0041"}', "\\U escape"),
        ("bad_surrogate_then_bad_escape.json", b'{"elements": [1, 3], "note": "\\ud800\\uZZZZ"}',
         "high surrogate followed by an invalid \\u escape"),
        ("bad_missing_elements.json", b'{"note": "no elements"}', "missing key"),
        ("bad_elements_case.json", b'{"Elements": [1, 3]}', "key is case-sensitive"),
        ("bad_elements_null.json", b'{"elements": null}', "elements is null"),
        ("bad_elements_string.json", b'{"elements": "1,3"}', "elements is a string"),
        ("bad_elements_object.json", b'{"elements": {"a": 1, "b": 3}}', "elements is an object"),
        ("bad_no_elements.json", b'{"elements": []}', "zero elements"),
        ("bad_one_element.json", b'{"elements": [5]}', "one element"),
        ("bad_top_array.json", b'[1, 3]', "top level is an array"),
        ("bad_top_string.json", b'"elements"', "top level is a string"),
        ("bad_top_number.json", b'13', "top level is a number"),
        ("bad_duplicate_key.json", b'{"elements": [1, 3], "elements": [1, 3]}', "duplicate key"),
        ("bad_duplicate_key_escaped.json", b'{"elements": [1, 3], "\\u0065lements": [1, 8]}',
         "duplicate key after decoding escapes"),
        ("bad_duplicate_key_nested.json", b'{"elements": [1, 3], "note": {"a": 1, "a": 2}}',
         "duplicate key in an ignored object"),
        ("bad_duplicate_key_surrogate_pair.json",
         '{"elements": [1, 3], "x": {"\\ud83d\\ude00": 1, "\U0001f600": 2}}'.encode(),
         "escaped surrogate pair equals the raw character"),
        ("bad_nesting_129.json", ('{"elements": [1, 3], "note": ' + "[" * 128 + "]" * 128 + "}").encode(),
         "nesting depth 129"),
        ("bad_nesting_deep.json", ('{"elements": [1, 3], "note": ' + "[" * 5000 + "]" * 5000 + "}").encode(),
         "nesting depth 5001 (beyond Python's recursion limit)"),
        # review finding F1: a nested "elements" key never stands in for the top-level one
        ("bad_nested_elements_only.json", b'{"x": {"elements": [1, 3]}}', 'only a nested "elements" key'),
        ("bad_nested_elements_in_array_only.json", b'{"x": [{"elements": [1, 3]}]}',
         'only an "elements" key in an array of objects'),
        ("bad_nested_valid_under_string_top.json", b'{"elements": "1,3", "x": {"elements": [1, 3]}}',
         'top-level "elements" is a string; a valid nested one does not help'),
        ("bad_nested_valid_under_float_top.json", b'{"elements": [1.5, 3], "x": {"elements": [1, 3]}}',
         "top-level element 1.5; a valid nested list does not help"),
        ("bad_nested_valid_under_short_top.json", b'{"x": {"elements": [1, 3]}, "elements": [3]}',
         "top-level list has one element; a valid nested list does not help"),
        ("bad_nested_elements_duplicate.json", b'{"elements": [1, 3], "x": {"elements": [1, 2], "elements": [1, 3]}}',
         'duplicate "elements" key inside a nested object'),
        # review finding F2: escapes and nesting
        ("bad_duplicate_key_raw_vs_escaped_slash.json", b'{"elements": [1, 3], "k": {"/": 1, "\\/": 2}}',
         '"/" and "\\/" are the same key'),
        ("bad_duplicate_key_hex_case.json", b'{"elements": [1, 3], "k": {"\\u00E9": 1, "\\u00e9": 2}}',
         "the same key written with upper- and lowercase \\u hex"),
        ("bad_object_nesting_129.json", ('{"elements": [1, 3], "n": ' + '{"a": ' * 128 + "0" + "}" * 128 + "}")
         .encode(), "object-only nesting depth 129"),
        ("bad_mixed_nesting_129.json", ('{"elements": [1, 3], "n": ' + '[{"a": ' * 64 + "0" + "}]" * 64 + "}")
         .encode(), "alternating array/object nesting depth 129"),
        ("bad_object_nesting_deep.json", ('{"elements": [1, 3], "n": ' + '{"a": ' * 5000 + "0" + "}" * 5000 + "}")
         .encode(), "object-only nesting depth 5001"),
        ("bad_escaped_newline_element.json", b'{"elements": ["1\\n", 3]}', "escaped newline after the digits"),
        ("bad_escaped_newline_denominator.json", b'{"elements": [1, "3/1\\n"]}',
         "escaped newline after the denominator"),
        ("bad_escaped_tab_element.json", b'{"elements": ["\\t1", 3]}', "escaped tab before the digits"),
        ("bad_escaped_cr_element.json", b'{"elements": ["1\\r", 3]}', "escaped carriage return"),
        ("bad_escaped_formfeed_element.json", b'{"elements": [1, "3/1\\f"]}', "escaped form feed"),
        ("bad_escaped_u000a_element.json", b'{"elements": ["1\\u000A", 3]}', "newline written as \\u000A"),
    ]
    # each short escape clashes with the \u escape of the same character (hex partly uppercase)
    for label, esc, uhex in (("b", "b", "0008"), ("f", "f", "000C"), ("n", "n", "000a"), ("r", "r", "000D"),
                             ("t", "t", "0009"), ("quote", '"', "0022"), ("backslash", "\\", "005C"),
                             ("slash", "/", "002f")):
        bad.append((f"bad_duplicate_key_escape_{label}.json",
                    ('{"elements": [1, 3], "k": {"\\' + esc + '": 1, "\\u' + uhex + '": 2}}').encode(),
                    f"keys `\\{esc}` and `\\u{uhex}` are the same"))
    for name, data, desc in bad:
        add(name, data, "malformed", desc, None, "MALFORMED")
    return E


def expected_for(entry):
    if entry.values is None:
        return {k: "MALFORMED" for k in OPTION_SETS}
    return {k: oracle(entry.values, **options_of(args))["verdict"] for k, args in OPTION_SETS.items()}


def manifest_md(entries, manifest):
    lines = [
        "# P02 verifier test corpus",
        "",
        "Generated by `python3 tests/p02/test_verifiers.py --regenerate` (deterministic, "
        f"seed {SEED}). Do not edit by hand: `test_corpus_regenerates_identically` rebuilds "
        "every file and this manifest in a temporary directory and requires byte equality.",
        "",
        "Each file is run through verifier A (`verifiers/p02_verify.py`) and verifier B "
        "(`verifiers/p02_verify.c`) under four option sets. The two outputs must agree line by "
        "line, and the verdict must equal the column below. For well-formed files the verdict "
        "comes from the gmpy2 oracle in the test file. Each file also carries a hand-stated "
        "verdict under `--size any`, which is checked too.",
        "",
        "Verdicts: ACCEPT (exit 0); ACCEPT_ZERO_SQUARE (exit 3: valid only if some a_i*a_j+1 = 0 "
        "counts as 0^2); REJECT (exit 1); MALFORMED (exit 2).",
        "",
        "| option set | flags |",
        "|---|---|",
    ]
    for key, args in OPTION_SETS.items():
        lines.append(f"| {key} | `{' '.join(args) or '(none: exactly 7 elements)'}` |")
    lines += [
        "",
        f"Files: {len(entries)} ({sum(e.kind == 'positive' for e in entries)} positive, "
        f"{sum(e.kind == 'negative' for e in entries)} negative, "
        f"{sum(e.kind == 'malformed' for e in entries)} malformed). "
        "Machine-readable copy: `manifest.json`.",
        "",
        "| file | sha256 | m | default | any | any_strict | any_positive | description |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for e in entries:
        info = manifest["files"][e.name]
        exp = info["expected"]
        m = len(e.values) if e.values is not None else "-"
        desc = e.desc.replace("|", "\\|")
        lines.append(f"| `{e.name}` | `{info['sha256']}` | {m} | {exp['default']} | {exp['any']} | "
                     f"{exp['any_strict']} | {exp['any_positive']} | {desc} |")
    lines += [
        "",
        "## Randomized tests (not stored; regenerated from the seed on every run)",
        "",
        f"* seed `{SEED}`; full run: {FULL_N_RANDOM} unstructured small-height sets, "
        f"{FULL_N_CONSTRUCTED} constructed Diophantine tuples, {FULL_N_NEAR} near-tuples "
        f"({FULL_N_RANDOM + FULL_N_CONSTRUCTED + FULL_N_NEAR} sets), each under the option sets "
        "`--size any`, `--size any --strict --positive` and the default; "
        f"{FULL_N_FUZZ} byte-level JSON mutants (40% of this corpus, 60% of 200 constructed "
        "certificates), under two option sets.",
        "* mutation test: every element of each of the 5 known sextuples under 12 perturbations.",
        f"* bug injection (not part of the normal run): {len(MUTANTS)} planted bugs in the two verifiers, "
        "`python3 tests/p02/test_verifiers.py --mutants`; every one must make the quick suite fail.",
        "",
        "## Commands (from the repository root)",
        "",
        "```sh",
        "python3 tests/p02/test_verifiers.py               # full suite (plain unittest)",
        "python3 -m pytest -q tests/p02/test_verifiers.py  # the same under pytest",
        "python3 tests/p02/test_verifiers.py --regenerate  # rebuild this directory",
        "python3 tests/p02/test_verifiers.py --mutants     # bug injection, 2 mutants at a time",
        "sha256sum tests/p02/data/*.json                   # compare with the table above",
        "```",
        "",
        "Formats, verdict rules and recorded results: `verifiers/P02_VERIFIERS.md`.",
        "",
    ]
    return "\n".join(lines)


def build_corpus(out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    entries = corpus_entries()
    names = [e.name for e in entries]
    assert len(set(names)) == len(names), "duplicate corpus file name"
    manifest = {"format": 1, "seed": SEED, "option_sets": OPTION_SETS, "files": {}}
    for e in entries:
        (out_dir / e.name).write_bytes(e.data)
        manifest["files"][e.name] = {
            "sha256": hashlib.sha256(e.data).hexdigest(),
            "bytes": len(e.data),
            "kind": e.kind,
            "description": e.desc,
            "elements": None if e.values is None else [canon(v) for v in e.values],
            "expected": expected_for(e),
            "expect_any_by_hand": e.expect_any,
            "check_any_by_hand": e.check_any,
        }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    (out_dir / "MANIFEST.md").write_text(manifest_md(entries, manifest))
    return entries, manifest


# ------------------------------------------------------------ running verifiers

_STATE = {}


def _load_a():
    if "A" not in _STATE:
        spec = importlib.util.spec_from_file_location("p02_verify_A_under_test", PY_VERIFIER)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _STATE["A"] = module
    return _STATE["A"]


def _tmpdir():
    if "tmp" not in _STATE:
        _STATE["tmp"] = tempfile.mkdtemp(prefix="p02_verify_test_")
    return Path(_STATE["tmp"])


def compile_c(out_name, extra_flags=(), compiler="gcc", flags=None, source=None, out_dir=None):
    out = (out_dir or _tmpdir()) / out_name
    cmd = [compiler] + list(flags if flags is not None else CFLAGS) + list(extra_flags) + \
          ["-o", str(out), str(source or C_SOURCE), "-lgmp"]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0 or proc.stderr.strip():
        raise AssertionError(f"compile failed: {' '.join(cmd)}\n{proc.stderr}")
    return out


def c_binary():
    if "C" not in _STATE:
        _STATE["C"] = compile_c("p02_verify")
    return _STATE["C"]


def run_c(args, data=None, path=None, binary=None):
    """(exit, stdout lines, stderr) of verifier B; input from a path or stdin bytes."""
    cmd = [str(binary or c_binary())] + list(args) + [str(path) if path is not None else "-"]
    proc = subprocess.run(cmd, input=data if path is None else None, capture_output=True, timeout=600)
    return proc.returncode, proc.stdout.decode().splitlines(), proc.stderr.decode()


def run_a_cli(args, data=None, path=None):
    cmd = [sys.executable, str(PY_VERIFIER)] + list(args) + [str(path) if path is not None else "-"]
    proc = subprocess.run(cmd, input=data if path is None else None, capture_output=True, timeout=600)
    return proc.returncode, proc.stdout.decode().splitlines(), proc.stderr.decode()


def run_a(args, data, stream=False, quiet=False):
    opts = options_of(args)
    return _load_a().render(data, opts["size"], opts["strict"], opts["positive"], quiet=quiet, stream=stream)


def normalize(lines):
    """Drop what may legitimately differ between A and B."""
    out = []
    for line in lines:
        if line.startswith("P02_VERIFIER "):
            continue
        if line.startswith("MALFORMED "):
            out.append("MALFORMED")
            continue
        if line.startswith(("P02_SUMMARY ", "P02_STREAM_SUMMARY ")):
            tag, text = line.split(" ", 1)
            summary = json.loads(text)
            summary.pop("verifier", None)
            summary.pop("error", None)
            out.append(tag + " " + json.dumps(summary, sort_keys=True))
            continue
        out.append(line)
    return out


def summary_of(lines):
    found = [ln for ln in lines if ln.startswith("P02_SUMMARY ")]
    assert len(found) == 1, lines
    summary = json.loads(found[0].split(" ", 1)[1])
    summary.pop("verifier")
    return summary


def split_stream(lines):
    """Stream output -> {line number: block lines}."""
    blocks, current = {}, None
    for line in lines:
        if line.startswith("=== certificate "):
            current = int(line.split()[-1])
            blocks[current] = []
        elif line.startswith("P02_STREAM_SUMMARY "):
            current = None
        elif current is not None:
            blocks[current].append(line)
    return blocks


_PAIR_RE = re.compile(r"pair (\d+) (\d+): a\1\*a\2\+1 = (\S+)(?: = \((\S+)\)\^2(?: ZERO_SQUARE)?| NOT_SQUARE(?: \(negative\))?)$")


def check_block_against_values(test, lines, values):
    """Element lines, pair values and printed roots must match exact values."""
    elems = [ln for ln in lines if re.match(r"a\d+ = ", ln)]
    test.assertEqual(elems, [f"a{i} = {canon(v)}" for i, v in enumerate(values, 1)])
    pairs = [ln for ln in lines if ln.startswith("pair ")]
    test.assertEqual(len(pairs), len(values) * (len(values) - 1) // 2)
    for line in pairs:
        match = _PAIR_RE.match(line)
        test.assertIsNotNone(match, line)
        i, j = int(match.group(1)), int(match.group(2))
        value = values[i - 1] * values[j - 1] + 1
        test.assertEqual(match.group(3), canon(value), line)
        if match.group(4) is not None:
            root = R(match.group(4))
            test.assertTrue(root >= 0 and root * root == value, line)
        else:
            test.assertIsNone(rsqrt(value), line)


# ------------------------------------------------------------------ tests

def setUpModule():
    c_binary()
    _load_a()


def tearDownModule():
    if "tmp" in _STATE:
        shutil.rmtree(_STATE["tmp"], ignore_errors=True)


class TestBuildAndIndependence(unittest.TestCase):
    def test_builds_without_warnings(self):
        for name, compiler, flags in EXTRA_BUILDS:
            if shutil.which(compiler):
                compile_c(name, compiler=compiler, flags=flags)

    def test_python_uses_only_fraction_and_isqrt(self):
        tree = ast.parse(PY_VERIFIER.read_text())
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported |= {a.name for a in node.names}
            elif isinstance(node, ast.ImportFrom):
                imported |= {f"{node.module}.{a.name}" for a in node.names}
        self.assertEqual(imported, {"json", "json.scanner", "re", "sys", "fractions.Fraction", "math.isqrt"})
        self.assertNotIn("float(", PY_VERIFIER.read_text())

    def test_c_uses_integer_arithmetic_only(self):
        src = re.sub(r"/\*.*?\*/", "", C_SOURCE.read_text(), flags=re.S)
        for word in ("double", "float", "mpq_", "mpf_", "sqrt(", "#include <math.h>"):
            self.assertNotIn(word, src)
        self.assertNotIn("python", src.lower())


class TestKnownTuples(unittest.TestCase):
    def test_known_positives(self):
        for name, tup in KNOWN_POSITIVES.items():
            with self.subTest(name=name):
                values = [R(x) for x in tup]
                data = cert_bytes(tup)
                m = len(tup)
                for args, verdict in ((["--size", str(m)], "ACCEPT"), (["--size", "any"], "ACCEPT"),
                                      (["--size", "any", "--strict", "--positive"], "ACCEPT"),
                                      ([], "REJECT")):
                    ca, la = run_a(args, data)
                    cb, lb, err = run_c(args, data)
                    self.assertEqual(err, "")
                    self.assertEqual(normalize(la), normalize(lb))
                    summary = summary_of(lb)
                    self.assertEqual(summary["verdict"], verdict, (name, args))
                    self.assertEqual((ca, cb), (summary["exit"],) * 2)
                    self.assertEqual(summary, oracle(values, **options_of(args)))
                    self.assertEqual(summary["square_pairs"], m * (m - 1) // 2)
                    if verdict == "REJECT":
                        self.assertEqual(summary["reasons"], ["SIZE_MISMATCH"])
                    check_block_against_values(self, lb, values)

    def test_seed_septuples_fail_only_on_extension_pair(self):
        rng = random.Random(SEED + 1)
        for name, tup in SEED_SEPTUPLES.items():
            x, y = tup[5], tup[6]
            orders = [list(range(7))] + [rng.sample(range(7), 7) for _ in range(20)]
            for order in orders:
                with self.subTest(name=name, order=order):
                    shuffled = [tup[i] for i in order]
                    data = cert_bytes(shuffled)
                    pos = sorted([shuffled.index(x) + 1, shuffled.index(y) + 1])
                    for args in ([], ["--size", "7", "--strict", "--positive"]):
                        ca, la = run_a(args, data)
                        cb, lb, _ = run_c(args, data)
                        self.assertEqual((ca, cb), (1, 1))
                        self.assertEqual(normalize(la), normalize(lb))
                        summary = summary_of(la)
                        self.assertEqual(summary["reasons"], ["NOT_SQUARE"])
                        self.assertEqual(summary["nonsquare_list"], [pos])
                        self.assertEqual(summary["square_pairs"], 20)
                        self.assertEqual(summary, oracle([R(v) for v in shuffled], **options_of(args)))
            # x*y + 1 itself: numerator not a square (denominator is: 270^2 resp. 445^2)
            v = R(x) * R(y) + 1
            self.assertIsNone(rsqrt(v))
            self.assertTrue(is_square_int(num_den(v)[1]))

    def test_dujella_formula_reproduces_euler(self):
        e = dujella_extension_5([Q(1), Q(3), Q(8), Q(120)], 1)
        self.assertEqual(e, Q(777480, 8288641))


class TestDegenerate(unittest.TestCase):
    def verdicts(self, data, args):
        ca, la = run_a(args, data)
        cb, lb, err = run_c(args, data)
        self.assertEqual(err, "")
        self.assertEqual(normalize(la), normalize(lb))
        self.assertEqual(ca, cb)
        return ca, (summary_of(la) if ca != 2 else None)

    def test_zero_elements(self):
        for tok in ("0", "-0", "+0", "0/5", "-0/-3", "000/7"):
            code, s = self.verdicts(cert_bytes([1, 3, tok]), ["--size", "any"])
            self.assertEqual(code, 1, tok)
            self.assertEqual(s["reasons"], ["ZERO_ELEMENT"], tok)
        code, s = self.verdicts(b'{"elements": [0, 1]}', ["--size", "any"])
        self.assertEqual((code, s["zero_elements"]), (1, [1]))

    def test_duplicates_by_value(self):
        for a, b in (("1/2", "2/4"), ("1/2", "-1/-2"), ("-1/2", "1/-2"), ("3", "6/2"), ("3", 3),
                     ("+5/7", "0005/0007"), ("7/1", 7), ("-4", "8/-2")):
            code, s = self.verdicts(cert_bytes([a, b]), ["--size", "any"])
            self.assertEqual(code, 1)
            self.assertIn("DUPLICATE", s["reasons"], (a, b))
            self.assertEqual(s["duplicate_pairs"], [[1, 2]])
        code, s = self.verdicts(cert_bytes(["1/2", "1/3"]), ["--size", "any"])
        self.assertEqual(s["duplicate_pairs"], [])

    def test_negative_denominators_and_signs(self):
        # (-3)(-1)+1 = 4: accept; (3)(-1)+1 = -2: reject (negative); (-5)(1)+1 = -4: reject
        for toks, verdict in ((["3/-1", -1], 0), (["-3/-1", -1], 1), ([-5, 1], 1),
                              (["-5/-1", "1/-1"], 1), (["+3/+1", "+1"], 0), (["-1/-3", "8/3"], 1)):
            code, _ = self.verdicts(cert_bytes(toks), ["--size", "any"])
            self.assertEqual(code, verdict, toks)

    def test_square_numerator_or_denominator_only(self):
        cases = [([1, "1/3"], "4/3"), ([1, "-7/9"], "2/9"), (["2/3", "3/2"], "2"), ([2, "12/5"], "29/5")]
        for toks, value in cases:
            data = cert_bytes(toks)
            code, s = self.verdicts(data, ["--size", "any"])
            self.assertEqual((code, s["reasons"]), (1, ["NOT_SQUARE"]))
            _, lines = run_a(["--size", "any"], data)
            self.assertIn(f"pair 1 2: a1*a2+1 = {value} NOT_SQUARE", lines)

    def test_huge_values(self):
        int_quad, rat_triple, quint = huge_examples()
        self.assertGreaterEqual(len(str(int(int_quad[0]))), 300)
        self.assertGreaterEqual(len(str(num_den(rat_triple[0])[1])), 300)
        for values in (int_quad, rat_triple, quint):
            data = cert_bytes([canon(v) for v in values])
            code, s = self.verdicts(data, ["--size", "any"])
            self.assertEqual(code, 0)
            _, lines, _ = run_c(["--size", "any"], data)
            check_block_against_values(self, lines, values)
            for k in range(len(values)):
                bad = list(values)
                bad[k] += Q(1, num_den(bad[k])[1] ** 2)
                code, s = self.verdicts(cert_bytes([canon(v) for v in bad]), ["--size", "any"])
                self.assertEqual(code, 1)
                self.assertEqual(s, oracle(bad, size=None))
        # {(b^2-1)/3, 3} with b = 10^300: the product plus 1 is b^2 (element 1 written unreduced)
        big = 10 ** 300
        code, s = self.verdicts(cert_bytes([f"{big * big - 1}/{3}", "3"]), ["--size", "any"])
        self.assertEqual((code, s["square_pairs"]), (0, 1))  # (b^2-1)/3 * 3 + 1 = b^2

    def test_product_minus_one_conventions(self):
        # Review finding F3: a certificate valid only because some a_i*a_j + 1 = 0 counts as
        # 0^2 must not exit 0. It gets its own verdict ACCEPT_ZERO_SQUARE and exit code 3.
        for toks in ([1, -1, "24/25"], [2, "-1/2", "3/2"], ["-7/3", "3/7"], ["-1/-1", "1/-1"]):
            data = cert_bytes(toks)
            code, s = self.verdicts(data, ["--size", "any"])
            self.assertEqual(code, 3, toks)
            self.assertEqual((s["verdict"], s["exit"], s["reasons"]), ("ACCEPT_ZERO_SQUARE", 3, []))
            for runner in (run_a_cli, run_c):
                code, lines, _ = runner(["--size", "any"], data)
                self.assertEqual((code, lines[-2]), (3, "VERDICT ACCEPT_ZERO_SQUARE"), toks)
            self.assertEqual(s["flags"], ["ZERO_SQUARE"])
            self.assertEqual(s["zero_square_pairs"], 1)
            _, lines = run_a(["--size", "any"], data)
            self.assertTrue(any(ln.startswith("WARNING ZERO_SQUARE pair 1 2") for ln in lines))
            code, s = self.verdicts(data, ["--size", "any", "--strict"])
            self.assertEqual(code, 1)
            self.assertEqual(s["reasons"], ["ZERO_SQUARE_STRICT"])
            self.assertEqual(s["flags"], ["ZERO_SQUARE"])
            code, s = self.verdicts(data, ["--size", "any", "--positive"])
            self.assertEqual(code, 1)  # a*b = -1 forces a negative element
            self.assertEqual(s["flags"], ["ZERO_SQUARE"])
        # a zero square next to a real failure is a plain REJECT (exit 1), still flagged
        code, s = self.verdicts(cert_bytes([1, -1, 5]), ["--size", "any"])
        self.assertEqual((code, s["reasons"], s["flags"]), (1, ["NOT_SQUARE"], ["ZERO_SQUARE"]))
        # the clean accept keeps exit 0
        code, s = self.verdicts(cert_bytes([1, 3]), ["--size", "any"])
        self.assertEqual((code, s["verdict"], s["flags"]), (0, "ACCEPT", []))

    def test_size_option(self):
        data = cert_bytes([1, 3, 8])
        for args, code in (([], 1), (["--size", "3"], 0), (["--size=3"], 0), (["--size", "003"], 0),
                           (["--size", "4"], 1), (["--size", "2"], 1), (["--size", "any"], 0),
                           (["--size", "7"], 1)):
            ca, la, _ = run_a_cli(args, data)
            cb, lb, _ = run_c(args, data)
            self.assertEqual((ca, cb), (code, code), args)
            self.assertEqual(normalize(la), normalize(lb))
        _, lines, _ = run_c([], data)
        self.assertIn("SIZE_MISMATCH m=3 required=7", lines)


class TestCorpus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((DATA / "manifest.json").read_text())

    def test_sha256(self):
        files = sorted(p.name for p in DATA.glob("*.json") if p.name != "manifest.json")
        self.assertEqual(files, sorted(self.manifest["files"]))
        for name, info in self.manifest["files"].items():
            data = (DATA / name).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), info["sha256"], name)

    def test_corpus_regenerates_identically(self):
        out = _tmpdir() / "regen"
        build_corpus(out)
        for path in sorted(out.iterdir()):
            self.assertEqual(path.read_bytes(), (DATA / path.name).read_bytes(), path.name)
        self.assertEqual(sorted(p.name for p in out.iterdir()), sorted(p.name for p in DATA.iterdir()
                                                                        if p.is_file()))

    def test_every_file_every_option_set(self):
        for name, info in sorted(self.manifest["files"].items()):
            path = DATA / name
            data = path.read_bytes()
            values = None if info["elements"] is None else [R(x) for x in info["elements"]]
            for key, args in OPTION_SETS.items():
                with self.subTest(file=name, options=key):
                    expected = info["expected"][key]
                    ca, la = run_a(args, data)
                    cb, lb, err = run_c(args, path=path)
                    self.assertEqual(err, "")
                    self.assertEqual(normalize(la), normalize(lb))
                    code = VERDICT_CODE[expected]
                    self.assertEqual((ca, cb), (code, code))
                    self.assertEqual(lb[-1].split()[0], "P02_SUMMARY")
                    if values is not None:
                        want = oracle(values, **options_of(args))
                        self.assertEqual(want["verdict"], expected)
                        self.assertEqual(summary_of(lb), want)
                        check_block_against_values(self, lb, values)
                    if key == "any":
                        self.assertEqual(expected, info["expect_any_by_hand"])
                        for field, value in info["check_any_by_hand"].items():
                            self.assertEqual(summary_of(lb)[field], value, field)
            # the CLI of A agrees with the in-process call
            ca, la, err = run_a_cli([], path=path)
            self.assertEqual(err, "")
            self.assertEqual(la, run_a([], data)[1])

    def test_sanitizers(self):
        # Skipped only if the toolchain cannot build and run a trivial program with the
        # sanitizers. Otherwise any compile error or warning in B's ASan/UBSan build fails.
        flags = SANITIZER_FLAGS
        probe = _tmpdir() / "asan_probe.c"
        probe.write_text("int main(void) { return 0; }\n")
        built = subprocess.run(["gcc"] + flags + ["-o", str(probe.with_suffix("")), str(probe)],
                               capture_output=True, text=True)
        if built.returncode != 0 or subprocess.run([str(probe.with_suffix(""))]).returncode != 0:
            self.skipTest("toolchain cannot build and run -fsanitize=address,undefined: " + built.stderr)
        asan = compile_c("p02_asan", flags=flags)
        for name in sorted(self.manifest["files"]):
            for args in ([], ["--size", "any", "--strict"], ["--size", "any", "--quiet"]):
                code, out, err = run_c(args, path=DATA / name, binary=asan)
                ref = run_c(args, path=DATA / name)
                self.assertEqual(err, "", name)
                self.assertEqual((code, out), ref[:2], name)
        for data, want, desc in JSON_EDGE_CASES:
            code, _, err = run_c(["--size", "any"], data, binary=asan)
            self.assertEqual((code, err), (want, ""), desc)
        blob = fuzz_blob(random.Random(SEED + 77), 2000)
        path = _tmpdir() / "fuzz_asan.jsonl"
        path.write_bytes(blob)
        code, out, err = run_c(["--stream", "--size", "any"], path=path, binary=asan)
        self.assertEqual(err, "")
        self.assertEqual((code, out), run_c(["--stream", "--size", "any"], path=path)[:2])


class TestMutations(unittest.TestCase):
    MUTATIONS = {
        "plus_1_over_q2": lambda v: v + Q(1, num_den(v)[1] ** 2),
        "minus_1_over_q2": lambda v: v - Q(1, num_den(v)[1] ** 2),
        "plus_1": lambda v: v + 1,
        "minus_1": lambda v: v - 1,
        "times_2": lambda v: v * 2,
        "half": lambda v: v / 2,
        "numerator_plus_1": lambda v: Q(num_den(v)[0] + 1, num_den(v)[1]),
        "denominator_plus_1": lambda v: Q(num_den(v)[0], num_den(v)[1] + 1),
        "negate": lambda v: -v,
        "reciprocal": lambda v: 1 / v,
        "plus_1e-30": lambda v: v + Q(1, 10 ** 30),
        "times_4": lambda v: v * 4,
    }

    def test_perturbed_sextuples_rejected(self):
        lines, cases = [], []
        for name in SEXTUPLES:
            values = [R(x) for x in KNOWN_POSITIVES[name]]
            for k in range(6):
                for mname, fn in self.MUTATIONS.items():
                    bad = list(values)
                    bad[k] = fn(bad[k])
                    cases.append((name, k, mname, bad))
                    lines.append(json.dumps({"elements": [canon(v) for v in bad]}))
        blob = ("\n".join(lines) + "\n").encode()
        for args in (["--size", "6"], ["--size", "any"]):
            path = _tmpdir() / "mutations.jsonl"
            path.write_bytes(blob)
            cb, lb, _ = run_c(["--stream"] + args, path=path)
            ca, la = run_a(args, blob, stream=True)
            self.assertEqual(normalize(la), normalize(lb))
            blocks = split_stream(lb)
            self.assertEqual(len(blocks), len(cases))
            for number, (name, k, mname, bad) in enumerate(cases, 1):
                summary = summary_of(blocks[number])
                self.assertEqual(summary["verdict"], "REJECT", (name, k, mname))
                self.assertEqual(summary, oracle(bad, **options_of(args)))
            self.assertEqual((ca, cb), (1, 1))

    def test_representation_changes_keep_acceptance(self):
        rng = random.Random(SEED + 2)
        lines, cases = [], []
        for name in SEXTUPLES + ["euler_quintuple", "seed1_quintuple", "seed2_quintuple"]:
            values = [R(x) for x in KNOWN_POSITIVES[name]]
            for _ in range(40):
                order = rng.sample(range(len(values)), len(values))
                shuffled = [values[i] for i in order]
                cases.append(shuffled)
                lines.append(random_cert_line(rng, shuffled))
        blob = ("\n".join(lines) + "\n").encode()
        path = _tmpdir() / "reps.jsonl"
        path.write_bytes(blob)
        cb, lb, _ = run_c(["--stream", "--size", "any", "--strict", "--positive"], path=path)
        ca, la = run_a(["--size", "any", "--strict", "--positive"], blob, stream=True)
        self.assertEqual((ca, cb), (0, 0))
        self.assertEqual(normalize(la), normalize(lb))
        blocks = split_stream(lb)
        for number, values in enumerate(cases, 1):
            check_block_against_values(self, blocks[number], values)


def random_sets(rng):
    """(label, values) for the randomized agreement test."""
    out = []
    for _ in range(N_RANDOM):
        height = rng.choice([2, 3, 5, 10, 30])
        m = rng.randint(2, 8)
        out.append(("random", [rand_rat(rng, height, nonzero=rng.random() < 0.9) for _ in range(m)]))
    pool = known_tuple_values()
    for _ in range(N_CONSTRUCTED):
        t = constructed_tuple(rng)
        if len(t) > 2 and rng.random() < 0.2:
            t = rng.sample(t, rng.randint(2, len(t)))
        else:
            rng.shuffle(t)
        pool.append(t)
        out.append(("constructed", t))
    for _ in range(N_NEAR):
        base = rng.choice(pool[:9]) if rng.random() < 0.4 else rng.choice(pool)
        out.append(("near", mutate_tuple(rng, base, pool)))
    return out


class TestRandomAgreement(unittest.TestCase):
    def test_random_sets(self):
        rng = random.Random(SEED)
        sets = random_sets(rng)
        self.assertGreaterEqual(len(sets), 20000 if not QUICK else 4500)
        text_rng = random.Random(SEED + 3)
        blob = ("\n".join(random_cert_line(text_rng, v) for _, v in sets) + "\n").encode()
        path = _tmpdir() / "random.jsonl"
        path.write_bytes(blob)
        stats = {}
        for args in (["--size", "any"], ["--size", "any", "--strict", "--positive"], []):
            cb, lb, err = run_c(["--stream"] + args, path=path)
            ca, la = run_a(args, blob, stream=True)
            self.assertEqual(err, "")
            self.assertEqual(ca, cb)
            self.assertEqual(normalize(la), normalize(lb))
            blocks = split_stream(lb)
            self.assertEqual(len(blocks), len(sets))
            for number, (label, values) in enumerate(sets, 1):
                summary = summary_of(blocks[number])
                want = oracle(values, **options_of(args))
                if summary != want:
                    self.fail(f"set {number} ({label}) {args}: {summary} != {want}")
                key = (" ".join(args) or "default", label, summary["verdict"])
                stats[key] = stats.get(key, 0) + 1
                if args == ["--size", "any"] and (summary["verdict"] == "ACCEPT" or number % 7 == 0):
                    check_block_against_values(self, blocks[number], values)
        def count(verdict):
            return sum(n for (a, _, v), n in stats.items() if a == "--size any" and v == verdict)

        accepted = count("ACCEPT") + count("ACCEPT_ZERO_SQUARE")
        zero_sq = sum(1 for _, v in sets if oracle(v, size=None)["zero_square_pairs"])
        # the corpus of random sets must be meaningful: many positives, negatives and zero squares
        self.assertGreater(accepted, len(sets) // 4)
        self.assertGreater(count("ACCEPT"), len(sets) // 10)
        self.assertGreater(count("ACCEPT_ZERO_SQUARE"), 100 if not QUICK else 20)
        self.assertGreater(len(sets) - accepted, len(sets) // 4)
        self.assertGreater(zero_sq, 100 if not QUICK else 20)
        if os.environ.get("P02_TEST_VERBOSE"):
            for key in sorted(stats):
                print(key, stats[key], file=sys.stderr)
            print("sets with a zero square:", zero_sq, file=sys.stderr)


INTERESTING = [b'"', b"1/0", b"\\u0000", b"\\ud800", b"NaN", b"1e5", b"-0", b"[]", b"{}", b",", b":",
               b'"elements":[1,3]', b"\xef\xbb\xbf", b"\\", b"/", b"-", b"+", b"0", b"9", b".", b"e",
               b"\xc0", b"\xff", b"\xed\xa0\x80", b"\x00", b" ", b"\t", b"\r", b"true", b"null", b"]", b"}"]


def mutate_bytes(rng, data):
    data = bytearray(data)
    for _ in range(rng.randint(1, 3)):
        op = rng.randrange(6)
        pos = rng.randrange(len(data) + 1)
        if op == 0 and data:
            k = rng.randrange(len(data))
            data[k] ^= 1 << rng.randrange(8)
        elif op == 1 and data:
            del data[pos:pos + rng.randint(1, 4)]
        elif op == 2:
            data[pos:pos] = bytes([rng.randrange(256)])
        elif op == 3:
            data[pos:pos] = rng.choice(INTERESTING)
        elif op == 4 and data:
            a = rng.randrange(len(data))
            data[pos:pos] = data[a:a + rng.randint(1, 12)]
        else:
            data[pos:pos + rng.randint(0, 3)] = rng.choice(INTERESTING)
    return bytes(b if b != 0x0A else 0x20 for b in data)


def fuzz_blob(rng, count):
    """count byte-level mutants, one per line: 40% of a corpus file, 60% of a constructed certificate."""
    files = [p.read_bytes().replace(b"\n", b" ") for p in sorted(DATA.glob("*.json"))
             if p.name != "manifest.json" and p.stat().st_size < 20000]
    constructed = [random_cert_line(rng, constructed_tuple(rng)).encode() for _ in range(200)]
    return b"\n".join(mutate_bytes(rng, rng.choice(files if rng.random() < 0.4 else constructed))
                      for _ in range(count)) + b"\n"


_E = b'{"elements":[1,3]'  # 1*3+1 = 2^2: ACCEPT once the object is closed validly
# Hand-made strict-JSON and element edge cases (from the adversarial review of 2026-09-24).
# (input, exit code under --size any, what it tests). The codes follow from RFC 8259 and the
# certificate format: 0 ACCEPT, 1 REJECT, 2 MALFORMED, 3 ACCEPT_ZERO_SQUARE.
JSON_EDGE_CASES = [
    # escapes and keys
    (_E + b',"n":"\\b\\f\\n\\r\\t\\"\\\\\\/"}', 0, "every short escape in an ignored string"),
    (_E + b',"n":"\\u00E9\\uD83D\\uDE00\\uABCD"}', 0, "uppercase hex in \\u escapes"),
    (b'{"elements":["\\u002B1","\\u002d3/\\u002D1"]}', 0, "escaped signs: +1 and -3/-1"),
    (b'{"\\u0065\\u006C\\u0065\\u006D\\u0065\\u006E\\u0074\\u0073":[1,3]}', 0, "fully escaped key"),
    (_E + b',"n":"\\a"}', 2, "escape \\a"),
    (_E + b',"n":"\\\'"}', 2, "escape \\'"),
    (_E + b',"n":"\\u00g0"}', 2, "non-hex digit in \\u"),
    (_E + b',"n":"\\ud800\\u0041"}', 0, "high surrogate, then a non-surrogate escape"),
    (_E + b',"n":"\\udc00\\ud800"}', 0, "reversed surrogates"),
    (_E + b',"\\ud800":1,"\\ud800":2}', 2, "duplicate lone-surrogate keys"),
    (_E + b',"\\ud800\\u0041":1,"\\ud800A":2}', 2, "duplicate keys: escaped A vs raw A after a surrogate"),
    (_E + b',"\\ud800\\udc00":1,"\\ud800\\uDC00":2}', 2, "duplicate keys: hex case in a surrogate pair"),
    (_E + b',"a\\u0000":1,"a":2}', 0, "keys differing by a trailing NUL"),
    (_E + b',"a\\u0000":1,"a\\u0000":2}', 2, "duplicate NUL-suffixed keys"),
    # UTF-8
    (_E + b',"n":"\x7f"}', 0, "raw DEL"),
    (_E + b',"n":"\xe2\x80\xa8\xe2\x80\xa9"}', 0, "raw U+2028 U+2029"),
    (_E + b',"n":"\xef\xbf\xbf\xef\xbf\xbe"}', 0, "noncharacters U+FFFF U+FFFE"),
    (_E + b',"n":"\xf4\x8f\xbf\xbf"}', 0, "U+10FFFF"),
    (_E + b',"n":"\xed\x9f\xbf\xee\x80\x80"}', 0, "U+D7FF U+E000"),
    (_E + b',"n":"\xe0\xa0\x80\xc2\x80"}', 0, "U+0800 U+0080"),
    (_E + b',"n":"\xe0\x9f\xbf"}', 2, "overlong 3-byte form"),
    (_E + b',"n":"\xf0\x8f\xbf\xbf"}', 2, "overlong 4-byte form"),
    (_E + b',"n":"\xf8\x88\x80\x80\x80"}', 2, "5-byte sequence"),
    (_E + b',"n":"\x80"}', 2, "lone continuation byte"),
    (_E + b',"n":"\xc3("}', 2, "lead byte followed by ASCII"),
    # whitespace
    (_E + b'}\x0c', 2, "form feed is not JSON whitespace"),
    (_E + b'}\x0b', 2, "vertical tab is not JSON whitespace"),
    (_E + b'}\xc2\xa0', 2, "trailing NBSP"),
    (b'\xc2\xa0' + _E + b'}', 2, "leading NBSP"),
    (_E + b'}\n\n\r\n\t ', 0, "trailing whitespace"),
    (b' \r\n\t' + _E + b'}', 0, "leading whitespace"),
    (b'{"elements":[ 1 , 3 ]  }', 0, "spaces around the elements"),
    # numbers and literals in ignored fields
    (_E + b',"n":1.}', 2, "1."), (_E + b',"n":.5}', 2, ".5"), (_E + b',"n":1.e5}', 2, "1.e5"),
    (_E + b',"n":1e}', 2, "1e"), (_E + b',"n":1e+}', 2, "1e+"), (_E + b',"n":-01}', 2, "-01"),
    (_E + b',"n":-}', 2, "lone minus"), (_E + b',"n":0x1}', 2, "hex number"),
    (_E + b',"n":1E+05}', 0, "1E+05"), (_E + b',"n":-0.0e-0}', 0, "-0.0e-0"),
    (_E + b',"n":tru}', 2, "tru"), (_E + b',"n":True}', 2, "True"), (_E + b',"n":nulll}', 2, "nulll"),
    (_E + b',"x":' + b"1" * 20000 + b"}", 0, "20000-digit ignored integer"),
    # structure
    (b'{,' + _E[1:] + b'}', 2, "leading comma in the object"),
    (b'{"elements":[,1,3]}', 2, "leading comma in the array"),
    (b'{"elements":[1,,3]}', 2, "double comma"),
    (b'{"elements" [1,3]}', 2, "missing colon"),
    (b'{"elements"::[1,3]}', 2, "double colon"),
    (_E + b',"e":{},"f":[],"g":[[],{}],"h":""}', 0, "empty containers"),
    (_E + b',"":{"":{"":[]}}}', 0, "nested empty keys"),
    # elements
    (b'{"elements":["+1","+3/+1"]}', 0, "plus signs"),
    (b'{"elements":["-1/-1","3/1"]}', 0, "double negative"),
    (b'{"elements":["1/2","-1/2"]}', 1, "-1/4+1 = 3/4 is not a square"),
    (b'{"elements":["1\\/2",3]}', 1, "escaped slash: 1/2*3+1 = 5/2"),
    (b'{"elements":["\\u0031\\u002f\\u0032","\\u0033"]}', 1, "fully escaped 1/2 and 3"),
    (b'{"elements":["1/+0",3]}', 2, "denominator +0"),
    (b'{"elements":["+/1",3]}', 2, "sign without digits"),
    (b'{"elements":["1/2/",3]}', 2, "trailing slash"),
    (b'{"elements":["1//2",3]}', 2, "adjacent slashes"),
    (b'{"elements":["1\\\\2",3]}', 2, "backslash in an element"),
    (b'{"elements":[' + b"1" * 5000 + b",3]}", 1, "5000-digit JSON integer element (3r+1 is not a square)"),
    (b'{"elements":[-0,3]}', 1, "JSON -0 is the element 0"),
    (b'{"elements":[1,-3]}', 1, "1*(-3)+1 = -2"),
    (b'{"elements":["1","-1"]}', 3, "1*(-1)+1 = 0: zero square"),
    # trailing data and truncation at every parser state
    (_E + b'}\x00', 2, "trailing NUL"), (b'\x00' + _E + b'}', 2, "leading NUL"),
    (_E + b'}{', 2, "trailing brace"), (_E + b'}]', 2, "trailing bracket"), (_E + b'}"', 2, "trailing quote"),
    (_E, 2, "unterminated object"), (_E + b',"n":"', 2, "unterminated string"),
    (_E + b',"n":"\\', 2, "backslash at the end"), (_E + b',"n":"\\u12', 2, "short \\u escape at the end"),
    (_E + b',"n":"\\ud800\\u', 2, "surrogate, then a truncated escape"),
    (_E + b',"n":"\\ud800\\ud', 2, "surrogate, then a truncated escape (2)"),
    (_E + b',"n":"\\ud800\\udc0', 2, "surrogate, then a truncated low surrogate"),
    (_E + b',"n":"\\ud800\\udc0"}', 2, "surrogate, then a 3-digit escape and a quote"),
    (_E + b',"n":"\\ud800\\udc00', 2, "surrogate pair, then the end"),
    (_E + b',"n":"\\ud800"', 2, "lone surrogate string, then the end"),
    (_E + b',"n":t', 2, "t at the end"), (_E + b',"n":-', 2, "- at the end"),
    (_E + b',"n":1e', 2, "1e at the end"), (_E + b',"n":1.', 2, "1. at the end"),
    (_E + b',"n":[', 2, "[ at the end"), (_E + b',"n":{', 2, "{ at the end"),
    (_E + b',"n":{"', 2, '{" at the end'), (_E + b',"n":{"a"', 2, '{"a" at the end'),
    (_E + b',"n":{"a":', 2, '{"a": at the end'),
    (b'{"elements":[1', 2, "integer element at the end"), (b'{"elements":["1', 2, "string element at the end"),
    (b'{"elements":["1"', 2, "string element, then the end"), (b'{"elements":', 2, "key and colon, then the end"),
    (b'{"elements"', 2, "key, then the end"), (b'{"elem', 2, "truncated key"), (b"{", 2, "lone brace"),
]


class TestFuzzAndCli(unittest.TestCase):
    def test_json_edge_cases(self):
        self.assertEqual(len({data for data, _, _ in JSON_EDGE_CASES}), len(JSON_EDGE_CASES))
        for data, want, desc in JSON_EDGE_CASES:
            with self.subTest(case=desc):
                ca, la = run_a(["--size", "any"], data)
                cb, lb, err = run_c(["--size", "any"], data)
                self.assertEqual((ca, cb, err), (want, want, ""))
                self.assertEqual(normalize(la), normalize(lb))

    def test_json_fuzz_agreement(self):
        blob = fuzz_blob(random.Random(SEED + 5), N_FUZZ)
        path = _tmpdir() / "fuzz.jsonl"
        path.write_bytes(blob)
        for args in (["--size", "any"], ["--strict", "--quiet"]):
            cb, lb, err = run_c(["--stream"] + args, path=path)
            ca, la = run_a(args, blob, stream=True, quiet="--quiet" in args)
            self.assertEqual(err, "")
            self.assertEqual(ca, cb)
            na, nb = normalize(la), normalize(lb)
            if na != nb:
                for x, y in zip(na, nb):
                    if x != y:
                        self.fail(f"A/B disagree: {x!r} vs {y!r}")
                self.fail("A/B outputs differ in length")
            counts = json.loads(lb[-1].split(" ", 1)[1])
            self.assertEqual(counts["certificates"], len(split_stream(lb)))
            if os.environ.get("P02_TEST_VERBOSE"):
                print("fuzz", args, counts, file=sys.stderr)
            if args == ["--size", "any"]:
                self.assertGreater(counts["malformed"], N_FUZZ // 5)
                self.assertGreater(counts["accept"] + counts["accept_zero_square"] + counts["reject"],
                                   N_FUZZ // 20)

    def test_stream_details(self):
        data = b'\n{"elements":[1,3]}\r\n  \n{"elements":[1,2]}\n{bad\n\t\n'
        for runner in ("A", "B"):
            if runner == "A":
                code, lines = run_a(["--size", "any"], data, stream=True)
            else:
                code, lines, _ = run_c(["--stream", "--size", "any"], data)
            self.assertEqual(code, 2)
            self.assertEqual(sorted(split_stream(lines)), [2, 4, 5])
            tail = json.loads(lines[-1].split(" ", 1)[1])
            self.assertEqual((tail["certificates"], tail["accept"], tail["accept_zero_square"],
                              tail["reject"], tail["malformed"]), (3, 1, 0, 1, 1))
        for data in (b"", b"\n \n"):
            code_a, la = run_a([], data, stream=True)
            code_b, lb, _ = run_c(["--stream"], data)
            self.assertEqual((code_a, code_b), (2, 2))
            self.assertIn("NO_CERTIFICATES", la)
            self.assertEqual(normalize(la), normalize(lb))

    def test_stream_blank_is_space_tab_cr_only(self):
        # Review finding F2: a line of only VT (\x0b) or FF (\x0c) is not blank. It is a
        # certificate, and a MALFORMED one (VT and FF are not JSON whitespace).
        data = (b'{"elements":[1,3]}\n\x0b\n\x0c\n \x0c \n\r\n\t \r\n'
                b'{"elements":[1,3]}\x0b\n\x0b{"elements":[1,3]}\n')
        for runner in ("A", "B"):
            if runner == "A":
                code, lines = run_a(["--size", "any"], data, stream=True)
            else:
                code, lines, _ = run_c(["--stream", "--size", "any"], data)
            blocks = split_stream(lines)
            self.assertEqual(sorted(blocks), [1, 2, 3, 4, 7, 8], runner)
            self.assertEqual([b[-2] for _, b in sorted(blocks.items())],
                             ["VERDICT ACCEPT"] + ["VERDICT MALFORMED"] * 5, runner)
            tail = json.loads(lines[-1].split(" ", 1)[1])
            self.assertEqual((code, tail["certificates"], tail["accept"], tail["malformed"]), (2, 6, 1, 5))
        self.assertEqual(normalize(run_a(["--size", "any"], data, stream=True)[1]),
                         normalize(run_c(["--stream", "--size", "any"], data)[1]))

    def test_stream_exit_is_worst_verdict(self):
        # ACCEPT (0) < ACCEPT_ZERO_SQUARE (3) < REJECT (1) < MALFORMED (2), not numeric order.
        ok, zsq, rej, bad = '{"elements":[1,3]}', '{"elements":[1,-1]}', '{"elements":[1,2]}', "{bad"
        cases = [([ok], 0), ([ok, zsq], 3), ([zsq, ok], 3), ([zsq, rej], 1), ([rej, zsq], 1),
                 ([zsq, bad], 2), ([bad, zsq], 2), ([ok, rej, zsq, bad, ok], 2), ([zsq, zsq], 3)]
        for lines, want in cases:
            data = ("\n".join(lines) + "\n").encode()
            with self.subTest(lines=lines):
                ca, la, _ = run_a_cli(["--stream", "--size", "any"], data)
                cb, lb, _ = run_c(["--stream", "--size", "any"], data)
                self.assertEqual((ca, cb), (want, want))
                self.assertEqual(normalize(la), normalize(lb))
                tail = json.loads(lb[-1].split(" ", 1)[1])
                self.assertEqual(tail["exit"], want)
                self.assertEqual(tail["accept_zero_square"], lines.count(zsq))
        data = (zsq + "\n").encode()
        self.assertEqual(run_c(["--stream", "--size", "any", "--strict"], data)[0], 1)
        self.assertEqual(run_a_cli(["--stream", "--size", "any", "--strict"], data)[0], 1)

    def test_only_top_level_elements_key(self):
        # Review finding F1: m and the element lines come from the top-level key only.
        cases = [('{"elements":[1,2],"x":{"elements":[1,3]}}', ["1", "2"], 1),
                 ('{"x":{"elements":[5,7]},"elements":[1,3]}', ["1", "3"], 0),
                 ('{"x":[{"elements":[1,3]}],"elements":[1,3,8],"y":{"z":{"elements":[2]}}}', ["1", "3", "8"], 0)]
        for text, elems, want in cases:
            for runner in (run_a_cli, run_c):
                code, lines, _ = runner(["--size", "any"], text.encode())
                self.assertEqual(code, want, text)
                self.assertIn(f"m={len(elems)}", lines)
                self.assertEqual([ln for ln in lines if re.match(r"a\d+ = ", ln)],
                                 [f"a{i} = {e}" for i, e in enumerate(elems, 1)])
        for text in ('{"x":{"elements":[1,3]}}', '{"elements":{"elements":[1,3]}}'):
            self.assertEqual(run_a_cli(["--size", "any"], text.encode())[0], 2)
            self.assertEqual(run_c(["--size", "any"], text.encode())[0], 2)

    def test_a_refuses_pure_python_json_scanner(self):
        # Review finding F6: CPython's pure-Python JSON scanner accepts "\u1_23" and non-ASCII
        # digits after an ASCII one. A must refuse to give a verdict if that scanner is in use.
        cases = ['{"elements":[1,3],"n":"\\u1_23"}', '{"elements":["1","3"],"n":"\\u\u0661\u0662\u0663\u0664"}',
                 '{"elements":["\\u0_31","3"]}', '{"elements":[1\u0661,3]}', '{"elements":[1,3]}']
        prelude = ("import json.scanner, runpy, sys\n"
                   "json.scanner.make_scanner = json.scanner.py_make_scanner\n")
        tail = ("path = sys.argv[1]\n"
                "sys.argv = [path, '--size', 'any', '-']\n"
                "runpy.run_path(path, run_name='__main__')\n")
        for extra in ("", "json.scanner.c_make_scanner = None\n"):
            for text in cases:
                with self.subTest(extra=extra, text=text):
                    proc = subprocess.run([sys.executable, "-c", prelude + extra + tail, str(PY_VERIFIER)],
                                          input=text.encode(), capture_output=True, timeout=60)
                    self.assertEqual(proc.returncode, 2)
                    self.assertIn(b"INTERNAL_ERROR", proc.stderr)
                    self.assertNotIn(b"VERDICT", proc.stdout)
        # with the C scanner (normal use) the first four are MALFORMED, the last is ACCEPT
        for text, want in zip(cases, (2, 2, 2, 2, 0)):
            self.assertEqual(run_a_cli(["--size", "any"], text.encode())[0], want, text)
            self.assertEqual(run_c(["--size", "any"], text.encode())[0], want, text)

    def test_output_errors_are_not_verdicts(self):
        # Review finding F7: a failed write is never exit 0, 1 or 3. A exits 2 with OUTPUT_ERROR,
        # also with PYTHONUNBUFFERED=1, where a short write used to be dropped silently.
        cert = DATA / "pos_pair_1_3.json"
        commands = {"A": [sys.executable, str(PY_VERIFIER)], "B": [str(c_binary())]}
        envs = {"buffered": {k: v for k, v in os.environ.items() if k != "PYTHONUNBUFFERED"},
                "unbuffered": dict(os.environ, PYTHONUNBUFFERED="1")}
        if Path("/dev/full").exists():
            for (name, cmd), env, args in itertools.product(
                    commands.items(), envs.values(), (["--size", "any", str(cert)], ["--help"])):
                with open("/dev/full", "wb") as full:
                    proc = subprocess.run(cmd + args, stdout=full, stderr=subprocess.PIPE, env=env, timeout=60)
                self.assertEqual(proc.returncode, 2, (name, args))
                self.assertIn(b"OUTPUT_ERROR", proc.stderr, (name, args))
        # file descriptor 1 closed (stdout), or 0 closed with input "-" (stdin): also no verdict
        for (name, cmd), args in itertools.product(commands.items(), (["--size", "any", str(cert)], ["--help"])):
            proc = subprocess.run(cmd + args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60,
                                  preexec_fn=lambda: os.close(1))
            self.assertEqual((proc.returncode, proc.stdout), (2, b""), (name, args))
            self.assertIn(b"OUTPUT_ERROR", proc.stderr, (name, args))
        for name, cmd in commands.items():
            proc = subprocess.run(cmd + ["--size", "any", "-"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, timeout=60, preexec_fn=lambda: os.close(0))
            self.assertEqual((proc.returncode, proc.stdout), (2, b""), name)
            self.assertIn(b"CANNOT_READ", proc.stderr, name)
        line = json.dumps({"elements": SEED1_Q + SEED1_EXT})
        path = _tmpdir() / "closed_pipe.jsonl"
        path.write_text((line + "\n") * 3000)  # about 4 MB of output
        for (name, cmd), env in itertools.product(commands.items(), envs.values()):
            proc = subprocess.Popen(cmd + ["--stream", str(path)], stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, env=env)
            proc.stdout.read(10)
            proc.stdout.close()
            err = proc.stderr.read()
            proc.stderr.close()
            code = proc.wait(timeout=120)
            if name == "A":
                self.assertEqual(code, 2, err)
                self.assertIn(b"OUTPUT_ERROR", err)
            else:  # B is killed by SIGPIPE (the Unix default) or exits 2
                self.assertIn(code, (2, -signal.SIGPIPE))

    def test_quiet(self):
        data = cert_bytes(SEED1_Q + SEED1_EXT)
        for runner in (lambda a: run_a(a, data, quiet="--quiet" in a)[1], lambda a: run_c(a, data)[1]):
            full, quiet = runner([]), runner(["--quiet"])
            self.assertEqual([ln for ln in full if not re.match(r"(a\d+ = |pair )", ln)], quiet)

    def test_cli_errors(self):
        good = cert_bytes([1, 3])
        for args in (["--size"], ["--size", "1"], ["--size", "0"], ["--size", "-3"], ["--size", "x"],
                     ["--size", ""], ["--size", "1000001"], ["--size", "12345678"], ["--size=ANY"],
                     ["--bogus"], ["-x"], ["--sizes", "3"]):
            ca, _, ea = run_a_cli(args, good)
            cb, _, eb = run_c(args, good)
            self.assertEqual((ca, cb), (2, 2), args)
            self.assertIn("USAGE_ERROR", ea)
            self.assertIn("USAGE_ERROR", eb)
        missing = _tmpdir() / "does_not_exist.json"
        self.assertEqual(run_a_cli([], path=missing)[0], 2)
        self.assertEqual(run_c([], path=missing)[0], 2)
        cmd_a = [sys.executable, str(PY_VERIFIER), "a.json", "b.json"]
        cmd_b = [str(c_binary()), "a.json", "b.json"]
        self.assertEqual(subprocess.run(cmd_a, capture_output=True).returncode, 2)
        self.assertEqual(subprocess.run(cmd_b, capture_output=True).returncode, 2)
        self.assertEqual(subprocess.run([str(c_binary())], capture_output=True).returncode, 2)
        self.assertEqual(subprocess.run([sys.executable, str(PY_VERIFIER)], capture_output=True).returncode, 2)
        for cmd in ([sys.executable, str(PY_VERIFIER), "--help"], [str(c_binary()), "--help"]):
            proc = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0)
            self.assertIn("--strict", proc.stdout)
        # stdin and the last-line summary
        code, lines, _ = run_c(["--size", "2"], good)
        self.assertEqual((code, lines[-2]), (0, "VERDICT ACCEPT"))
        self.assertTrue(lines[0].startswith("P02_VERIFIER B"))
        code, lines, _ = run_a_cli(["--size", "2"], good)
        self.assertEqual((code, lines[-2]), (0, "VERDICT ACCEPT"))
        self.assertTrue(lines[0].startswith("P02_VERIFIER A"))


# ------------------------------------------------------------------ bug injection

# Planted single bugs: (id, target, [(old, new), ...], what breaks). Target "py" patches
# verifiers/p02_verify.py and "c" patches verifiers/p02_verify.c. Each `old` text must occur
# exactly once in the repository source (TestMutantCatalogue checks this on every run).
#
#   python3 tests/p02/test_verifiers.py --mutants          # all mutants, 2 at a time
#   python3 tests/p02/test_verifiers.py --mutants B_no_sign A_regex_dollar
#
# runs the quick suite (P02_QUICK=1, failfast) against each mutant, through P02_VERIFY_PY /
# P02_VERIFY_C. Every mutant must be KILLED, i.e. some test must fail. A C mutant must first
# compile without warnings under every build the suite uses, so no mutant is killed by -Werror
# alone (such a mutant is reported INVALID).
MUTANTS = [
    # verifier A: arithmetic and verdict logic
    ("A_num_only", "py", [("if rn * rn == num and rd * rd == den:", "if rn * rn == num:")],
     "a square numerator is enough"),
    ("A_no_sign", "py", [("    if v < 0:\n        return None\n    num, den", "    v = abs(v)\n    num, den")],
     "abs(v) is tested instead of v"),
    ("A_no_duplicate", "py", [("            if a == b:\n", "            if str(a) == str(b) and False:\n")],
     "the value-equality test is removed"),
    ("A_zero_allowed", "py", [("zero_elements = [i for i, a in enumerate(elements, 1) if a == 0]",
                               "zero_elements = []")], "the zero-element test is removed"),
    ("A_strict_ignored", "py", [("        if strict:\n", "        if False:\n")], "--strict has no effect"),
    ("A_zero_square_exit_0", "py", [("        code = EXIT_ACCEPT_ZERO_SQUARE\n", "        code = EXIT_ACCEPT\n")],
     "an accept that needs a_i*a_j+1 = 0 exits 0"),
    # verifier A: parsing, streams, failures
    ("A_floats_accepted", "py", [('raise Malformed(f"element {index} is a JSON number with a fraction or exponent")',
                                  "return Fraction(x.text)")], "1.0 and 1e0 become elements"),
    ("A_depth_lists_only", "py", [("        if isinstance(item, dict):\n            children = item.values()\n"
                                   "        elif isinstance(item, list):", "        if isinstance(item, list):")],
     "the nesting limit counts arrays only"),
    ("A_regex_dollar", "py", [('(?:/([+-]?)([0-9]+))?")', '(?:/([+-]?)([0-9]+))?$")'),
                              ("_ELEMENT_RE.fullmatch(x)", "_ELEMENT_RE.match(x)")],
     "an element regex with '$' accepts a trailing newline"),
    ("A_stream_strip_all_ws", "py", [('if not line.strip(b" \\t\\r"):', "if not line.strip():")],
     "--stream skips VT- or FF-only lines as blank"),
    ("A_stream_numeric_max", "py", [("worst = max(worst, code, key=SEVERITY.__getitem__)",
                                     "worst = max(worst, code)")], "--stream exits with the largest code"),
    ("A_scanner_unchecked", "py", [("if c_scanner is None or not isinstance(decoder.scan_once, c_scanner):",
                                    "if False:")], "the pure-Python JSON scanner is allowed"),
    ("A_failure_exit_1", "py", [("    return EXIT_MALFORMED\n\n\ndef _report_failure",
                                 "    return EXIT_REJECT\n\n\ndef _report_failure")],
     "an output or internal error exits 1, the REJECT code"),
    ("A_short_write_dropped", "py", [("        view = view[written:]\n", "        view = view[len(view):]\n")],
     "the rest of a short write to stdout is dropped"),
    # verifier B: arithmetic and verdict logic
    ("B_raw_numerator", "c", [("mpz_mul(T, N, D);", "mpz_set(T, N);")], "T = N instead of T = N*D"),
    ("B_zero_not_special", "c", [("} else if (sign == 0) {", "} else if (sign == 0 && 0) {")],
     "T == 0 goes to the sqrtrem branch"),
    ("B_no_sign", "c", [("sign = mpz_sgn(T);", "mpz_abs(T, T); sign = mpz_sgn(T);")], "abs(T) is tested"),
    ("B_dup_by_token", "c", [("if (mpz_cmp(t1, t2) == 0) {",
                              "if (mpz_cmp(t1, t2) == 0 && mpz_cmp(P[i], P[j]) == 0) {")],
     "equal values count as duplicates only if the numerators are equal as written"),
    ("B_den_sign_lost", "c", [("    if (negative)\n        mpz_neg(den, den);", "    (void)negative;")],
     "a '-' in the denominator is ignored"),
    ("B_zero_square_exit_0", "c", [("        code = EXIT_ACCEPT_ZERO_SQUARE;\n", "        code = EXIT_ACCEPT;\n")],
     "an accept that needs a_i*a_j+1 = 0 exits 0"),
    # verifier B: parsing, streams, failures
    ("B_dupkey_ok", "c", [("if (key_cmp(&keys[k - 1], &keys[k]) == 0) {", "if (0) {")],
     "the duplicate-key test is removed"),
    ("B_nested_elements_appended", "c", [("if (is_top && key.n == 8", "if ((is_top || level > 0) && key.n == 8")],
     'nested "elements" arrays are appended to the top-level one'),
    ("B_nested_elements_replace", "c", [("    p->have_elements++;\n", "    p->have_elements++;\n"
                                         "    while (p->nel > 0)\n        buf_free(&p->el[--p->nel].text);\n"),
                                        ("if (is_top && key.n == 8", "if ((is_top || level > 0) && key.n == 8")],
     'the last "elements" array at any depth wins'),
    ("B_upper_hex_rejected", "c", [("        else if (c >= 'A' && c <= 'F') d = c - 'A' + 10;\n", "")],
     "uppercase \\u hex digits are rejected"),
    ("B_no_formfeed_escape", "c", [("        case 'f': buf_put(out, 0x0C); break;\n", "")], "\\f is rejected"),
    ("B_formfeed_as_letter", "c", [("case 'f': buf_put(out, 0x0C); break;", "case 'f': buf_put(out, 'f'); break;")],
     "\\f decodes to the letter f"),
    ("B_object_depth_unchecked", "c", [("    int ok = 0;\n    if (level > MAX_DEPTH)",
                                        "    int ok = 0;\n    if (level > MAX_DEPTH + 1000)")],
     "objects do not count toward the nesting limit"),
    ("B_element_tail_unchecked", "c", [("if (i == start || i != n)", "if (i == start)")],
     "text after the denominator is ignored"),
    ("B_overlong_utf8_accepted", "c", [("if (cp < min ||", "if (cp < min / 2 ||")],
     "overlong 3- and 4-byte UTF-8 forms are accepted"),
    ("B_formfeed_whitespace", "c", [("|| c == '\\n' || c == '\\r'; }", "|| c == '\\n' || c == '\\r' || c == '\\f'; }")],
     "form feed counts as JSON whitespace"),
    ("B_escape_a_accepted", "c", [("        case 't': buf_put(out, 0x09); break;\n",
                                   "        case 't': buf_put(out, 0x09); break;\n"
                                   "        case 'a': buf_put(out, 0x07); break;\n")], "the escape \\a is accepted"),
    ("B_cr_not_blank", "c", [("&& input.b[k2] != '\\r') {", ") {")], "--stream treats a CR-only line as a certificate"),
    ("B_vt_ff_blank", "c", [("&& input.b[k2] != '\\r') {",
                             "&& input.b[k2] != '\\r' && input.b[k2] != '\\v' && input.b[k2] != '\\f') {")],
     "--stream skips VT- or FF-only lines as blank"),
    ("B_stream_numeric_max", "c", [("if (severity(c) > severity(code))",
                                    "if (severity(c) > severity(code) || c > code)")],
     "--stream exits with the largest code"),
    ("B_output_error_ignored", "c", [("if (fflush(stdout) != 0 || ferror(stdout)) {", "if (0) {")],
     "a failed write to stdout keeps the verdict's exit code"),
]


def mutant_source(target, edits):
    """The repository source of verifier A ("py") or B ("c") with the edits applied."""
    text = (REPO / "verifiers" / f"p02_verify.{target}").read_text()
    for old, new in edits:
        if text.count(old) != 1:
            raise ValueError(f"mutant text occurs {text.count(old)} times, not once: {old!r}")
        text = text.replace(old, new)
    return text


def _run_one_mutant(mutant, work):
    """-> (status, detail) with status KILLED, SURVIVED or INVALID."""
    mid, target, edits, _ = mutant
    source = work / f"{mid}.{target}"
    source.write_text(mutant_source(target, edits))
    if target == "c":
        builds = [("default", "gcc", CFLAGS)] + EXTRA_BUILDS + [("asan", "gcc", SANITIZER_FLAGS)]
        for name, compiler, flags in builds:
            if shutil.which(compiler):
                try:
                    compile_c(f"{mid}_{name}", compiler=compiler, flags=flags, source=source, out_dir=work)
                except AssertionError as exc:
                    return "INVALID", f"{name} build: {str(exc).splitlines()[-1][:150]}"
    else:
        try:
            ast.parse(source.read_text())
        except SyntaxError as exc:
            return "INVALID", f"syntax error: {exc}"
    env = dict(os.environ, P02_QUICK="1")
    env["P02_VERIFY_PY" if target == "py" else "P02_VERIFY_C"] = str(source)
    try:
        proc = subprocess.run([sys.executable, str(Path(__file__).resolve()), "-f"], env=env, cwd=str(REPO),
                              capture_output=True, text=True, timeout=1800)
    except subprocess.TimeoutExpired:  # a hang is a failure of the suite too
        return "KILLED", "timeout: the quick suite did not finish within 1800 s"
    if proc.returncode == 0:
        return "SURVIVED", "the quick suite passed"
    # unittest prints e.g. "FAIL: test_x (__main__.TestCorpus.test_x) (file='a.json', options='any')"
    first = re.search(r"^(?:FAIL|ERROR): (\S+) \(([^)]*)\)(?: \((.*)\))?$", proc.stderr, re.M)
    if not first:
        return "KILLED", proc.stderr.strip().splitlines()[-1][:150]
    where = f"{first.group(2).split('.')[-2]}.{first.group(1)}"
    return "KILLED", where + (f" ({first.group(3)})" if first.group(3) else "")


def run_mutants(ids=None, jobs=2):
    """Run the quick suite against each planted bug (at most `jobs` at a time); exit 1 if any
    mutant survives or is invalid."""
    from concurrent.futures import ThreadPoolExecutor

    chosen = [m for m in MUTANTS if not ids or m[0] in ids]
    unknown = set(ids or ()) - {m[0] for m in MUTANTS}
    if unknown:
        print("unknown mutant ids:", " ".join(sorted(unknown)))
        return 2
    work = Path(tempfile.mkdtemp(prefix="p02_mutants_"))
    try:
        with ThreadPoolExecutor(max_workers=jobs) as pool:
            results = list(pool.map(lambda m: _run_one_mutant(m, work), chosen))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    for (mid, _, _, what), (status, detail) in zip(chosen, results):
        print(f"{status:8} {mid:28} {what}  [{detail}]")
    bad = sum(status != "KILLED" for status, _ in results)
    print(f"{len(chosen) - bad} of {len(chosen)} mutants killed")
    return 1 if bad else 0


class TestMutantCatalogue(unittest.TestCase):
    def test_every_mutant_applies_to_the_repository_sources(self):
        # Reads the repository sources, never P02_VERIFY_*, so it cannot kill a mutant itself.
        ids = [m[0] for m in MUTANTS]
        self.assertEqual(len(ids), len(set(ids)))
        for mid, target, edits, _ in MUTANTS:
            with self.subTest(mutant=mid):
                original = (REPO / "verifiers" / f"p02_verify.{target}").read_text()
                self.assertNotEqual(mutant_source(target, edits), original)


# ------------------------------------------------------------------ documentation

DOC = REPO / "verifiers" / "P02_VERIFIERS.md"

# Examples quoted in the format section of verifiers/P02_VERIFIERS.md and of A's docstring
# (research/P02_FROZEN_STATEMENT.md cites that docstring for the full format).
# Element examples: (JSON token as quoted, canonical value, or None for MALFORMED).
DOC_ELEMENT_EXAMPLES = [
    ('"\\u0031/2"', "1/2"), ('"0003/-0004"', "-3/4"), ("-0", "0"),
    ('"2/4"', "1/2"), ('"-1/-2"', "1/2"), ('"0001/2"', "1/2"),
    ('"1\\n"', None), ('"\\t1"', None), ('"1/0"', None), ('"0/0"', None), ('"1/-0"', None),
    ('"5/000"', None), ("1.0", None), ("1e0", None), ("-0.0", None),
]
# Keys that are the same after escapes are decoded, so an object with both is MALFORMED.
DOC_KEY_CLASHES = [('"elements"', '"\\u0065lements"'), ('"/"', '"\\/"'), ('"\\u00E9"', '"\\u00e9"')]
# Strings that are not valid JSON (a \u escape without four hex digits).
DOC_BAD_STRINGS = ['"\\u1_23"', '"\\u12"']


class TestDocumentation(unittest.TestCase):
    """Documented claims that the code can check (review findings F4, F9)."""

    @classmethod
    def setUpClass(cls):
        cls.doc = " ".join(DOC.read_text().split())
        cls.docstring = " ".join(ast.get_docstring(ast.parse(PY_VERIFIER.read_text())).split())

    def verdict_code(self, text):
        """Exit code of A (in process) and B on a --size any certificate; they must agree."""
        data = text.encode()
        ca, la = run_a(["--size", "any"], data)
        cb, lb, err = run_c(["--size", "any"], data)
        self.assertEqual((err, normalize(la)), ("", normalize(lb)), text)
        return ca, lb

    def assert_quoted(self, token):
        # assertTrue, not assertIn: a failure should not print the whole document
        self.assertTrue(f"`{token}`" in self.doc, f"`{token}` is missing from verifiers/P02_VERIFIERS.md")
        self.assertTrue(f"``{token}``" in self.docstring,
                        f"``{token}`` is missing from the docstring of verifiers/p02_verify.py")

    def test_quoted_examples_behave_as_documented(self):
        for token, value in DOC_ELEMENT_EXAMPLES:
            with self.subTest(element=token):
                self.assert_quoted(token)
                code, lines = self.verdict_code('{"elements": [' + token + ', 7]}')
                if value is None:
                    self.assertEqual(code, 2)
                else:
                    self.assertNotEqual(code, 2)
                    self.assertIn(f"a1 = {value}", lines)
        for first, second in DOC_KEY_CLASHES:
            with self.subTest(keys=(first, second)):
                self.assert_quoted(first)
                self.assert_quoted(second)
                clash = '{"elements": [1, 3], "k": {' + first + ": 1, " + second + ": 2}}"
                control = '{"elements": [1, 3], "k": {' + first + ': 1, "other": 2}}'
                self.assertEqual(self.verdict_code(clash)[0], 2)
                self.assertEqual(self.verdict_code(control)[0], 0)
        self.assertEqual(self.verdict_code('{"\\u0065lements": [1, 3], "elements": [1, 3]}')[0], 2)
        for token in DOC_BAD_STRINGS:
            with self.subTest(string=token):
                self.assert_quoted(token)
                self.assertEqual(self.verdict_code('{"elements": [1, 3], "note": ' + token + "}")[0], 2)
        self.assertEqual(self.verdict_code('{"elements": [1, 3], "note": "\\u1234"}')[0], 0)

    def test_mutant_table_matches_catalogue(self):
        rows = re.findall(r"^\| `([AB]_\w+)` \|", DOC.read_text(), re.M)
        self.assertEqual(rows, [m[0] for m in MUTANTS])
        in_a = sum(m[1] == "py" for m in MUTANTS)
        claim = f"lists {len(MUTANTS)} planted single bugs ({in_a} in A, {len(MUTANTS) - in_a} in B)"
        self.assertTrue(claim in self.doc, claim)

    def test_counts_in_doc(self):
        files = json.loads((DATA / "manifest.json").read_text())["files"]
        kinds = [info["kind"] for info in files.values()]
        n, k = len(files), len(OPTION_SETS)
        claim = (f"{n} files in `tests/p02/data/` ({kinds.count('positive')} positive, "
                 f"{kinds.count('negative')} negative, {kinds.count('malformed')} malformed), "
                 f"each run under {k} option sets ({n * k} runs per verifier)")
        self.assertTrue(claim in self.doc, claim)
        # every "<number> ... edge cases" in the doc must be the size of JSON_EDGE_CASES
        stated = re.findall(r"(\d+) (?:hand-made )?(?:strict-JSON |JSON )?edge cases", self.doc)
        self.assertTrue(stated)
        self.assertEqual(set(stated), {str(len(JSON_EDGE_CASES))})


if __name__ == "__main__":
    argv = [a for a in sys.argv[1:]]
    if "--regenerate" in argv:
        entries, manifest = build_corpus(DATA)
        print(f"wrote {len(entries)} files + manifest.json + MANIFEST.md to {DATA}")
        sys.exit(0)
    if "--mutants" in argv:
        sys.exit(run_mutants([a for a in argv if a != "--mutants"]))
    if "--quick" in argv:
        argv.remove("--quick")
        os.environ["P02_QUICK"] = "1"
        QUICK = True
        N_RANDOM = N_CONSTRUCTED = N_NEAR = 1500
        N_FUZZ = 3000
    unittest.main(argv=[sys.argv[0]] + argv, verbosity=2)
