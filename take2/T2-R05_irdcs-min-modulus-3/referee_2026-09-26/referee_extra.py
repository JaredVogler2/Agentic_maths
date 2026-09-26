#!/usr/bin/env python3
"""T2-R05 hostile referee, extra checks (2026-09-26).  Uses the referee's own construction/checkers in
referee_check.py (no repository code).

  (a) mutation tests: both checkers must reject corrupted covers;
  (b) exact verification at astronomically large n WITHOUT stepping through [1, n]:
      pairwise CRT disjointness inside [1, n] + sum of hit counts == n  (together equivalent to exactness),
      plus distinct moduli, normalised residues, family predicate, >= 2 hits;
  (c) exhaustive enumeration n <= ENUM (own backtracking), with the distribution of the least modulus.
Usage: python3 referee_extra.py [ENUM]   (default 26)
"""
import math
import random
import sys

sys.argv = sys.argv[:1] + ["2000", "0"] + sys.argv[1:]   # referee_check parses HI, ENUM_MAX at import
import referee_check as R  # noqa: E402

ENUM = int(sys.argv[3]) if len(sys.argv) > 3 else 26


def crt_first(a1, m1, a2, m2):
    """least x >= 1 with x = a1 (mod m1) and x = a2 (mod m2), or None if the classes are disjoint in Z."""
    g = math.gcd(m1, m2)
    if (a2 - a1) % g:
        return None
    m1g, m2g = m1 // g, m2 // g
    t = ((a2 - a1) // g) * pow(m1g, -1, m2g) % m2g if m2g > 1 else 0
    lcm = m1 * m2g
    x = (a1 + m1 * t) % lcm
    return x if x else lcm


def check_crt(n, classes, fam):
    mods = [m for _, m in classes]
    if len(set(mods)) != len(mods):
        return "repeated modulus"
    tot = 0
    for a, m in classes:
        if m < 2 or not (1 <= a <= m) or not R.FAMILY[fam](m):
            return f"bad class ({a},{m})"
        h = (n - a) // m + 1 if a <= n else 0
        if h < 2:
            return f"class ({a},{m}) has {h} hits"
        tot += h
    if tot != n:
        return f"sum of hits {tot} != n"
    k = len(classes)
    for i in range(k):
        a1, m1 = classes[i]
        for j in range(i + 1, k):
            a2, m2 = classes[j]
            x = crt_first(a1, m1, a2, m2)
            if x is not None and x <= n:
                return f"classes ({a1},{m1}) and ({a2},{m2}) meet at {x} <= n"
    return None


def main():
    R.load_all()
    random.seed(20260926)

    # (b0) the CRT checker agrees with the step checker on real covers and on mutants (sanity of the method)
    # (a) mutation tests
    samples = [("N3", a, list(R.N3(a))) for a in (41, 81, 82, 500, 1999)]
    samples += [("M3", n, list(R.M3(n))) for n in (109, 326, 327, 700, 1999)]
    samples += [("E", n, R.E(n)) for n in (217, 218, 999, 2000)]
    samples += [("P", n, R.BASES[("P", n)]) for n in (17, 50, 108)]
    samples += [("M4", n, R.BASES[("M4", n)]) for n in (20, 98, 190)]
    killed = survived = 0
    agree = 0
    for fam, n, cl in samples:
        for r in (R.check_step(n, cl, fam), R.check_literal(n, cl, fam), check_crt(n, cl, fam)):
            if r:
                R.fail(f"valid sample {fam}({n}) rejected: {r}")
        for trial in range(60):
            mut = list(cl)
            i = random.randrange(len(mut))
            a, m = mut[i]
            kind = trial % 6
            if kind == 0:                      # shift a residue
                mut[i] = (a % m + 1, m)
            elif kind == 1:                    # drop a class
                del mut[i]
            elif kind == 2:                    # copy another class's modulus
                j = (i + 1) % len(mut)
                mut[i] = (min(a, mut[j][1]), mut[j][1])
            elif kind == 3:                    # change a modulus by +1 (keep 1 <= a <= m)
                mut[i] = (a, m + 1)
            elif kind == 4:                    # family violation: modulus 3 / 2 / 6 injected
                bad = {"N3": 3 * (m + 1), "M3": 3 * m + 1, "E": 2 if m != 2 else 3, "P": 2, "M4": 3}[fam]
                mut[i] = (min(a, bad), bad)
            else:                              # add a spurious extra class
                mut.append((1, 10 ** 6 + 7))
            res = [R.check_step(n, mut, fam), R.check_literal(n, mut, fam), check_crt(n, mut, fam)]
            if all(res):
                killed += 1
                agree += 1
            elif not any(res):
                survived += 1              # mutation happened to produce another valid cover
                agree += 1
            else:
                R.fail(f"checkers disagree on mutant of {fam}({n}) kind {kind}: {res}")
    print(f"(a) mutation test: {len(samples)} valid covers accepted by 3 checkers; {killed + survived} mutants, "
          f"{killed} rejected by all 3, {survived} accepted by all 3 (genuinely valid), checker agreement {agree}")

    # (b) exact CRT verification at huge n
    for n in (10 ** 9, 10 ** 9 + 1, 2 * 10 ** 9 + 5, 10 ** 18, 10 ** 18 + 3):
        for name, cl, fam in (("M3", list(R.M3(n)), "M3"), ("E", R.E(n), "E"), ("N3", list(R.N3(n)), "N3")):
            r = check_crt(n, cl, fam)
            print(f"(b) {name}({n}): {len(cl)} classes, exact CRT check {'OK' if r is None else r}")
            if r:
                R.fail(f"CRT {name}({n}) {r}")
    for n in (10 ** 100,):
        cl = list(R.M3(n))
        mods = [m for _, m in cl]
        tot = sum((n - a) // m + 1 for a, m in cl)
        print(f"(b) M3(10^100): {len(cl)} classes (proof §9 table: 37722); moduli distinct {len(set(mods)) == len(mods)}; "
              f"all divisible by 3 {all(m % 3 == 0 for m in mods)}; sum of hits == n {tot == n} (pairwise CRT not run: "
              f"{len(cl) * (len(cl) - 1) // 2} pairs)")
    print("(b) class counts vs proof §9 table:",
          {k: len(R.M3(10 ** k)) for k in (3, 4, 5, 6, 9, 18)}, "(expected 61, 122, 184, 255, 495, 1599)")

    # (c) enumeration with least-modulus distribution
    print("(c) n: #IRDCS | least-modulus distribution {m1: count}")
    for n in range(1, ENUM + 1):
        covs = R.enumerate_irdcs(n)
        dist = {}
        for c in covs:
            m1 = R.minmod(c)
            dist[m1] = dist.get(m1, 0) + 1
        print(f"    n={n}: {len(covs)} | {dict(sorted(dist.items()))}")
    print("TOTAL FAILURES:", len(R.FAIL))


if __name__ == "__main__":
    main()
