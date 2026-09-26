#!/usr/bin/env python3
"""T2-R05 hostile-referee check (2026-09-26).

Written from the definitions in the referee task and research/P05_PROOF.md sections 1-8, WITHOUT importing or
reading src/p05/construct.py (it was read only afterwards, for comparison).  Standard library + numpy.

What it does
  1. strict loading of certificate JSON (duplicate keys rejected, entries must be genuine ints, not bools/floats);
  2. two independent exact checkers:
       check_step    -- walks every class a, a+m, a+2m, ... <= n and counts coverage (needs 1 <= a <= m, checked first);
       check_literal -- numpy: for every x in [1, n] and every class tests (x - a) mod m == 0 (no normalisation used);
  3. family predicates  N3: 3 !| m ; M3: 3 | m ; P: m >= 3 ; M4: m >= 4 ; E: m even and m >= 4;
  4. own recursions (fixed rule of the proof):
       N3(a) = base (41..81)                           | {(1,2)} u lift_{2,2}(N3(l_2(a,2)))   for a >= 82
       M3(n) = base (109..326)                         | {(3,3)} u lift_{3,2}(N3(l_2(n,3))) u lift_{3,1}(M3(l_1(n,3))) n >= 327
       E(n)  = lift_{2,1}(M3(l_1(n,2))) u lift_{2,2}(N3(l_2(n,2)))                      n >= 217 (no single class)
     where l_r(n,q) = floor((n-r)/q)+1 and lift_{q,r}(c,d) = (r+q(c-1), q d);
  5. instrumentation: records every base file touched by each route;
  6. recomputes the (H) manifest;
  7. exhaustive enumeration of ALL IRDCS of length n <= NMAX_ENUM (own backtracking) with minimum-modulus statistics.

Usage: python3 referee_check.py [HI] [ENUM_MAX]      (defaults 2000, 24)
"""
import hashlib
import json
import os
import sys
from functools import lru_cache

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
BASE = os.path.join(ROOT, "results", "P05", "base")
CERT_M4 = os.path.join(ROOT, "take2", "T2-R05_irdcs-min-modulus-3", "cert_m4")

HI = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
ENUM_MAX = int(sys.argv[2]) if len(sys.argv) > 2 else 24

FAIL = []


def fail(msg):
    FAIL.append(msg)
    print("FAIL:", msg)


# ---------------------------------------------------------------- strict loading
def _no_dup(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate JSON key")
    return dict(pairs)


def _reject_const(c):
    raise ValueError("non-finite constant " + c)


def _reject_float(s):
    raise ValueError("float literal " + s)


def load_cert(path, expect_n=None, expect_family=None):
    raw = open(path, "rb").read()
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=_no_dup,
                     parse_constant=_reject_const, parse_float=_reject_float)
    n = obj["n"]
    if type(n) is not int:
        raise ValueError("n not int")
    if expect_n is not None and n != expect_n:
        raise ValueError(f"header n={n} != file name {expect_n}")
    if expect_family is not None and obj.get("family") != expect_family:
        raise ValueError(f"header family {obj.get('family')} != {expect_family}")
    if "min_hits" in obj and obj["min_hits"] != 2:
        raise ValueError("min_hits != 2")
    cl = obj["classes"]
    out = []
    for e in cl:
        if not (isinstance(e, list) and len(e) == 2 and all(type(v) is int for v in e)):
            raise ValueError(f"bad entry {e!r}")
        out.append((e[0], e[1]))
    return n, out, raw


# ---------------------------------------------------------------- checkers
FAMILY = {
    "N3": lambda m: m % 3 != 0,
    "M3": lambda m: m % 3 == 0,
    "P": lambda m: m >= 3,
    "M4": lambda m: m >= 4,
    "E": lambda m: m % 2 == 0 and m >= 4,
    "ANY": lambda m: True,
}


def check_step(n, classes, fam):
    """Exact check by walking each class; returns None if valid else a reason string."""
    if n < 1:
        return "n<1"
    mods = [m for _, m in classes]
    if len(set(mods)) != len(mods):
        return "repeated modulus"
    cnt = bytearray(n + 1)
    for a, m in classes:
        if m < 2:
            return f"modulus {m} < 2"
        if not (1 <= a <= m):
            return f"residue {a} not in [1,{m}]"
        if not FAMILY[fam](m):
            return f"modulus {m} violates family {fam}"
        h = 0
        for x in range(a, n + 1, m):
            if cnt[x]:
                return f"x={x} covered twice"
            cnt[x] = 1
            h += 1
        if h < 2:
            return f"class ({a},{m}) has {h} hits"
    for x in range(1, n + 1):
        if not cnt[x]:
            return f"x={x} uncovered"
    return None


def check_literal(n, classes, fam):
    """Independent literal check: for every x and every class, (x-a) mod m == 0.  No normalisation assumed."""
    mods = [m for _, m in classes]
    if len(set(mods)) != len(mods) or any(m < 2 or not FAMILY[fam](m) for m in mods):
        return "moduli"
    x = np.arange(1, n + 1, dtype=np.int64)[:, None]
    a = np.array([c[0] for c in classes], dtype=np.int64)[None, :]
    m = np.array(mods, dtype=np.int64)[None, :]
    hit = ((x - a) % m) == 0
    if not np.all(hit.sum(axis=1) == 1):
        return "not exactly one class per x"
    if not np.all(hit.sum(axis=0) >= 2):
        return "a class with < 2 hits"
    return None


# ---------------------------------------------------------------- lanes and lifts
def lane_len(n, q, r):
    """l_r(n,q) = floor((n-r)/q)+1 = |{x in [1,n] : x = r mod q}| for n >= r."""
    return (n - r) // q + 1


def lift(q, r, cover):
    return [(r + q * (c - 1), q * d) for c, d in cover]


# ---------------------------------------------------------------- base certificates
USED = set()          # base files touched by the current route
BASES = {}            # (fam, n) -> classes
RAW = {}


def base(fam, n):
    USED.add((fam, n))
    return BASES[(fam, n)]


def load_all():
    for fam in ("N3", "M3", "P"):
        d = os.path.join(BASE, fam)
        for fn in sorted(os.listdir(d)):
            n = int(fn[1:5])
            nn, cl, raw = load_cert(os.path.join(d, fn), expect_n=n, expect_family=fam)
            BASES[(fam, n)] = cl
            RAW[(fam, n)] = raw
    for fn in sorted(os.listdir(CERT_M4)):
        n = int(fn[1:5])
        nn, cl, raw = load_cert(os.path.join(CERT_M4, fn), expect_n=n)
        BASES[("M4", n)] = cl
        RAW[("M4", n)] = raw


H_N3 = range(41, 82)
H_M3 = range(109, 327)
H_P = range(17, 109)


@lru_cache(maxsize=None)
def _N3(a):
    """returns (cover, frozenset of base files used); the dependency set travels with the cover, so caching
    cannot hide a base file from the instrumentation."""
    if 41 <= a <= 81:
        return tuple(BASES[("N3", a)]), frozenset({("N3", a)})
    if a >= 82:
        l1, l2 = lane_len(a, 2, 1), lane_len(a, 2, 2)
        assert l1 >= 2 and 41 <= l2 < a, (a, l1, l2)
        c, dep = _N3(l2)
        return tuple([(1, 2)] + lift(2, 2, c)), dep
    raise ValueError(f"N3({a}) not available under (H)")


@lru_cache(maxsize=None)
def _M3(n):
    if 109 <= n <= 326:
        return tuple(BASES[("M3", n)]), frozenset({("M3", n)})
    if n >= 327:
        l1, l2, l3 = lane_len(n, 3, 1), lane_len(n, 3, 2), lane_len(n, 3, 3)
        assert 109 <= l1 < n and l2 >= 41 and l3 >= 2, (n, l1, l2, l3)
        cn, dn = _N3(l2)
        cm, dm = _M3(l1)
        return tuple([(3, 3)] + lift(3, 2, cn) + lift(3, 1, cm)), dn | dm
    raise ValueError(f"M3({n}) not available under (H)")


def N3(a):
    c, dep = _N3(a)
    USED.update(dep)
    return c


def M3(n):
    c, dep = _M3(n)
    USED.update(dep)
    return c


def E(n):
    l1, l2 = lane_len(n, 2, 1), lane_len(n, 2, 2)
    assert l1 >= 109 and l2 >= 41, (n, l1, l2)
    return lift(2, 1, M3(l1)) + lift(2, 2, N3(l2))


def main_theorem_cover(n):
    if 17 <= n <= 108:
        return base("P", n)
    return list(M3(n))


def minmod(cl):
    return min(m for _, m in cl)


# ---------------------------------------------------------------- exhaustive enumeration
def enumerate_irdcs(n):
    """All IRDCS of length n (classes (a,m), m >= 2 distinct, exact on [1,n], >= 2 hits each).
    The least uncovered x must be the least element of its class, so its class is (x, m) with m >= max(2, x)
    and x + m <= n."""
    covered = bytearray(n + 2)
    used = set()
    cur = []
    out = []

    def rec(x):
        while x <= n and covered[x]:
            x += 1
        if x > n:
            out.append(tuple(cur))
            return
        for m in range(max(2, x), n - x + 1):
            if m in used:
                continue
            pts = range(x, n + 1, m)
            if any(covered[p] for p in pts):
                continue
            for p in pts:
                covered[p] = 1
            used.add(m)
            cur.append((x, m))
            rec(x + 1)
            cur.pop()
            used.discard(m)
            for p in pts:
                covered[p] = 0

    rec(1)
    return out


# ---------------------------------------------------------------- main
def main():
    load_all()
    print(f"loaded {len(BASES)} certificate files; HI={HI}; ENUM_MAX={ENUM_MAX}")

    # (0) lane-length identities, brute force
    for q in (2, 3):
        for n in range(q, 1501):
            tot = 0
            for r in range(1, q + 1):
                brute = sum(1 for x in range(1, n + 1) if x % q == r % q)
                if brute != lane_len(n, q, r):
                    fail(f"lane length q={q} n={n} r={r}")
                tot += brute
            if tot != n:
                fail(f"lanes do not partition n={n}")
        # closed forms used in the proof
    for a in range(2, 5001):
        if lane_len(a, 2, 1) != -(-a // 2) or lane_len(a, 2, 2) != a // 2:
            fail(f"q=2 closed form a={a}")
    for n in range(3, 5001):
        if (lane_len(n, 3, 1), lane_len(n, 3, 2), lane_len(n, 3, 3)) != (-(-n // 3), (n + 1) // 3, n // 3):
            fail(f"q=3 closed form n={n}")
    print("lane identities checked: brute counts for q in {2,3}, n <= 1500; closed forms n <= 5000")

    # (0b) lane lemma brute force: S_n(r+q(c-1), qd) == phi_r(S_l(c,d)) for small parameters
    cnt = 0
    for q in (2, 3, 4):
        for r in range(1, q + 1):
            for n in range(r, 60):
                l = lane_len(n, q, r)
                for d in range(1, 12):
                    for c in range(1, d + 1):
                        A, M = r + q * (c - 1), q * d
                        if not (1 <= A <= M):
                            fail("lift not normalised")
                        lhs = {x for x in range(1, n + 1) if (x - A) % M == 0}
                        rhs = {r + q * (t - 1) for t in range(1, l + 1) if (t - c) % d == 0}
                        cnt += 1
                        if lhs != rhs:
                            fail(f"lane lemma q={q} r={r} n={n} c={c} d={d}")
    print(f"lane lemma (b) brute-checked on {cnt} parameter tuples")

    # (1) every stored certificate in its family, both checkers
    fam_of_dir = {"N3": "N3", "M3": "M3", "P": "P", "M4": "M4"}
    nbad = 0
    for (fam, n), cl in sorted(BASES.items()):
        r1 = check_step(n, cl, fam_of_dir[fam])
        r2 = check_literal(n, cl, fam_of_dir[fam])
        if r1 or r2:
            nbad += 1
            fail(f"certificate {fam}/{n}: {r1} / {r2}")
    print(f"all {len(BASES)} stored certificates checked in their family by 2 checkers: {nbad} bad")
    # (H) completeness on disk
    need = [("N3", a) for a in H_N3] + [("M3", n) for n in H_M3] + [("P", n) for n in H_P]
    missing = [k for k in need if k not in BASES]
    print(f"(H) files: {len(need)}; missing: {missing}")
    lines = "".join(f"{f}/n{n:04d}.json:{hashlib.sha256(RAW[(f, n)]).hexdigest()}\n" for f, n in need)
    print("(H) manifest sha256:", hashlib.sha256(lines.encode()).hexdigest())
    # stats
    fam_stats = {}
    for (fam, n), cl in BASES.items():
        s = fam_stats.setdefault(fam, [0, 10 ** 9, 0, 0])
        s[0] += 1
        s[1] = min(s[1], len(cl))
        s[2] = max(s[2], len(cl))
        if fam in ("N3",):
            s[3] += any(m == 2 for _, m in cl)
        if fam in ("M3",):
            s[3] += any(m == 3 for _, m in cl)
    print("family stats (count, min #classes, max #classes, [N3: #with modulus 2 | M3: #with modulus 3]):", fam_stats)

    # (2) N3 recursion for a in [41, HI]
    USED.clear()
    bad = 0
    for a in range(41, HI + 1):
        cl = list(N3(a))
        if check_step(a, cl, "N3"):
            bad += 1
            fail(f"N3({a}) {check_step(a, cl, 'N3')}")
    lit = 0
    for a in list(range(41, 400)) + list(range(400, HI + 1, 7)):
        lit += 1
        if check_literal(a, list(N3(a)), "N3"):
            fail(f"N3({a}) literal")
    print(f"N3(a), 41 <= a <= {HI}: {HI - 40} covers, step-check failures {bad}; literal check on {lit}; "
          f"base files used {sorted(n for f, n in USED if f == 'N3')[:3]}..{max(n for f, n in USED if f == 'N3')} "
          f"({len(USED)} files, all in (H): {all(f == 'N3' and 41 <= n <= 81 for f, n in USED)})")

    # (3) M3 recursion for n in [109, HI]
    USED.clear()
    bad = 0
    for n in range(109, HI + 1):
        cl = list(M3(n))
        r = check_step(n, cl, "M3")
        if r:
            bad += 1
            fail(f"M3({n}) {r}")
    lit = 0
    for n in list(range(109, 700)) + list(range(700, HI + 1, 5)):
        lit += 1
        if check_literal(n, list(M3(n)), "M3"):
            fail(f"M3({n}) literal")
    inH = all((f == "N3" and 41 <= n <= 81) or (f == "M3" and 109 <= n <= 326) for f, n in USED)
    print(f"M3(n), 109 <= n <= {HI}: step-check failures {bad}; literal check on {lit}; "
          f"base files touched {len(USED)} (N3 {sum(f == 'N3' for f, _ in USED)}, M3 {sum(f == 'M3' for f, _ in USED)}); all in (H): {inH}")

    # (4) Main Theorem route for n in [17, HI]
    USED.clear()
    bad = 0
    for n in range(17, HI + 1):
        cl = main_theorem_cover(n)
        r = check_step(n, cl, "P")
        if r:
            bad += 1
            fail(f"P-route({n}) {r}")
    inH = all((f == "N3" and 41 <= n <= 81) or (f == "M3" and 109 <= n <= 326) or (f == "P" and 17 <= n <= 108)
              for f, n in USED)
    unused = sorted(set(need) - USED)
    print(f"Main Theorem route 17 <= n <= {HI}: failures {bad}; files touched {len(USED)}; all in (H): {inH}; "
          f"(H) files NOT touched ({len(unused)}): {unused}")

    # (5) E(n) for n in [217, HI]; all moduli even and >= 4
    USED.clear()
    bad = 0
    for n in range(217, HI + 1):
        cl = E(n)
        r = check_step(n, cl, "E")
        if r:
            bad += 1
            fail(f"E({n}) {r}")
    lit = 0
    for n in list(range(217, 700)) + list(range(700, HI + 1, 5)):
        lit += 1
        if check_literal(n, E(n), "E"):
            fail(f"E({n}) literal")
    inH = all((f == "N3" and 41 <= n <= 81) or (f == "M3" and 109 <= n <= 326) for f, n in USED)
    print(f"E(n), 217 <= n <= {HI}: step failures {bad}; literal on {lit}; files touched {len(USED)}; all in (H) N3/M3: {inH}")

    # (6) where is E constructible at all (either orientation), given the families' known existence sets?
    N3set = lambda l: l in (34, 36, 37, 38, 39) or l >= 41
    M3set = lambda l: 98 <= l <= 107 or l >= 109
    notE = [n for n in range(17, 5001)
            if not ((M3set(lane_len(n, 2, 1)) and N3set(lane_len(n, 2, 2))) or
                    (M3set(lane_len(n, 2, 2)) and N3set(lane_len(n, 2, 1))))]
    print(f"E not constructible (either orientation, N3 set {{34,36..39}}u[41,oo), M3 set [98,107]u[109,oo)) "
          f"for n in [17,5000]: n <= {max(x for x in notE if x < 200)} and {[x for x in notE if x >= 200]}")
    # build E(195..215) with the extra M3 bases 98..107, check
    extra_bad = 0
    for n in range(195, 216):
        l1, l2 = lane_len(n, 2, 1), lane_len(n, 2, 2)
        if M3set(l1) and l1 <= 107:
            cl = lift(2, 1, BASES[("M3", l1)]) + lift(2, 2, list(N3(l2)))
        elif M3set(l2) and l2 <= 107:
            cl = lift(2, 2, BASES[("M3", l2)]) + lift(2, 1, list(N3(l1)))
        else:
            cl = None
        if cl is None or check_step(n, cl, "E") or check_literal(n, cl, "E"):
            extra_bad += 1
            fail(f"E({n}) with M3/98..107")
    print(f"E(n) for 195 <= n <= 215 using M3/98..107: failures {extra_bad}")

    # (7) S11 route: min modulus >= 4 for every n in [17, HI]
    direct = {}
    for n in range(17, 217):
        cands = []
        if ("P", n) in BASES and minmod(BASES[("P", n)]) >= 4:
            cands.append(("P", n))
        if ("M4", n) in BASES:
            cands.append(("M4", n))
        if not cands:
            fail(f"S11: no direct m>=4 certificate for n={n}")
        else:
            direct[n] = cands[0]
    gapsP = [n for n in range(17, 218) if minmod(BASES[("P", n)]) < 4]
    print(f"S11: P files 17..217 with min modulus < 4: {gapsP} ({len(gapsP)}); "
          f"with m1 >= 4: {201 - len(gapsP)} of 201; cert_m4 lengths {sorted(n for f, n in BASES if f == 'M4')}")
    gaps330 = [n for n in range(17, 331) if minmod(BASES[("P", n)]) < 4]
    print(f"S11: P files 17..330 with min modulus < 4: {len(gaps330)} -> m1>=4 in {314 - len(gaps330)} of 314; "
          f"max stored P minimum modulus {max(minmod(BASES[('P', n)]) for n in range(17, 331))}; "
          f"P/n0216 minimum modulus {minmod(BASES[('P', 216)])}")
    print("S11: cert_m4 minimum moduli:", {n: minmod(BASES[("M4", n)]) for f, n in sorted(BASES) if f == "M4"})
    USED.clear()
    bad = 0
    for n in range(17, HI + 1):
        if n <= 216:
            f, k = direct[n]
            cl = BASES[(f, k)]
            USED.add((f, k))
        else:
            cl = E(n)
        r = check_step(n, cl, "M4")
        if r:
            bad += 1
            fail(f"S11 route n={n}: {r}")
    s11_files = sorted(USED)
    print(f"S11 route 17 <= n <= {HI}: failures {bad}; files used {len(s11_files)}: "
          f"N3 {sum(f == 'N3' for f, _ in s11_files)}, M3 {sum(f == 'M3' for f, _ in s11_files)}, "
          f"P {sum(f == 'P' for f, _ in s11_files)}, cert_m4 {sum(f == 'M4' for f, _ in s11_files)}")
    # proposed manifest for the S11 finite hypothesis: (H) N3+M3 part plus the direct certificates for 17..216
    order = [("N3", a) for a in H_N3] + [("M3", n) for n in H_M3] + [direct[n] for n in range(17, 217)]
    s11_lines = "".join(
        (f"{'cert_m4' if f == 'M4' else f}/n{n:04d}.json:{hashlib.sha256(RAW[(f, n)]).hexdigest()}\n") for f, n in order)
    print(f"S11 hypothesis (H4) = {len(order)} files; manifest sha256 (lines FAM/nNNNN.json:<sha256>, order N3 41..81, "
          f"M3 109..326, direct 17..216):", hashlib.sha256(s11_lines.encode()).hexdigest())
    with open(os.path.join(HERE, "H4_manifest_lines.txt"), "w") as fh:
        fh.write(s11_lines)

    # (8) big spot checks
    for n in (10 ** 5, 10 ** 5 + 1, 3 ** 11, 2 * 3 ** 10 + 1, 10 ** 6):
        for name, cl, fam in (("M3", list(M3(n)), "M3"), ("E", E(n), "E")):
            r = check_step(n, cl, fam)
            print(f"  spot {name}({n}): {len(cl)} classes, {'OK' if r is None else r}")
            if r:
                fail(f"spot {name}({n}) {r}")

    # (9) exhaustive enumeration
    print("exhaustive enumeration: n, #IRDCS, #(m1>=3), #(m1>=4), #(all even >=4)")
    for n in range(1, ENUM_MAX + 1):
        covs = enumerate_irdcs(n)
        for c in covs:
            if check_step(n, list(c), "ANY"):
                fail(f"enumerator produced invalid cover n={n}")
        c3 = sum(1 for c in covs if minmod(c) >= 3)
        c4 = sum(1 for c in covs if minmod(c) >= 4)
        ce = sum(1 for c in covs if all(m % 2 == 0 and m >= 4 for _, m in c))
        extra = f"  covers: {covs}" if n == 11 else ""
        print(f"  n={n}: {len(covs)}, {c3}, {c4}, {ce}{extra}")

    print("TOTAL FAILURES:", len(FAIL))


if __name__ == "__main__":
    main()
