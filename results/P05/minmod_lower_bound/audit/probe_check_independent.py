#!/usr/bin/env python3
"""Independent checker for probe_exact.py certificates (shares no code with bb_exact.py or probe_exact.py).

Re-derives from the definition: a class (a, m) has residue a in [1, m], m >= M, and at least two points a, a+m in
[1, n].  Starting from all such classes, each elimination of class c must be justified in the instance "points of
[1, n] outside c; classes still allowed that miss c and have modulus != m(c)" either by a point lying in no allowed
class, or by a weight vector w on the points with
    sum_x w_x  -  sum_m max(0, max over allowed classes of modulus m of the w-weight of the class)  >  0,
which (weak LP duality) shows that no set of classes with distinct moduli partitions those points.  The final
vector must do the same for the whole of [1, n] with the classes that remain.  All arithmetic is exact.
Usage: probe_check_independent.py FILE.json.gz [...]
"""
import gzip, json, sys
from fractions import Fraction


def points(a, m, n):
    return list(range(a, n + 1, m))


def gap(pts, classes, w, n):
    best = {}
    for a, m in classes:
        s = sum(w[p] for p in points(a, m, n))
        if s > best.get(m, 0):
            best[m] = s
    return sum(w[p] for p in pts) - sum(best.values())


def verify(path):
    c = json.load(gzip.open(path, "rt"))
    n, M = c["n"], c["M"]
    allowed = {(a, m) for m in range(M, n + 1) for a in range(1, m + 1) if a + m <= n}
    for e in c["eliminations"]:
        a, m = e["class"]
        if (a, m) not in allowed:
            return False, "not allowed"
        cov = set(points(a, m, n))
        pts = [x for x in range(1, n + 1) if x not in cov]
        cls = [(a2, m2) for a2, m2 in allowed if m2 != m and cov.isdisjoint(points(a2, m2, n))]
        if "point" in e:
            x = e["point"]
            if x in cov or any(x >= a2 and (x - a2) % m2 == 0 for a2, m2 in cls):
                return False, "point"
        else:
            w = {int(k): Fraction(v) for k, v in e["w"].items()}
            if sorted(w) != pts or gap(pts, cls, w, n) <= 0:
                return False, "elimination %s" % ((a, m),)
        allowed.discard((a, m))
    w = {int(k): Fraction(v) for k, v in c["root_w"].items()}
    pts = list(range(1, n + 1))
    if sorted(w) != pts or gap(pts, allowed, w, n) <= 0:
        return False, "root"
    return True, "%d eliminations, %d classes left" % (len(c["eliminations"]), len(allowed))


if __name__ == "__main__":
    for f in sys.argv[1:]:
        print(f, *verify(f))
