#!/usr/bin/env python3
"""P02 verifier B: integer-only cross-multiplication check (independent of verifier A).

Does NOT use fractions.Fraction, does not reduce by gcd for the square test, and
uses its own parser.  Each element is kept as an integer pair (p, q), q != 0.

Criterion used (different from verifier A):
    a_i a_j + 1 = (p_i p_j + q_i q_j) / (q_i q_j) =: N / D,  D != 0.
    N/D is a square in Q  <=>  N*D is the square of an integer
    (because N/D = (N*D)/D^2; conversely if N/D = (u/v)^2 then N*D = (u*D/v)^2
    is a rational square that is an integer, hence an integer square).
Distinctness: p_i q_j != p_j q_i.  Nonzero: p_i != 0.

Usage: python3 verify_int.py p1/q1 p2/q2 ...     (exit 0 iff valid)
"""

import sys
from math import isqrt


def parse_pair(tok):
    tok = tok.strip()
    parts = tok.split("/")
    if len(parts) == 1:
        p, q = int(parts[0]), 1
    elif len(parts) == 2:
        p, q = int(parts[0]), int(parts[1])
    else:
        raise ValueError("bad rational token %r" % tok)
    if q == 0:
        raise ValueError("zero denominator in %r" % tok)
    return p, q


def is_int_square(n):
    if n < 0:
        return False
    r = isqrt(n)
    return r * r == n


def pair_ok(x, y):
    (p1, q1), (p2, q2) = x, y
    n = p1 * p2 + q1 * q2
    d = q1 * q2
    return is_int_square(n * d)


def verify_pairs(pairs):
    """Return (ok, list_of_failure_strings)."""
    fails = []
    m = len(pairs)
    for i, (p, q) in enumerate(pairs):
        if p == 0:
            fails.append("zero element at index %d" % i)
    for i in range(m):
        for j in range(i + 1, m):
            (p1, q1), (p2, q2) = pairs[i], pairs[j]
            if p1 * q2 == p2 * q1:
                fails.append("equal elements at %d,%d" % (i, j))
            if not pair_ok(pairs[i], pairs[j]):
                fails.append("pair %d,%d fails" % (i, j))
    return (not fails), fails


def verify_strings(tokens):
    return verify_pairs([parse_pair(t) for t in tokens])


def main(argv):
    ok, fails = verify_strings(argv)
    for f in fails:
        print("FAIL: " + f)
    m = len(argv)
    print(("VALID %d-tuple (%d pair conditions)" % (m, m * (m - 1) // 2)) if ok else "INVALID")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
