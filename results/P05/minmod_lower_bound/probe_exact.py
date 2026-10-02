#!/usr/bin/env python3
"""LP probing with exact certificates: class elimination to a fixpoint, then the root LP.

Claim: no IRDCS of [1, n] has all moduli >= M.  Keep a set A of allowed classes (initially all classes (a, m),
m >= M, with >= 2 points in [1, n]).  A class c = (a, m) in A is *eliminated* if the residual instance after fixing
c (its points covered, modulus m used, remaining classes A restricted to those disjoint from c with modulus != m) has
an infeasible LP relaxation, witnessed by an exact rational dual certificate (bb_exact.leaf_certificate /
exact_value).  Any cover using only classes of A that contains c would give a cover of that residual instance, so
eliminating c is sound: every cover using classes of A uses classes of A - {c}.  Repeat in rounds until nothing
changes; then test the LP of the whole instance over A.  If it is infeasible (exact dual certificate), there is no
cover.  The certificate is the ordered list of eliminations with their dual vectors plus the final dual vector;
--check re-verifies it in exact arithmetic without any LP solver.

Usage: probe_exact.py N M [ROUNDS]     writes probe_N###_M###.json.gz if the root closes
       probe_exact.py --check FILE
"""
import gzip, json, sys, time
from fractions import Fraction as Fr
from pathlib import Path
import bb_exact as b
HERE = Path(__file__).resolve().parent


def residual(n, A, c):
    a, m = c
    cov = set(range(a, n + 1, m))
    pts = [x for x in range(1, n + 1) if x not in cov]
    cls = [(a2, m2) for a2, m2 in A if m2 != m and not cov.intersection(range(a2, n + 1, m2))]
    return pts, cls


def run(n, M, rounds=50):
    A = sorted(b.usable(n, M, frozenset(), frozenset()), key=lambda c: (c[1], c[0]))
    elim = []
    for r in range(rounds):
        changed = 0
        for c in list(A):
            pts, cls = residual(n, A, c)
            cand = {x: 0 for x in pts}
            for a2, m2 in cls:
                for p in range(a2, n + 1, m2):
                    cand[p] += 1
            if any(v == 0 for v in cand.values()):
                x0 = min(cand, key=cand.get)
                elim.append({"class": list(c), "point": x0})
            else:
                w = b.leaf_certificate(n, pts, cls)
                if w is None:
                    continue
                elim.append({"class": list(c), "w": w})
            A.remove(c)
            changed += 1
        root = b.leaf_certificate(n, list(range(1, n + 1)), A)
        print(f"round {r}: eliminated {changed}, remaining {len(A)}, root closed: {root is not None}", flush=True)
        if root is not None:
            return {"n": n, "M": M, "eliminations": elim, "root_w": root}
        if not changed:
            return None
    return None


def check(cert):
    n, M = cert["n"], cert["M"]
    A = set(b.usable(n, M, frozenset(), frozenset()))
    for e in cert["eliminations"]:
        c = tuple(e["class"])
        assert c in A
        pts, cls = residual(n, A, c)
        if "point" in e:
            x = e["point"]
            assert x in pts and not any(x >= a and (x - a) % m == 0 for a, m in cls)
        else:
            w = {int(k): Fr(v) for k, v in e["w"].items()}
            assert set(w) == set(pts) and b.exact_value(n, pts, cls, w) > 0
        A.remove(c)
    w = {int(k): Fr(v) for k, v in cert["root_w"].items()}
    pts = list(range(1, n + 1))
    assert set(w) == set(pts) and b.exact_value(n, pts, sorted(A), w) > 0
    return True


if __name__ == "__main__":
    if sys.argv[1] == "--check":
        cert = json.load(gzip.open(sys.argv[2], "rt"))
        print(cert["n"], cert["M"], len(cert["eliminations"]), "eliminations; exact re-check:", check(cert))
        sys.exit(0)
    n, M = int(sys.argv[1]), int(sys.argv[2])
    R = int(sys.argv[3]) if len(sys.argv) > 3 else 50
    t0 = time.time()
    cert = run(n, M, R)
    if cert is None:
        print("NOT CLOSED", n, M, round(time.time() - t0))
        sys.exit(1)
    ok = check(cert)
    with gzip.open(HERE / f"probe_N{n:03d}_M{M:03d}.json.gz", "wt") as f:
        json.dump(cert, f)
    print("CLOSED", n, M, len(cert["eliminations"]), "eliminations; exact re-check:", ok, round(time.time() - t0))
