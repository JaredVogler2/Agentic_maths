#!/usr/bin/env python3
"""P02 verifier A: rational Diophantine m-tuple check with fractions.Fraction.

Definition (Dujella; frozen in research/P02_DIOPHANTINE_SEPTUPLE/TRIAGE_2026-09-24.md):
a rational Diophantine m-tuple is a set of m pairwise distinct NONZERO rationals
a_1..a_m such that a_i*a_j + 1 is the square of a rational for every i < j.
No sign/positivity restriction (negative elements are allowed).  A rational
Diophantine septuple is the case m = 7.

A reduced rational p/q (q > 0, gcd(p,q) = 1) is a square in Q iff p >= 0 and
both p and q are perfect squares of integers.  Only math.isqrt is used.

Usage:
    python3 verify_frac.py 11/192 35/192 155/27 512/27 1235/48 180873/16
    python3 verify_frac.py --file tuple.txt        (whitespace/comma separated)
Exit status 0 iff the input is a valid rational Diophantine m-tuple (m = count).
"""

import sys
from fractions import Fraction
from math import isqrt


def parse_rational(tok):
    """Parse 'p/q' or 'p' into a reduced Fraction.  Rejects anything else."""
    tok = tok.strip()
    if not tok:
        raise ValueError("empty token")
    if "/" in tok:
        num, den = tok.split("/")
        num, den = int(num), int(den)
        if den == 0:
            raise ValueError("zero denominator: %r" % tok)
        return Fraction(num, den)
    return Fraction(int(tok))


def rational_sqrt(q):
    """Return the nonnegative rational square root of Fraction q, or None."""
    q = Fraction(q)
    if q < 0:
        return None
    n, d = q.numerator, q.denominator  # Fraction keeps these reduced, d > 0
    rn, rd = isqrt(n), isqrt(d)
    if rn * rn == n and rd * rd == d:
        return Fraction(rn, rd)
    return None


def check_tuple(elems):
    """Return (ok, report).  report lists roots or the first failures."""
    xs = [Fraction(x) for x in elems]
    problems = []
    for i, x in enumerate(xs):
        if x == 0:
            problems.append("element %d is zero" % i)
    for i in range(len(xs)):
        for j in range(i + 1, len(xs)):
            if xs[i] == xs[j]:
                problems.append("elements %d and %d are equal (%s)" % (i, j, xs[i]))
    roots = {}
    for i in range(len(xs)):
        for j in range(i + 1, len(xs)):
            r = rational_sqrt(xs[i] * xs[j] + 1)
            if r is None:
                problems.append("pair (%d,%d): %s*%s+1 = %s is not a square"
                                % (i, j, xs[i], xs[j], xs[i] * xs[j] + 1))
            else:
                roots[(i, j)] = r
    return (not problems), {"m": len(xs), "problems": problems, "roots": roots}


def count_good_pairs(elems):
    """Number of pairs i<j with a_i a_j + 1 a rational square (no distinctness check)."""
    xs = [Fraction(x) for x in elems]
    return sum(1 for i in range(len(xs)) for j in range(i + 1, len(xs))
               if rational_sqrt(xs[i] * xs[j] + 1) is not None)


def main(argv):
    if len(argv) >= 2 and argv[0] == "--file":
        with open(argv[1]) as fh:
            toks = fh.read().replace(",", " ").split()
    else:
        toks = argv
    elems = [parse_rational(t) for t in toks]
    ok, rep = check_tuple(elems)
    print("m = %d" % rep["m"])
    for (i, j), r in sorted(rep["roots"].items()):
        print("  a%d*a%d+1 = (%s)^2" % (i + 1, j + 1, r))
    for p in rep["problems"]:
        print("  FAIL: " + p)
    print("VALID rational Diophantine %d-tuple" % rep["m"] if ok else "INVALID")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
