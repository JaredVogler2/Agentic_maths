#!/usr/bin/env python3
"""T2-R05 take2 audit: independent re-check of repository P05's finite hypothesis (H) and of the fixed-rule
construction of research/P05_PROOF.md, written from the definition only (it does not import src/p05, verifiers/,
or tests/p05).  Standard library only.  Run from the repository root:

    python3 take2/T2-R05_irdcs-min-modulus-3/t2r05_independent_check.py [--construct-hi N]

Definition checked (research/P05_PROOF.md section 1): a cover of length n is a finite set of classes (a, m),
integers with m >= 2 and 1 <= a <= m, with pairwise distinct moduli, such that every x in [1, n] lies in exactly
one class (x = a mod m) and every class contains at least two elements of [1, n].
Families: P (every m >= 3), N3 (no m divisible by 3), M3 (every m divisible by 3).
"""
import hashlib
import json
import os
import sys

BASE = "results/P05/base"
H = [("N3", a) for a in range(41, 82)] + [("M3", n) for n in range(109, 327)] + [("P", n) for n in range(17, 109)]
M3_STATEMENT = [("N3", a) for a in range(41, 82)] + [("M3", n) for n in range(98, 108)] + \
               [("M3", n) for n in range(109, 327)]
EXPECTED = {
    "H (351 files)": "f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b",
    "M3 statement (269 files)": "a4a2362c1460f59481a94cc3bf7988a0545cdc4f12e080a1cdeafd1524f9b664",
}
FAMILY = {
    "P": lambda m: m >= 3,
    "N3": lambda m: m % 3 != 0,
    "M3": lambda m: m % 3 == 0,
}


def path(fam, n):
    return os.path.join(BASE, fam, "n%04d.json" % n)


def manifest(files):
    h = hashlib.sha256()
    for fam, n in files:
        with open(path(fam, n), "rb") as fh:
            d = hashlib.sha256(fh.read()).hexdigest()
        h.update(("%s/n%04d.json:%s\n" % (fam, n, d)).encode())
    return h.hexdigest()


def no_dup_keys(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate JSON key")
    return dict(pairs)


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def check_cover(n, classes, fam):
    """Return a list of problems (empty list = valid).  Literal O(n * k) check."""
    probs = []
    if not is_int(n) or n < 1:
        return ["bad n"]
    if not isinstance(classes, list) or not classes:
        return ["classes must be a non-empty list"]
    cl = []
    for c in classes:
        if not (isinstance(c, list) and len(c) == 2 and is_int(c[0]) and is_int(c[1])):
            return ["malformed class %r" % (c,)]
        a, m = c
        if m < 2 or not (1 <= a <= m):
            probs.append("class %r not normalised (need m >= 2, 1 <= a <= m)" % (c,))
        if not FAMILY[fam](m):
            probs.append("modulus %d violates family %s" % (m, fam))
        cl.append((a, m))
    mods = [m for _, m in cl]
    if len(set(mods)) != len(mods):
        probs.append("repeated modulus")
    cnt = [0] * (n + 1)
    for a, m in cl:
        hits = 0
        for x in range(1, n + 1):
            if (x - a) % m == 0:
                cnt[x] += 1
                hits += 1
        if hits < 2:
            probs.append("class (%d,%d) has %d hits" % (a, m, hits))
    bad = [x for x in range(1, n + 1) if cnt[x] != 1]
    if bad:
        probs.append("%d points not covered exactly once, first %r" % (len(bad), bad[:5]))
    return probs


def check_file(fam, n):
    with open(path(fam, n), "rb") as fh:
        raw = fh.read()
    d = json.loads(raw.decode("utf-8"), object_pairs_hook=no_dup_keys)
    probs = []
    if d.get("n") != n or not is_int(d.get("n")):
        probs.append("header n mismatch")
    if d.get("family") != fam:
        probs.append("header family mismatch")
    if d.get("min_hits") != 2:
        probs.append("min_hits != 2")
    probs += check_cover(n, d.get("classes"), fam)
    return d["classes"], probs


# ---------------- the proof's fixed rule (research/P05_PROOF.md sections 6-9), re-implemented ----------------
def lift(cover, q, r):
    return [(r + q * (c - 1), q * d) for (c, d) in cover]


class FixedRule:
    def __init__(self, bases):
        self.b = bases          # dict fam -> {n: [(a, m), ...]}
        self.cn, self.cm = {}, {}

    def N3(self, a):
        if 41 <= a <= 81:
            return [tuple(c) for c in self.b["N3"][a]]
        if a < 41:
            raise ValueError("N3 below base range")
        if a not in self.cn:
            self.cn[a] = [(1, 2)] + lift(self.N3(a // 2), 2, 2)
        return self.cn[a]

    def M3(self, n):
        if 109 <= n <= 326:
            return [tuple(c) for c in self.b["M3"][n]]
        if n < 109:
            raise ValueError("M3 below base range")
        if n not in self.cm:
            l1, l2 = -(-n // 3), (n + 1) // 3           # ceil(n/3), floor((n+1)/3)
            self.cm[n] = [(3, 3)] + lift(self.N3(l2), 3, 2) + lift(self.M3(l1), 3, 1)
        return self.cm[n]

    def P(self, n):
        if 17 <= n <= 108:
            return [tuple(c) for c in self.b["P"][n]]
        return self.M3(n)


def fast_exact(n, cover, fam):
    """O(n + sum n/m) check: coverage counts via stepping each class."""
    mods = [m for _, m in cover]
    if len(set(mods)) != len(mods):
        return "repeated modulus"
    if not all(FAMILY[fam](m) and m >= 2 and 1 <= a <= m for a, m in cover):
        return "family/normalisation"
    cnt = bytearray(n + 1)
    for a, m in cover:
        if a + m > n:           # fewer than two hits
            return "class (%d,%d) has < 2 hits" % (a, m)
        for x in range(a, n + 1, m):
            if cnt[x] >= 1:
                return "point %d covered twice" % x
            cnt[x] = 1
    if sum(cnt) != n:
        return "some point uncovered"
    return None


def main():
    hi = 20000
    if "--construct-hi" in sys.argv:
        hi = int(sys.argv[sys.argv.index("--construct-hi") + 1])
    for name, files in (("H (351 files)", H), ("M3 statement (269 files)", M3_STATEMENT)):
        got = manifest(files)
        print("manifest %-26s %s  %s" % (name, got, "MATCH" if got == EXPECTED[name] else "MISMATCH"))
    # every file on disk
    allfiles = []
    for fam in ("P", "N3", "M3"):
        for fn in sorted(os.listdir(os.path.join(BASE, fam))):
            if fn.startswith("n") and fn.endswith(".json"):
                allfiles.append((fam, int(fn[1:5])))
    bases = {"P": {}, "N3": {}, "M3": {}}
    nbad, maxk = 0, {}
    for fam, n in allfiles:
        classes, probs = check_file(fam, n)
        bases[fam][n] = classes
        maxk[fam] = max(maxk.get(fam, 0), len(classes))
        if probs:
            nbad += 1
            print("REJECT %s/n%04d: %s" % (fam, n, probs[:3]))
    hset = set(H)
    print("files on disk: %d (P %d, N3 %d, M3 %d); rejected: %d; (H) files present: %d/351; max classes %r" % (
        len(allfiles), len(bases["P"]), len(bases["N3"]), len(bases["M3"]), nbad,
        len(hset & set(allfiles)), maxk))
    # fixed-rule construction, using ONLY the (H) files
    hb = {"P": {n: bases["P"][n] for f, n in H if f == "P"},
          "N3": {n: bases["N3"][n] for f, n in H if f == "N3"},
          "M3": {n: bases["M3"][n] for f, n in H if f == "M3"}}
    fr = FixedRule(hb)
    fails = []
    maxc = 0
    for n in range(17, hi + 1):
        cov = fr.P(n)
        maxc = max(maxc, len(cov))
        err = fast_exact(n, cov, "M3" if n >= 109 else "P")
        if err:
            fails.append((n, err))
    print("fixed rule from (H) only: n in [17, %d]: %d failures; max classes %d" % (hi, len(fails), maxc))
    for n in (10 ** 5, 10 ** 6, 3 ** 13, 2 * 10 ** 6 + 1):
        cov = fr.P(n)
        print("  n=%d: %d classes, %s" % (n, len(cov), fast_exact(n, cov, "M3") or "exact M3 cover"))
    # 9,6,3 run (research/PRIOR_ART_AUDIT_2026-09-25.md section 4), n in [327, min(hi, 5000)]
    bad963 = []
    for n in range(327, min(hi, 5000) + 1):
        cov = fr.P(n)
        own = {}
        for a, m in cov:
            for x in range(a, min(n, 40) + 1, m):
                own[x] = m
        if not any(own.get(x) == 9 and own.get(x + 1) == 6 and own.get(x + 2) == 3 for x in range(1, 38)):
            bad963.append(n)
    print("run 9,6,3 within x <= 40 for n in [327, %d]: missing at %d lengths" % (min(hi, 5000), len(bad963)))
    return 1 if (nbad or fails or bad963) else 0


if __name__ == "__main__":
    sys.exit(main())
