#!/usr/bin/env python3
"""Clean-room re-implementation of the P05 construction of research/P05_PROOF.md.

Independence: written only from the text of research/P05_PROOF.md and the base
certificate files results/P05/base/{N3,M3,P}/nNNNN.json.  Nothing under src/p05/
was read or imported.  The proof's appendix reproduces the proof writer's own
scratch scripts; this file does not import or copy them.

Construction (fixed lane choices and fixed base ranges of sections 6-9):

  l_r(n, q)      = floor((n - r) / q) + 1                         (section 2)
  lift_{q,r}(C)  = {(r + q(c - 1), q d) : (c, d) in C}             (Lemma 2.3)
  N3(a), 41 <= a <= 81   : base file N3/nXXXX.json                 (H)
  N3(a), a >= 82         : {(1,2)} u lift_{2,2}(N3(l_2(a,2)))      (Thm A; Prop 4.1, r=2, r_s=1)
  M3(n), 109 <= n <= 326 : base file M3/nXXXX.json                 (H)
  M3(n), n >= 327        : {(3,3)} u lift_{3,2}(N3(l_2(n,3)))
                                   u lift_{3,1}(M3(l_1(n,3)))       (Thm B; Prop 4.2, r_v=1, r_i=2, r_s=3)
  P(n),  17 <= n <= 108  : base file P/nXXXX.json                  (H)
  P(n),  n >= 109        : M3(n)                                   (Main Theorem)

Own checker (check_cover): moduli are ints >= 2, residues normalised 1 <= a <= m,
moduli pairwise distinct, family predicate (P: m >= 3; M3: 3 | m; N3: 3 does not
divide m), a coverage array built by stepping through every class (every x in [n]
hit exactly once), and >= 2 hits per class (slice length cross-checked against
the closed form floor((n - a)/m) + 1).  A second, literal path tests (x - a) % m
for every x and every class for small n.  Every cover is also passed through the
independent C verifier verifiers/p05_verify.c (--stream mode).

Usage:
  python3 tests/p05/cleanroom_construct.py                  # full run (defaults below)
  python3 tests/p05/cleanroom_construct.py --hi 2000 --nrandom 10   # quick run
Writes JSONL certificate streams and summary.json to --out (a scratch directory).
"""
import argparse
import functools
import hashlib
import json
import math
import os
import random
import re
import subprocess
import sys
import time

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
BASE = os.path.join(REPO, "results", "P05", "base")
N3_BASE = (41, 81)
M3_BASE = (109, 326)
P_BASE = (17, 108)
# Manifest SHA-256 of hypothesis (H), copied from research/P05_PROOF.md section 11.2.
H_MANIFEST_SHA256 = "f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b"
DEFAULT_OUT = "/tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/cleanroom"


# ---------------------------------------------------------------- construction
def ell(n, q, r):
    """Lane length l_r(n, q) = |{x in [n] : x = r mod q}| (section 2)."""
    return (n - r) // q + 1


def lift(C, q, r):
    """lift_{q,r}(C) of Lemma 2.3 / Corollary 2.4 (C must consist of normalised classes)."""
    return tuple((r + q * (c - 1), q * d) for c, d in C)


@functools.lru_cache(maxsize=None)
def load_base(fam, n):
    """Base certificate of family fam and length n from (H), normalised (see ambiguity A1)."""
    lo, hi = {"N3": N3_BASE, "M3": M3_BASE, "P": P_BASE}[fam]
    if not lo <= n <= hi:
        raise ValueError(f"{fam} length {n} is outside the (H) range [{lo}, {hi}]")
    path = os.path.join(BASE, fam, f"n{n:04d}.json")
    with open(path) as fh:
        cert = json.load(fh)
    if cert["n"] != n or cert.get("family") != fam:
        raise ValueError(f"header mismatch in {path}")
    out = []
    for a, m in cert["classes"]:
        if type(a) is not int or type(m) is not int or m < 2:
            raise ValueError(f"bad class {(a, m)} in {path}")
        out.append(((a - 1) % m + 1, m))  # normalise the representative to 1..m
    return tuple(out)


@functools.lru_cache(maxsize=4096)
def N3(a):
    if a < N3_BASE[0]:
        raise ValueError(f"N3({a}) is not provided by the proof")
    if a <= N3_BASE[1]:
        return load_base("N3", a)
    # Prop 4.1 with r = 2 (recursion lane), r_s = 1 (single class (1, 2)).
    return ((1, 2),) + lift(N3(ell(a, 2, 2)), 2, 2)


@functools.lru_cache(maxsize=4096)
def M3(n):
    if n < M3_BASE[0]:
        raise ValueError(f"M3({n}) is not provided by the proof")
    if n <= M3_BASE[1]:
        return load_base("M3", n)
    # Prop 4.2 with r_v = 1 (M3 lane), r_i = 2 (N3 lane), r_s = 3 (single class (3, 3)).
    return ((3, 3),) + lift(N3(ell(n, 3, 2)), 3, 2) + lift(M3(ell(n, 3, 1)), 3, 1)


def P(n):
    if n < P_BASE[0]:
        raise ValueError(f"P({n}) is not provided by the proof")
    if n <= P_BASE[1]:
        return load_base("P", n)
    return M3(n)


def N3_closed_form(a):
    """Section 9 closed form: {(2^(i-1), 2^i) : 1 <= i <= j} u {(2^j c, 2^j d) : (c,d) in B_N(a_j)}."""
    if a <= N3_BASE[1]:
        return load_base("N3", a)
    j = 1
    while a >> j > N3_BASE[1]:
        j += 1
    s = 1 << j
    return tuple((1 << (i - 1), 1 << i) for i in range(1, j + 1)) + tuple(
        (s * c, s * d) for c, d in load_base("N3", a >> j))


# ------------------------------------------------------------------- checkers
def _pred(fam, m):
    return {"P": m >= 3, "M3": m % 3 == 0 and m >= 3, "N3": m % 3 != 0}[fam]


def check_cover(n, C, fams=("P",)):
    """Own check via a coverage array.  Returns a list of problems (empty = valid)."""
    probs = []
    if type(n) is not int or n < 1:
        return [f"bad n {n!r}"]
    if not C:
        return ["empty class list"]
    for a, m in C:
        if type(a) is not int or type(m) is not int or m < 2:
            probs.append(f"bad class {(a, m)}")
        elif not 1 <= a <= m:
            probs.append(f"class {(a, m)} not normalised")
    if probs:
        return probs
    ms = [m for _, m in C]
    if len(set(ms)) != len(ms):
        dups = sorted({m for m in ms if ms.count(m) > 1})
        probs.append(f"duplicate moduli {dups[:5]}")
    for fam in fams:
        badm = [m for m in ms if not _pred(fam, m)]
        if badm:
            probs.append(f"family {fam} violated by moduli {sorted(badm)[:5]}")
    if min(ms) < 3 and "N3" not in fams:
        probs.append(f"min modulus {min(ms)} < 3")
    cnt = np.zeros(n + 1, dtype=np.int32)
    for a, m in C:
        h = len(range(a, n + 1, m))
        if h != ((n - a) // m + 1 if a <= n else 0):
            probs.append(f"internal hit-count mismatch at {(a, m)}")
        if h < 2:
            probs.append(f"class {(a, m)} has {h} hits")
        cnt[a::m] += 1
    if cnt[0] != 0:
        probs.append("internal: index 0 touched")
    unc = np.flatnonzero(cnt[1:] == 0) + 1
    mult = np.flatnonzero(cnt[1:] > 1) + 1
    if unc.size:
        probs.append(f"x={int(unc[0])} uncovered ({unc.size} total)")
    if mult.size:
        probs.append(f"x={int(mult[0])} covered {int(cnt[mult[0]])} times ({mult.size} total)")
    return probs


def check_literal(n, C, fams=("P",)):
    """Second own path: literal (x - a) % m test for every x in [n] and every class (O(n r))."""
    probs = []
    ms = [m for _, m in C]
    if len(set(ms)) != len(ms):
        probs.append("duplicate moduli")
    for fam in fams:
        if not all(_pred(fam, m) for m in ms):
            probs.append(f"family {fam}")
    hits = [0] * len(C)
    for x in range(1, n + 1):
        k = 0
        for i, (a, m) in enumerate(C):
            if (x - a) % m == 0:
                k += 1
                hits[i] += 1
        if k != 1:
            probs.append(f"x={x} hit {k} times")
            break
    if min(hits) < 2:
        probs.append("class with < 2 hits")
    return probs


def cert_line(n, C):
    return json.dumps({"n": n, "classes": [[a, m] for a, m in C]}, separators=(",", ":"))


def run_c_verifier(cver, path, min_modulus, expect_count):
    rc = subprocess.run([cver, "--stream", "--quiet", "--min-hits", "2", "--min-modulus",
                         str(min_modulus), path], capture_output=True, text=True)
    summ = [l for l in rc.stdout.splitlines() if l.startswith("SUMMARY")]
    info = {"exit": rc.returncode, "summary": summ[-1] if summ else None,
            "non_accept_lines": [l for l in rc.stdout.splitlines() if l.startswith("line")][:5]}
    m = re.search(r"certificates=(\d+) accept=(\d+)", info["summary"] or "")
    info["certificates"], info["accept"] = (int(m.group(1)), int(m.group(2))) if m else (None, None)
    info["ok"] = rc.returncode == 0 and info["accept"] == expect_count == info["certificates"]
    return info


# ------------------------------------------------------------------- runs
def check_H():
    """Own literal re-check of the 351 files of (H) plus the manifest SHA-256 of section 11.2."""
    H = [("N3", n) for n in range(N3_BASE[0], N3_BASE[1] + 1)] + \
        [("M3", n) for n in range(M3_BASE[0], M3_BASE[1] + 1)] + \
        [("P", n) for n in range(P_BASE[0], P_BASE[1] + 1)]
    man = hashlib.sha256()
    bad = []
    for fam, n in H:
        rel = f"{fam}/n{n:04d}.json"
        with open(os.path.join(BASE, rel), "rb") as fh:
            raw = fh.read()
        man.update(f"{rel}:{hashlib.sha256(raw).hexdigest()}\n".encode())
        C = load_base(fam, n)
        p = check_literal(n, C, (fam,)) + check_cover(n, C, (fam,))
        if p:
            bad.append((fam, n, p[:2]))
    return {"files": len(H), "bad": bad, "manifest_sha256": man.hexdigest(),
            "manifest_matches_proof": man.hexdigest() == H_MANIFEST_SHA256}


def check_lanes(N=3000):
    """Brute-force the lane-length facts the construction relies on (Lemma 2.1(a,b), 2.2)."""
    for q in (2, 3):
        for n in range(q, N):
            assert sum(ell(n, q, r) for r in range(1, q + 1)) == n
            for r in range(1, q + 1):
                assert ell(n, q, r) == sum(1 for x in range(1, n + 1) if x % q == r % q)
    for n in range(3, 20 * N):
        assert ell(n, 2, 2) == n // 2 and ell(n, 2, 1) == (n + 1) // 2
        assert ell(n, 3, 1) == -(-n // 3) and ell(n, 3, 2) == (n + 1) // 3 and ell(n, 3, 3) == n // 3
    return True


def mutation_selftest(cver, out, ns):
    """Mutants that provably break a cover must be rejected by the own checker and by C."""
    lines, own_missed = [], []
    for n in ns:
        C = list(P(n))
        i = len(C) // 2
        a, m = C[i]
        j = (i + 1) % len(C)
        muts = {
            "shift": C[:i] + [(a % m + 1, m)] + C[i + 1:],
            "drop": C[:i] + C[i + 1:],
            "dupmod": C[:j] + [(min(C[j][0], m), m)] + C[j + 1:],
            "mod2": C[:i] + [((a - 1) % 2 + 1, 2)] + C[i + 1:],
        }
        for name, D in muts.items():
            if not check_cover(n, D):
                own_missed.append((n, name))
            if n <= 2000 and not check_literal(n, D):
                own_missed.append((n, name, "literal"))
            lines.append(cert_line(n, D))
    path = os.path.join(out, "mutants.jsonl")
    with open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    rc = subprocess.run([cver, "--stream", "--quiet", path], capture_output=True, text=True)
    summ = [l for l in rc.stdout.splitlines() if l.startswith("SUMMARY")][-1]
    return {"mutants": len(lines), "own_missed": own_missed, "c_summary": summ,
            "c_all_rejected": f"accept=0" in summ and rc.returncode == 1}


def text_claims():
    """Class counts claimed in section 9 / 11.3 (count-only recursion on lengths)."""
    @functools.lru_cache(maxsize=None)
    def cN(a):
        return len(load_base("N3", a)) if a <= N3_BASE[1] else 1 + cN(a // 2)

    @functools.lru_cache(maxsize=None)
    def cM(n):
        return len(load_base("M3", n)) if n <= M3_BASE[1] else 1 + cN((n + 1) // 3) + cM(-(-n // 3))

    sys.setrecursionlimit(10000)
    bN = max((len(load_base("N3", a)), a) for a in range(41, 82))
    bM = max((len(load_base("M3", n)), n) for n in range(109, 327))
    counts = {k: cM(10 ** k) for k in (3, 4, 5, 6, 7, 9, 18, 100)}
    counts["3^13"] = cM(3 ** 13)
    maxP = max(((len(load_base("P", n)) if n <= 108 else cM(n)), n) for n in range(17, 100001))
    claimed = {3: 61, 4: 122, 5: 184, 6: 255, 9: 495, 18: 1599, 100: 37722, "3^13": 264, 7: 328}
    return {"beta_N": bN, "beta_M": bM, "counts": {str(k): v for k, v in counts.items()},
            "max_P_classes_17_1e5": maxP,
            "match": all(counts[k] == v for k, v in claimed.items()) and bN == (29, 78)
            and bM == (58, 322) and maxP == (193, 75816)}


def main():
    ap = argparse.ArgumentParser(
        description="Clean-room re-implementation of the P05 construction of research/P05_PROOF.md "
                    "(fixed lanes, bases exactly (H)), checked by its own checkers and by the C verifier. "
                    "Exit status 0 iff every check passes.")
    ap.add_argument("--lo", type=int, default=17,
                    help="first length of the P range to construct and check (>= 17; default 17)")
    ap.add_argument("--hi", type=int, default=20000,
                    help="last length of the P range, and of the N3 range [41, hi]; if hi < 41 the N3 "
                         "range is empty and is reported as skipped (default 20000)")
    ap.add_argument("--literal-max", type=int, default=1000,
                    help="also run the literal O(n*r) check for n <= this value (default 1000)")
    ap.add_argument("--nrandom", type=int, default=200,
                    help="number of random large n checked in addition to 1e5, 1e6, 1e7 (default 200)")
    ap.add_argument("--seed", type=int, default=20260923, help="seed for the random large n (default 20260923)")
    ap.add_argument("--rand-lo", type=int, default=20000, help="lower end for the random large n (default 20000)")
    ap.add_argument("--rand-hi", type=int, default=10 ** 7, help="upper end for the random large n (default 10^7)")
    ap.add_argument("--out", default=DEFAULT_OUT,
                    help="output directory for the JSONL certificate streams and summary.json "
                         "(a scratch directory; default: the session scratchpad)")
    ap.add_argument("--cver", default=None,
                    help="path of a compiled verifiers/p05_verify.c; built into --out if absent")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    cver = args.cver or os.path.join(args.out, "p05_verify")
    if not os.path.exists(cver):
        subprocess.run(["gcc", "-O2", "-Wall", "-Wextra", "-o", cver,
                        os.path.join(REPO, "verifiers", "p05_verify.c")], check=True)
    res = {"seed": args.seed, "python": sys.version.split()[0], "numpy": np.__version__}
    t0 = time.time()

    res["H"] = check_H()
    res["lanes"] = check_lanes()

    # 1. every n in [lo, hi]
    fails, lit_fails, lit_n, closed_mismatch = [], [], 0, []
    path_range = os.path.join(args.out, f"range_{args.lo}_{args.hi}.jsonl")
    with open(path_range, "w") as fh:
        for n in range(args.lo, args.hi + 1):
            C = P(n)
            fams = ("P", "M3") if n >= M3_BASE[0] else ("P",)
            p = check_cover(n, C, fams)
            if p:
                fails.append((n, p[:3]))
            if n <= args.literal_max:
                lit_n += 1
                q = check_literal(n, C, fams)
                if q:
                    lit_fails.append((n, q[:3]))
            fh.write(cert_line(n, C) + "\n")
    res["range"] = {"lo": args.lo, "hi": args.hi, "count": args.hi - args.lo + 1,
                    "own_fail_count": len(fails), "first_fails": fails[:3],
                    "literal_checked": lit_n, "literal_fail_count": len(lit_fails),
                    "first_literal_fails": lit_fails[:3]}
    res["range"]["c_verifier"] = run_c_verifier(cver, path_range, 3, args.hi - args.lo + 1)

    # 2. the intermediate N3 covers for every a in [41, hi], and the section-9 closed form.
    #    If --hi < 41 this range is empty: it is reported as skipped, not as a failure
    #    (an empty stream would otherwise make the C verifier exit 2).
    n3fails = []
    if args.hi < N3_BASE[0]:
        res["N3_range"] = {"skipped": True, "count": 0,
                           "reason": f"--hi {args.hi} < {N3_BASE[0]}: no N3 length in [{N3_BASE[0]}, hi]"}
    else:
        path_n3 = os.path.join(args.out, f"n3_41_{args.hi}.jsonl")
        with open(path_n3, "w") as fh:
            for a in range(N3_BASE[0], args.hi + 1):
                C = N3(a)
                p = check_cover(a, C, ("N3",))
                if p:
                    n3fails.append((a, p[:3]))
                if sorted(C) != sorted(N3_closed_form(a)):
                    closed_mismatch.append(a)
                fh.write(cert_line(a, C) + "\n")
        res["N3_range"] = {"skipped": False, "count": args.hi - 40, "own_fail_count": len(n3fails),
                           "first_fails": n3fails[:3], "closed_form_mismatch": closed_mismatch[:5],
                           "c_verifier_min_modulus_2": run_c_verifier(cver, path_n3, 2, args.hi - 40)}
    n3_c_ok = res["N3_range"]["skipped"] or res["N3_range"]["c_verifier_min_modulus_2"]["ok"]

    # 3. single large instances and random n
    rng = random.Random(args.seed)
    rand_ns = sorted(rng.sample(range(args.rand_lo, args.rand_hi + 1), args.nrandom))
    big_ns = [10 ** 5, 10 ** 6, 10 ** 7] + rand_ns
    big_fails, big_sizes = [], {}
    path_big = os.path.join(args.out, "big.jsonl")
    with open(path_big, "w") as fh:
        for n in big_ns:
            C = P(n)
            p = check_cover(n, C, ("P", "M3"))
            if p:
                big_fails.append((n, p[:3]))
            if n in (10 ** 5, 10 ** 6, 10 ** 7):
                big_sizes[str(n)] = len(C)
            if sorted(C) != sorted(((3, 3),) + lift(N3_closed_form(ell(n, 3, 2)), 3, 2)
                                   + lift(M3(ell(n, 3, 1)), 3, 1)):
                closed_mismatch.append(n)
            fh.write(cert_line(n, C) + "\n")
    res["big"] = {"count": len(big_ns), "random_count": len(rand_ns), "random_min": rand_ns[0],
                  "random_max": rand_ns[-1], "random_first5": rand_ns[:5],
                  "own_fail_count": len(big_fails), "first_fails": big_fails[:3],
                  "classes": big_sizes, "closed_form_mismatch": closed_mismatch[:5]}
    res["big"]["c_verifier"] = run_c_verifier(cver, path_big, 3, len(big_ns))

    res["mutation"] = mutation_selftest(cver, args.out, [17, 108, 109, 326, 327, 5000, 12345, 10 ** 6])
    res["text_claims"] = text_claims()
    res["seconds"] = round(time.time() - t0, 1)
    res["ALL_OK"] = (not res["H"]["bad"] and res["H"]["manifest_matches_proof"]
                     and not fails and not lit_fails and res["range"]["c_verifier"]["ok"]
                     and not n3fails and not closed_mismatch
                     and n3_c_ok
                     and not big_fails and res["big"]["c_verifier"]["ok"]
                     and not res["mutation"]["own_missed"] and res["mutation"]["c_all_rejected"]
                     and res["text_claims"]["match"])
    with open(os.path.join(args.out, "summary.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    print(json.dumps(res, indent=1))
    return 0 if res["ALL_OK"] else 1


if __name__ == "__main__":
    sys.exit(main())
