#!/usr/bin/env python3
"""T2-R05 take2 pilot (2026-09-26): is "minimum modulus >= 4 for every n >= 17" within cheap reach?

Observation E (take2, PROOF_DRAFT, needs review).  Put covers of the two lanes mod 2 side by side, with NO single
class:  E(n) = lift_{2,r}(A) U lift_{2,r'}(B), where A is an N3 cover (no modulus divisible by 3) of one lane length
and B an M3 cover (every modulus divisible by 3) of the other.  mod(A) and mod(B) are disjoint (3-adic), so the lifted
moduli 2*mod(A), 2*mod(B) are distinct (research/P05_PROOF.md Lemmas 2.3-2.6 with q = 2, no single-class lane), and
every modulus is 2d with d >= 2, i.e. EVEN and >= 4.  With N3 for a in {34,36..39} U [41, inf) and M3 for
[98,107] U [109, inf) (P05 Theorems A, B + certificates), E(n) exists whenever one lane length is an M3 length and the
other an N3 length; in particular for every n >= 218 from (H) alone.

This script (standard library + ortools only; run from the repository root):
  1. builds E(n) for n in [196, HI] from the repository certificates (fixed rule) and checks it literally;
  2. lists the lengths 17 <= n <= 330 NOT already covered by a stored P certificate with minimum modulus >= 4 or by E(n);
  3. for those n runs CP-SAT (1 worker, short limit) for an IRDCS with every modulus >= 4, checks any solution
     literally and writes it to take2/T2-R05_irdcs-min-modulus-3/cert_m4/nNNNN.json.
Nothing here modifies files outside take2/.
"""
import json
import os
import sys

BASE = "results/P05/base"
OUT = "take2/T2-R05_irdcs-min-modulus-3/cert_m4"


def load(fam, n):
    with open(os.path.join(BASE, fam, "n%04d.json" % n)) as fh:
        return [tuple(c) for c in json.load(fh)["classes"]]


def lift(cover, q, r):
    return [(r + q * (c - 1), q * d) for (c, d) in cover]


N3B = {a: load("N3", a) for a in list(range(41, 82))}
M3B = {n: load("M3", n) for n in list(range(98, 108)) + list(range(109, 327))}
N3_SMALL = {a: load("N3", a) for a in (34, 36, 37, 38, 39)}
memo_n, memo_m = {}, {}


def N3(a):
    if a in N3_SMALL:
        return N3_SMALL[a]
    if 41 <= a <= 81:
        return N3B[a]
    if a < 41:
        return None
    if a not in memo_n:
        sub = N3(a // 2)
        memo_n[a] = None if sub is None else [(1, 2)] + lift(sub, 2, 2)
    return memo_n[a]


def M3(n):
    if n in M3B:
        return M3B[n]
    if n < 327:
        return None
    if n not in memo_m:
        l1, l2 = -(-n // 3), (n + 1) // 3
        memo_m[n] = [(3, 3)] + lift(N3(l2), 3, 2) + lift(M3(l1), 3, 1)
    return memo_m[n]


def E(n):
    l1, l2 = (n + 1) // 2, n // 2          # lane 1 (odd x) and lane 2 (even x)
    for (ra, la), (rb, lb) in (((1, l1), (2, l2)), ((2, l2), (1, l1))):
        a, b = N3(la), M3(lb)
        if a is not None and b is not None:
            return lift(a, 2, ra) + lift(b, 2, rb)
    return None


def literal_ok(n, cover, pred):
    mods = [m for _, m in cover]
    if len(set(mods)) != len(mods) or not all(pred(m) and 1 <= a <= m for a, m in cover):
        return False
    cnt = [0] * (n + 1)
    for a, m in cover:
        h = 0
        for x in range(a, n + 1, m):
            cnt[x] += 1
            h += 1
        if h < 2:
            return False
    return all(c == 1 for c in cnt[1:])


def cpsat_m4(n, limit):
    from ortools.sat.python import cp_model
    md = cp_model.CpModel()
    var = {}
    for m in range(4, n):
        for a in range(1, m + 1):
            if a + m <= n:
                var[(a, m)] = md.NewBoolVar("c_%d_%d" % (a, m))
    for x in range(1, n + 1):
        md.AddExactlyOne([v for (a, m), v in var.items() if (x - a) % m == 0])
    for m in range(4, n):
        vs = [v for (a, mm), v in var.items() if mm == m]
        if vs:
            md.AddAtMostOne(vs)
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = limit
    s.parameters.num_workers = 1
    st = s.Solve(md)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return sorted(((a, m) for (a, m), v in var.items() if s.Value(v)), key=lambda t: t[1]), s.StatusName(st)
    return None, s.StatusName(st)


def main():
    hi = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    limit = float(sys.argv[2]) if len(sys.argv) > 2 else 20.0
    even = lambda m: m % 2 == 0 and m >= 4
    missing_e = [n for n in range(196, hi + 1) if E(n) is None]
    bad_e = [n for n in range(196, hi + 1) if E(n) is not None and not literal_ok(n, E(n), even)]
    print("E(n) for n in [196,%d]: not constructible at %s; literal check failures: %s" % (hi, missing_e, bad_e[:10]))
    have = set()
    for n in range(17, 331):
        c = load("P", n)
        if min(m for _, m in c) >= 4:
            have.add(n)
    have |= {n for n in range(196, 331) if E(n) is not None}
    gaps = [n for n in range(17, 331) if n not in have]
    print("lengths 17..330 without a stored m>=4 certificate or E(n):", gaps)
    os.makedirs(OUT, exist_ok=True)
    for n in gaps:
        cov, st = cpsat_m4(n, limit)
        ok = cov is not None and literal_ok(n, cov, lambda m: m >= 4)
        print("n=%d CP-SAT(m>=4, %.0fs): %s%s" % (n, limit, st, (", literal check %s, %d classes, min modulus %d" % (
            "PASS" if ok else "FAIL", len(cov), min(m for _, m in cov))) if cov else ""))
        if ok:
            with open(os.path.join(OUT, "n%04d.json" % n), "w") as fh:
                json.dump({"n": n, "family": "P", "classes": [list(c) for c in cov], "min_hits": 2,
                           "note": "take2 T2-R05 pilot, OR-Tools CP-SAT, 1 worker; literal check passed"}, fh)
                fh.write("\n")


if __name__ == "__main__":
    main()
