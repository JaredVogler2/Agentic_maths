#!/usr/bin/env python3
"""Symbolic derivation/verification of the regular extension formulas (sympy).

Triple -> quadruple.  Ansatz: a d + 1 = (a t + r s)^2 with r^2=ab+1, s^2=ac+1,
t^2=bc+1.  Expanding, a d = a^2 t^2 + 2 a r s t + r^2 s^2 - 1
= a (a + b + c + 2abc + 2 r s t), hence d = a+b+c+2abc+2rst, which is symmetric in
a,b,c, so b d + 1 and c d + 1 are the analogous squares.  Checked below.

Quadruple -> quintuple.  Ansatz (Euler/Dujella): (abcd-1)^2 (a e + 1) =
(a r_bc r_bd r_cd + r_ab r_ac r_ad)^2.  Expanding with r_xy^2 = xy+1 gives
(abcd-1)^2 a e = a[(a+b+c+d)(abcd+1) + 2(abc+abd+acd+bcd) + 2R] where
R = prod of all six r_xy, i.e. the formula in regular.py, which is symmetric in
a,b,c,d; so the ansatz holds for every element.  The polynomial identity needed
is checked below (reduction modulo r_xy^2 - (xy+1)).

Also checked: the quintuple regularity relation
  (abcde + 2abc + a + b + c - d - e)^2 = 4 (ab+1)(ac+1)(bc+1)(de+1)
holds for e = e_{+-} (numerically, on random quadruples, exact rationals).

Run: python3 derive_regular.py   (prints OK lines; exit 0 on success)
"""

import sys
from fractions import Fraction

import sympy as sp


def check_triple():
    a, b, c, r, s, t = sp.symbols("a b c r s t")
    d = a + b + c + 2 * a * b * c + 2 * r * s * t
    rel = {r**2: a * b + 1, s**2: a * c + 1, t**2: b * c + 1}
    ok = True
    for lhs, rhs in [(a * d + 1, (a * t + r * s) ** 2),
                     (b * d + 1, (b * s + r * t) ** 2),
                     (c * d + 1, (c * r + s * t) ** 2)]:
        diff = sp.expand(lhs - rhs)
        diff = sp.expand(diff.subs(rel))
        # reduce any leftover even powers
        diff = sp.expand(sp.rem(sp.rem(sp.rem(diff, r**2 - (a*b+1), r), s**2 - (a*c+1), s), t**2 - (b*c+1), t))
        ok &= (diff == 0)
    print("triple regular extension identities:", "OK" if ok else "FAIL")
    return ok


def check_quad():
    a, b, c, d = sp.symbols("a b c d")
    names = ["ab", "ac", "ad", "bc", "bd", "cd"]
    R = {n: sp.Symbol("r_" + n) for n in names}
    val = {"ab": a*b+1, "ac": a*c+1, "ad": a*d+1, "bc": b*c+1, "bd": b*d+1, "cd": c*d+1}
    P = a * b * c * d
    Rall = sp.Mul(*R.values())
    num = (a + b + c + d) * (P + 1) + 2 * (a*b*c + a*b*d + a*c*d + b*c*d) + 2 * Rall
    # (abcd-1)^2 (a e + 1) with e = num/(abcd-1)^2
    lhs = a * num + (P - 1) ** 2
    rhs = (a * R["bc"] * R["bd"] * R["cd"] + R["ab"] * R["ac"] * R["ad"]) ** 2
    diff = sp.expand(lhs - rhs)
    for n in names:
        diff = sp.expand(sp.rem(diff, R[n] ** 2 - val[n], R[n]))
    ok = (diff == 0)
    print("quadruple regular extension identity (a e + 1 square):", "OK" if ok else "FAIL")
    return ok


def check_quintuple_relation(trials=30, seed=1):
    import random
    sys.path.insert(0, __file__.rsplit("/", 1)[0])
    from regular import triple_ext, quad_ext
    from verify_frac import check_tuple
    rng = random.Random(seed)
    ok = True
    done = 0
    while done < trials:
        # random Diophantine pair {a,b}: a random, b = (r^2-1)/a with r random
        a = Fraction(rng.randint(-30, 30) or 1, rng.randint(1, 30))
        r = Fraction(rng.randint(-40, 40), rng.randint(1, 20))
        b = (r * r - 1) / a
        if b == 0 or b == a:
            continue
        c = a + b + 2 * r  # regular extension of a pair: {a,b,a+b+2r}
        if c in (0, a, b):
            continue
        d = triple_ext(a, b, c)[rng.randint(0, 1)]
        if d in (0, a, b, c) or a * b * c * d == 1:
            continue
        for e in quad_ext(a, b, c, d):
            if e == 0 or e in (a, b, c, d):
                continue
            good, _ = check_tuple([a, b, c, d, e])
            rel = (a*b*c*d*e + 2*a*b*c + a + b + c - d - e) ** 2 == 4*(a*b+1)*(a*c+1)*(b*c+1)*(d*e+1)
            ok &= good and rel
        done += 1
    print("random quintuples via regular extensions (%d quadruples): %s" % (trials, "OK" if ok else "FAIL"))
    return ok


if __name__ == "__main__":
    res = [check_triple(), check_quad(), check_quintuple_relation()]
    sys.exit(0 if all(res) else 1)
