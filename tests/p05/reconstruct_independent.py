#!/usr/bin/env python3
"""Independent reconstruction of the P05 headline proof from the definitions.

Headline theorem: for every n >= 17 there is an IRDCS of [1, n] (distinct moduli >= 2, every x in [1, n]
in exactly one class, every class hitting [1, n] at least twice) whose moduli are all >= 3.

This file was written for the 2026-09-26 expert-review freeze from research/P05_FINITE_LEMMA_SPEC.md and
the statements of research/P05_PROOF.md only. It imports no repository module and copies no verifier,
construction or audit code. It reads certificate files ONLY through the exact H351 manifest.

  R1  H351 at definition level: manifest shape, SHA-256, filename/JSON n, normalisation, distinct moduli,
      family predicate, exact partition by the literal test (x - a) % m == 0, >= 2 hits per class.
  R2  the aggregate digest quoted in research/P05_PROOF.md section 11.2 is recomputed from the same files.
  R3  lane lemma, exhaustively on a finite box (q in {2,3,4,5}), including hit-count preservation.
  R4  every universally quantified step inequality and modulus-separation fact, proved with Z3
      (linear integer arithmetic; no bounded range), plus the failing boundary values.
  R5  the induction reaches every n in [17, REACH] using only H351 with the proof's fixed lane rule,
      with strictly smaller recursive arguments; together with R4 this covers every n >= 17.
  R6  sensitivity: deleting any endpoint of any base range breaks R5 (the ranges are load-bearing,
      and nothing outside H351 is silently used).
  R7  explicit covers from the fixed rule: literal check for n <= LITERAL, sorted-trace check for
      n <= SWEEP, and an O(r^2) CRT disjointness check at very large n (up to 10**15).
  R8  negative controls: every corruption of a valid cover is rejected by both checkers used in R7.
  R9  SECONDARY, not a headline dependency: the ten files M3/98..107 used only by the optional Theorem C of
      research/P05_PAPER_DRAFT.md section 9.1, checked literally and against the digest quoted there.

Exit status 0 iff every check passes. Z3 is required (see scripts/p05/requirements-publication.txt).
"""
import argparse
import hashlib
import json
import math
import re
import sys
import time
from pathlib import Path

import z3

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "results/P05/verification/H351_manifest.sha256"
BASES = {"N3": (41, 81), "M3": (109, 326), "P": (17, 108)}
PROOF_DIGEST = "f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b"
SECONDARY_DIGEST = "7b1a9a6aceff320b842712a8ffb758ad19135ebf278a209dd44a9f72b3066937"  # M3 98..107 (paper section 7)


class Fail(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise Fail(msg)


def family_ok(fam, m):
    if fam == "P":
        return m >= 3
    if fam == "N3":
        return m % 3 != 0
    if fam == "M3":
        return m % 3 == 0
    raise Fail(f"unknown family {fam}")


# ---------------------------------------------------------------- checkers used for every cover
def literal_check(n, classes, fam):
    """The definition, verbatim: every x in [1, n] tested against every class."""
    need(n >= 1 and classes, "empty")
    mods = [m for _, m in classes]
    need(len(set(mods)) == len(mods), "repeated modulus")
    cover = [0] * (n + 1)
    for a, m in classes:
        need(type(a) is int and type(m) is int, "non-integer entry")
        need(m >= 2 and 1 <= a <= m, f"class ({a},{m}) not normalised")
        need(family_ok(fam, m), f"family {fam} violated by modulus {m}")
        hits = 0
        for x in range(1, n + 1):
            if (x - a) % m == 0:
                cover[x] += 1
                hits += 1
        need(hits >= 2, f"class ({a},{m}) hits {hits} < 2")
    need(all(c == 1 for c in cover[1:]), "not an exact partition of [1,n]")


def trace_check(n, classes, fam):
    """Same predicate; with 1 <= a <= m the trace of (a, m) on [1, n] is range(a, n + 1, m)."""
    mods = [m for _, m in classes]
    need(classes and len(set(mods)) == len(mods), "empty or repeated modulus")
    pts = []
    for a, m in classes:
        need(m >= 2 and 1 <= a <= m and family_ok(fam, m), f"bad class ({a},{m})")
        need(a + m <= n, f"class ({a},{m}) hits < 2")
        pts.extend(range(a, n + 1, m))
    need(len(pts) == n and sorted(pts) == list(range(1, n + 1)), "not an exact partition of [1,n]")


def crt_first_common(a1, m1, a2, m2):
    """Least x >= 1 with x = a1 (m1) and x = a2 (m2), or None if the classes are disjoint in Z."""
    g = math.gcd(m1, m2)
    if (a2 - a1) % g:
        return None
    lcm = m1 // g * m2
    k = ((a2 - a1) // g * pow(m1 // g, -1, m2 // g)) % (m2 // g) if m2 // g > 1 else 0
    x = (a1 + m1 * k) % lcm
    return x if x >= 1 else x + lcm


def crt_check(n, classes, fam):
    """Pairwise disjointness inside [1, n] (via CRT) plus total hit count n  <=>  exact partition."""
    mods = [m for _, m in classes]
    need(classes and len(set(mods)) == len(mods), "empty or repeated modulus")
    total = 0
    for a, m in classes:
        need(m >= 2 and 1 <= a <= m and family_ok(fam, m), f"bad class ({a},{m})")
        h = (n - a) // m + 1 if a <= n else 0
        need(h >= 2, f"class ({a},{m}) hits {h} < 2")
        total += h
    need(total == n, f"total hits {total} != n")
    for i in range(len(classes)):
        a1, m1 = classes[i]
        for a2, m2 in classes[i + 1:]:
            x = crt_first_common(a1, m1, a2, m2)
            need(x is None or x > n, f"classes ({a1},{m1}) and ({a2},{m2}) share {x}")


# ---------------------------------------------------------------- R1, R2
def r1_r2():
    rows = MANIFEST.read_text().splitlines()
    need(len(rows) == 351, f"manifest has {len(rows)} rows")
    want = {f"results/P05/base/{f}/n{n:04d}.json": (f, n) for f, (lo, hi) in BASES.items() for n in range(lo, hi + 1)}
    need(len(want) == 41 + 218 + 92 == 351, "expected-set arithmetic")
    seen, bases, counts = set(), {}, {f: 0 for f in BASES}
    for row in rows:
        m = re.fullmatch(r"([0-9a-f]{64})  (\S+)", row)
        need(m is not None, f"malformed manifest row {row!r}")
        digest, path = m.groups()
        need(path in want and path not in seen, f"unexpected or repeated path {path}")
        seen.add(path)
        raw = (ROOT / path).read_bytes()
        need(hashlib.sha256(raw).hexdigest() == digest, f"SHA-256 mismatch {path}")
        fam, n = want[path]
        d = json.loads(raw)
        need(type(d.get("n")) is int and d["n"] == n, f"{path}: JSON n != filename n")
        need(d.get("family") == fam, f"{path}: family field")
        need(type(d.get("classes")) is list, f"{path}: classes")
        classes = []
        for pair in d["classes"]:
            need(type(pair) is list and len(pair) == 2 and all(type(v) is int for v in pair), f"{path}: pair {pair}")
            classes.append((pair[0], pair[1]))
        try:
            literal_check(n, classes, fam)
        except Fail as e:
            raise Fail(f"{path}: {e}")
        bases[(fam, n)] = classes
        counts[fam] += 1
    need(seen == set(want), "manifest set != H351")
    agg = hashlib.sha256()
    for fam in ("N3", "M3", "P"):
        lo, hi = BASES[fam]
        for n in range(lo, hi + 1):
            raw = (ROOT / f"results/P05/base/{fam}/n{n:04d}.json").read_bytes()
            agg.update(f"{fam}/n{n:04d}.json:{hashlib.sha256(raw).hexdigest()}\n".encode())
    need(agg.hexdigest() == PROOF_DIGEST, f"aggregate digest {agg.hexdigest()} != proof section 11.2")
    maxr = {f: max(len(c) for (g, _), c in bases.items() if g == f) for f in BASES}
    return bases, {"files": 351, "counts": counts, "proof_digest": PROOF_DIGEST, "max_classes": maxr}


# ---------------------------------------------------------------- R3
def lane_len(n, q, r):
    return (n - r) // q + 1


def r3(nmax=90, dmax=14):
    checked = 0
    for q in (2, 3, 4, 5):
        for n in range(q, nmax + 1):
            lanes = {r: [x for x in range(1, n + 1) if x % q == r % q] for r in range(1, q + 1)}
            need(sum(len(v) for v in lanes.values()) == n, "lanes do not partition")
            for r in range(1, q + 1):
                ell = lane_len(n, q, r)
                need(lanes[r] == [r + q * (t - 1) for t in range(1, ell + 1)], f"phi_r not onto lane q={q} r={r} n={n}")
                need(n // q <= ell <= -(-n // q), "lane length bounds")
                for d in range(1, dmax + 1):
                    for c in range(1, d + 1):
                        A, M = r + q * (c - 1), q * d
                        need(1 <= A <= M, "lifted class not normalised")
                        src = [t for t in range(1, ell + 1) if (t - c) % d == 0]
                        img = [x for x in range(1, n + 1) if (x - A) % M == 0]
                        need(img == [r + q * (t - 1) for t in src], f"lane lemma fails q={q} r={r} n={n} c={c} d={d}")
                        checked += 1
    return {"lane_lemma_instances": checked, "q": [2, 3, 4, 5], "n_max": nmax, "d_max": dmax}


# ---------------------------------------------------------------- R4
def prove(claim, name):
    s = z3.Solver()
    s.set("timeout", 60000)
    s.add(z3.Not(claim))
    res = s.check()
    need(res == z3.unsat, f"Z3 could not prove {name}: {res} {s.model() if res == z3.sat else ''}")
    return name


def r4():
    a, n, d, e, d1, d2 = z3.Ints("a n d e d1 d2")
    L = lambda x, q, r: (x - r) / q + 1  # z3 integer division; x - r >= 0 here, so this is floor
    # Free variables are universally quantified: prove() shows the negation is unsatisfiable.
    proved = [
        prove(z3.Implies(a >= 82, z3.And(41 <= L(a, 2, 2), L(a, 2, 2) < a, L(a, 2, 1) >= 2,
                                          L(a, 2, 1) + L(a, 2, 2) == a)),
              "N3 step: a>=82 => 41<=ell2(a,2)<a, ell1(a,2)>=2, ell1+ell2=a"),
        prove(z3.Implies(n >= 327, z3.And(109 <= L(n, 3, 1), L(n, 3, 1) < n, L(n, 3, 2) >= 41,
                                           L(n, 3, 3) >= 2, L(n, 3, 1) + L(n, 3, 2) + L(n, 3, 3) == n)),
              "M3 step: n>=327 => 109<=ell1(n,3)<n, ell2(n,3)>=41, ell3(n,3)>=2, lanes sum to n"),
        prove(z3.Implies(z3.And(d >= 2, d % 3 != 0), z3.And(2 * d != 2, (2 * d) % 3 != 0)),
              "N3 moduli: d>=2, 3!|d => 2d != 2 and 3!|2d"),
        prove(z3.Implies(2 * d1 == 2 * d2, d1 == d2), "doubling is injective"),
        prove(z3.Implies(3 * d1 == 3 * d2, d1 == d2), "tripling is injective"),
        prove(z3.Implies(z3.And(d >= 2, d % 3 != 0, e >= 2, e % 3 == 0),
                         z3.And(3 * d != 3 * e, 3 * d != 3, 3 * e != 3, 3 * d > 3)),
              "M3 moduli: {3}, 3*N3-moduli, 3*M3-moduli pairwise disjoint"),
        prove(z3.Implies(z3.And(d >= 2, d % 3 == 0), d >= 3), "M3 modulus >= 3, so M3(n) subset P(n)"),
    ]
    # Sanity of the prover itself: a false threshold must NOT be provable.
    s = z3.Solver()
    s.add(z3.Not(z3.Implies(a >= 81, 41 <= L(a, 2, 2))))
    need(s.check() == z3.sat, "Z3 control: the false claim a>=81 => floor(a/2)>=41 was not refuted")
    s = z3.Solver()
    s.add(z3.Not(z3.Implies(n >= 326, L(n, 3, 3) >= 109)))
    need(s.check() == z3.sat, "Z3 control: the false claim n>=326 => floor(n/3)>=109 was not refuted")
    proved.append("controls: a>=81 and n>=326 variants correctly refuted")
    boundary = {
        "N3 a=81": [lane_len(81, 2, 1), lane_len(81, 2, 2)], "N3 a=82": [lane_len(82, 2, 1), lane_len(82, 2, 2)],
        "N3 a=83": [lane_len(83, 2, 1), lane_len(83, 2, 2)],
        **{f"M3 n={x}": [lane_len(x, 3, r) for r in (1, 2, 3)] for x in (325, 326, 327, 328, 329)},
    }
    need(boundary["N3 a=81"][1] == 40 and boundary["N3 a=82"][1] == 41, "N3 boundary")
    need(boundary["M3 n=326"] == [109, 109, 108] and boundary["M3 n=327"] == [109, 109, 109], "M3 boundary")
    need(min(x for x in range(1, 1000) if lane_len(x, 2, 2) >= 41) == 82, "floor(a/2)>=41 iff a>=82")
    need(min(x for x in range(1, 2000) if all(lane_len(x, 3, r) >= 109 for r in (1, 2, 3))) == 327, "M3 threshold")
    return {"z3": z3.get_version_string(), "proved": proved, "boundary_lane_lengths": boundary}


# ---------------------------------------------------------------- R5, R6
def reachable(bases_avail, hi):
    """Fixed-rule reachability with memo; returns the least unreachable n in [17, hi] or None."""
    n3, m3 = {}, {}

    def N3(x):
        if x in n3:
            return n3[x]
        lo, top = BASES["N3"]
        if x <= top:
            ok = x >= lo and ("N3", x) in bases_avail
        else:
            y = lane_len(x, 2, 2)
            need(y < x, "N3 recursion not strictly decreasing")
            ok = lane_len(x, 2, 1) >= 2 and N3(y)
        n3[x] = ok
        return ok

    def M3(x):
        if x in m3:
            return m3[x]
        lo, top = BASES["M3"]
        if x <= top:
            ok = x >= lo and ("M3", x) in bases_avail
        else:
            y = lane_len(x, 3, 1)
            need(y < x, "M3 recursion not strictly decreasing")
            ok = lane_len(x, 3, 3) >= 2 and N3(lane_len(x, 3, 2)) and M3(y)
        m3[x] = ok
        return ok

    for x in range(17, hi + 1):
        ok = (("P", x) in bases_avail) if x <= BASES["P"][1] else M3(x)
        if not ok:
            return x
    return None


def r5_r6(bases, hi):
    full = set(bases)
    need(reachable(full, hi) is None, "fixed rule does not reach every n in range")
    sens = {}
    for fam, (lo, top) in BASES.items():
        for end in (lo, top):
            gap = reachable(full - {(fam, end)}, hi)
            need(gap is not None, f"removing {fam}/{end} changes nothing: base range not load-bearing")
            sens[f"without {fam}/{end}"] = f"first unreachable n = {gap}"
    return {"reach_all_17_to": hi}, sens


# ---------------------------------------------------------------- R7
def build(bases):
    def N3(x):
        if x <= 81:
            return list(bases[("N3", x)])
        return [(1, 2)] + [(2 + 2 * (c - 1), 2 * d) for c, d in N3(lane_len(x, 2, 2))]

    def M3(x):
        if x <= 326:
            return list(bases[("M3", x)])
        return ([(3, 3)] + [(2 + 3 * (c - 1), 3 * d) for c, d in N3(lane_len(x, 3, 2))]
                + [(1 + 3 * (c - 1), 3 * d) for c, d in M3(lane_len(x, 3, 1))])

    def P(x):
        return list(bases[("P", x)]) if x <= 108 else M3(x)

    return N3, M3, P


def r7(bases, literal_hi, sweep_hi, big):
    N3, M3, P = build(bases)
    for x in range(17, sweep_hi + 1):
        C = P(x)
        (literal_check if x <= literal_hi else trace_check)(x, C, "P")
        if x >= 109:
            trace_check(x, C, "M3")
    for x in range(41, 4 * 163 + 1):
        trace_check(x, N3(x), "N3")
    spots = {}
    for x in big:
        C = P(x)
        crt_check(x, C, "M3")
        spots[str(x)] = len(C)
    return {"literal_n": [17, literal_hi], "trace_n": [17, sweep_hi], "N3_direct": [41, 652], "crt_spot_classes": spots}


# ---------------------------------------------------------------- R8
def r8(bases):
    _, _, P = build(bases)
    done = 0
    for x in (17, 60, 108, 109, 326, 327, 1000, 3001):
        good = P(x)
        muts = [good[:-1], good + [good[0]], [(good[0][0] % good[0][1] + 1, good[0][1])] + good[1:],
                [(good[1][0], good[1][1] + 3)] + good[:1] + good[2:], [(1, 2)] + good,
                [(good[0][0], good[1][1])] + good[1:]]
        for C in muts:
            for chk in (literal_check, trace_check, crt_check):
                try:
                    chk(x, C, "P")
                except Fail:
                    done += 1
                    continue
                raise Fail(f"{chk.__name__} accepted a corrupted cover at n={x}")
        if x >= 109:  # an M3 cover checked against the N3 predicate must fail on every modulus
            for chk in (literal_check, trace_check, crt_check):
                try:
                    chk(x, good, "N3")
                except Fail:
                    done += 1
                    continue
                raise Fail(f"{chk.__name__} accepted an M3 cover as N3 at n={x}")
    return {"rejected_mutants": done}


def r9():
    agg, seen = hashlib.sha256(), 0
    for n in range(98, 108):
        path = ROOT / f"results/P05/base/M3/n{n:04d}.json"
        raw = path.read_bytes()
        agg.update(f"M3/n{n:04d}.json:{hashlib.sha256(raw).hexdigest()}\n".encode())
        d = json.loads(raw)
        need(type(d.get("n")) is int and d["n"] == n and d.get("family") == "M3", f"{path.name}: header")
        pairs = d["classes"]
        need(all(type(p) is list and len(p) == 2 and all(type(v) is int for v in p) for p in pairs), f"{path.name}: pairs")
        literal_check(n, [tuple(p) for p in pairs], "M3")
        seen += 1
    need(agg.hexdigest() == SECONDARY_DIGEST, f"secondary digest {agg.hexdigest()}")
    return {"files": seen, "range": [98, 107], "digest": SECONDARY_DIGEST,
            "note": "optional Theorem C only; not part of H351 or of the headline theorem"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--reach", type=int, default=1_000_000)
    ap.add_argument("--literal", type=int, default=1000)
    ap.add_argument("--sweep", type=int, default=12000)
    a = ap.parse_args()
    t0 = time.time()
    out = {}
    bases, out["R1_R2_H351"] = r1_r2()
    out["R3_lane_lemma"] = r3()
    out["R4_universal_step_arithmetic"] = r4()
    out["R5_reachability"], out["R6_endpoint_sensitivity"] = r5_r6(bases, a.reach)
    big = [10**5 + 1, 3**13, 10**7 + 7, 2 * 3**15 + 1, 10**9, 10**12 + 39, 10**15]
    out["R7_constructed_covers"] = r7(bases, a.literal, a.sweep, big)
    out["R8_negative_controls"] = r8(bases)
    out["R9_secondary_theorem_C_only"] = r9()
    out["status"] = "P05_INDEPENDENT_RECONSTRUCTION_PASS"
    out["seconds"] = round(time.time() - t0, 1)
    text = json.dumps(out, indent=2)
    if a.json:
        a.json.write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    try:
        main()
    except Fail as exc:
        print(f"P05_INDEPENDENT_RECONSTRUCTION_FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
