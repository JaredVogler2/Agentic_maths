#!/usr/bin/env python3
"""Frobenius check of J(D_mu) ~ E_mu x E''_mu (research/P02_ORDER4.md, section 2.4):
#D_mu(F_p) = p + 1 - a_p(E_mu) - a_p(E''_mu), where
  D_mu  : y^2 = (1 - w^2)(beta^2 - w^2)(gamma^2 - w^2)          (genus 2, even sextic),
  E_mu  : Y^2 = (X + 1)(X + beta^2)(X + gamma^2),
  E''_mu: Y^2 = (U - 1)(U - c^2)(U - s^2),  c = 1/beta, s = 1/gamma,
counted directly on the sextic model.  Output: frobenius_D.json."""
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import o4lib as L  # noqa: E402
from frobenius_check import chi, modp  # noqa: E402


def main():
    pari = L.pari()
    out = []
    for mu in (Fr(3, 5), Fr(2, 5), Fr(5, 8), Fr(1, 4), Fr(4, 15), Fr(7, 11)):
        be, ga = L.beta_gamma(mu)
        e1 = [Fr(-1), -be * be, -ga * ga]
        e2 = [Fr(1), 1 / (be * be), 1 / (ga * ga)]
        curves = []
        for es in (e1, e2):
            s1 = -(es[0] + es[1] + es[2])
            s2 = es[0] * es[1] + es[0] * es[2] + es[1] * es[2]
            s3 = -es[0] * es[1] * es[2]
            curves.append(pari.ellinit([0, L.pq(s1), 0, L.pq(s2), L.pq(s3)]))
        bad = set()
        for C in curves:
            bad |= set(int(q) for q in pari.factor(abs(pari.numerator(C[11])))[0])
        for v in (mu, 1 - mu, 1 + mu, 1 + mu * mu, be, ga, be * be - 1, ga * ga - 1, be * be - ga * ga):
            for q in (v.numerator, v.denominator):
                if abs(q) > 1:
                    bad |= set(int(r) for r in pari.factor(abs(q))[0])
        fails, n = [], 0
        for p in [int(q) for q in pari.primes(80)]:
            if p < 5 or p in bad:
                continue
            b2, g2 = modp(be * be, p), modp(ga * ga, p)
            cnt = 0
            for w in range(p):
                v = w * w % p
                cnt += 1 + chi((1 - v) * (b2 - v) * (g2 - v), p)
            cnt += 1 + chi(-1, p)          # two points at infinity iff -1 (leading coefficient) is a square
            ap = [int(pari.ellap(C, p)) for C in curves]
            n += 1
            if cnt != p + 1 - ap[0] - ap[1]:
                fails.append(p)
        rec = {"mu": L.fmt(mu), "primes": n, "fails": fails,
               "N_E": str(pari.ellglobalred(curves[0])[0]), "N_E''": str(pari.ellglobalred(curves[1])[0]),
               "tors_E''": [int(v) for v in pari.elltors(curves[1])[1]]}
        out.append(rec)
        print(rec, flush=True)
    json.dump(out, open(os.path.join(HERE, "frobenius_D.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
