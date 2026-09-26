#!/usr/bin/env python3
"""Prior-art cross-check (research/P02_ORDER4.md, section 10): Dujella-Peral, "Elliptic curves induced by
Diophantine triples" (RACSAM 2019, arXiv:1712.02082), section 5, family of triples

    { 2(2w^4+4w^3+2w^2+1)(1+2w) / (w(2w+2w^2-1)(2+w)(w-1)(w+1)),  -2(w+1)^2(w-1)^2 / ((2+w)(2w+2w^2-1)w),
      2w^2(2+w)^2 / ((2w+2w^2-1)(w-1)(w+1)) },

whose curve has torsion Z/2 x Z/8 when 2w^4 + 4w^3 + 2w^2 + 1 is a square (their example: w = 26/89).

Checks, with exact arithmetic and PARI minimal models:
  * their example triple is Diophantine, REGULAR, and its R = (1/abc, rst/abc) is NOT of order 4
    (order4.check_order4_triple), although its curve has torsion Z/2 x Z/8;
  * every w = p/q (|p| <= 240, q < 120) on the quartic gives a curve; the curves found are compared with
    those of the Gamma-family members T(X1, X2) of section 2.6 (same minimal model).
Usage (repository root): nice -n 5 python3 results/P02/order4_theory/prior_art_dp_check.py
"""
import json
import os
import sys
from fractions import Fraction as Fr
from math import gcd, isqrt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from src.p02 import corpus as C  # noqa: E402
from src.p02 import order4 as O  # noqa: E402


def sq(q):
    q = Fr(q)
    return q >= 0 and isqrt(q.numerator) ** 2 == q.numerator and isqrt(q.denominator) ** 2 == q.denominator


def dp_triple(w):
    a = 2 * (2 * w ** 4 + 4 * w ** 3 + 2 * w ** 2 + 1) * (1 + 2 * w) / (w * (2 * w + 2 * w * w - 1) * (2 + w) * (w - 1) * (w + 1))
    b = -2 * (w + 1) ** 2 * (w - 1) ** 2 / ((2 + w) * (2 * w + 2 * w * w - 1) * w)
    c = 2 * w * w * (2 + w) ** 2 / ((2 * w + 2 * w * w - 1) * (w - 1) * (w + 1))
    return [a, b, c]


def main():
    pari = O.default_pari()

    def minimal(T):
        a, b, c = T
        g = lambda q: O.fraction_to_gen(pari, q)  # noqa: E731
        E = pari.ellinit([0, g(a * b + a * c + b * c), 0, g((a * b) * (a * c) + (a * b) * (b * c) + (a * c) * (b * c)),
                          g((a * b) * (a * c) * (b * c))])
        m = pari.ellminimalmodel(E)
        return tuple(str(m[i]) for i in range(5)), [int(v) for v in pari.elltors(E)[1]], str(pari.ellglobalred(E)[0])

    out = {}
    ex = [Fr(37471518967, 1381254420), Fr(5832225, 571948), Fr(6251648, 1562505)]
    chk = O.check_order4_triple(ex)
    mm, tors, cond = minimal(ex)
    out["example_w_26_89"] = {"triple": [C.fmt(v) for v in ex], "equals_family_at_26_89":
                              sorted(ex) == sorted(dp_triple(Fr(26, 89))), "diophantine": chk["diophantine"],
                              "regular": O._is_regular_triple(ex), "order_R": chk["order_R"],
                              "R_order_4": O.order4_labelling(ex) is not None, "torsion": tors, "conductor": cond}
    gamma = {}
    for X1, X2 in ((15, 8), (2415, -1768), (8109409, 10130640)):
        H = isqrt(X1 * X1 + X2 * X2)
        T = [Fr(H * (X1 - X2), X1 * X2), Fr(X1 * X1, H * X2), Fr(-X2 * X2, H * X1)]
        gamma[minimal(T)[0]] = {"X1X2": [X1, X2], "triple": [C.fmt(v) for v in T],
                                "R_order_4": O.order4_labelling(T) is not None, "regular": O._is_regular_triple(T)}
    curves = {}
    for q in range(1, 120):
        for p in range(-240, 241):
            if gcd(p, q) != 1:
                continue
            w = Fr(p, q)
            if w in (0, 1, -1, -2) or 2 * w + 2 * w * w - 1 == 0 or not sq(2 * w ** 4 + 4 * w ** 3 + 2 * w ** 2 + 1):
                continue
            T = dp_triple(w)
            if 0 in T or len(set(T)) < 3 or not C.is_diophantine(T):
                continue
            mm, tors, cond = minimal(T)
            e = curves.setdefault(mm, {"w": [], "torsion": tors, "conductor": cond, "R_order_4": [], "regular": []})
            e["w"].append(C.fmt(w))
            e["R_order_4"].append(O.order4_labelling(T) is not None)
            e["regular"].append(O._is_regular_triple(T))
    out["w_box"] = {"p": [-240, 240], "q": [1, 119]}
    out["curves"] = [dict(v, gamma_member=gamma.get(k)) for k, v in curves.items()]
    print(json.dumps(out, indent=1))
    with open(os.path.join(HERE, "prior_art_dp_check.json"), "w") as fh:
        json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
