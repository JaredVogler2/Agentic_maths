#!/usr/bin/env python3
"""Search for order-4 triples through the genus-2 curves D: Y^2 = (n^2-X1^2)(n^2-X2^2)(n^2-H^2).

Every order-4 triple (R of order 4, 2R = T_A) comes from a Pythagorean triple X1^2 + X2^2 = H^2 and a
rational n with (n^2 - X1^2)(n^2 - X2^2)(n^2 - H^2) = Y^2 != 0 (research/P02_ORDER4.md, section 2):
    1 + BC = n^2/H^2,  1 + AC = n^2/X1^2,  1 + AB = n^2/X2^2,
    A = +- H Y / (X1 X2 (n^2 - H^2)),  B = (n^2/X2^2 - 1)/A,  C = (n^2/X1^2 - 1)/A.
(mu = X2/(H + X1), w = H/n, y = H^2 Y/(X1 X2 n^3) in the mu-parametrisation.)

For all coprime p > q >= 1 with p <= PMAX (X1 = p^2-q^2, X2 = 2pq, H = p^2+q^2; common factors are
harmless) we run PARI hyperellratpoints(., HBOUND) on the sextic in n and classify each triple:
    regular   S of finite order (order 8): the C8 family;
    gamma     n^2 = X1^2 - X1 X2 + X2^2 or X1^2 + X1 X2 + X2^2: the Gamma-family (order-4 torsion of E'');
    sporadic  otherwise.
Output (append-only, resumable): results/P02/order4_theory/d_search.jsonl (one line per new triple,
deduplicated up to sign) and d_search_state.json (last p done).
Usage: nice -n 5 python3 results/P02/order4_theory/d_search.py PMAX HBOUND
"""
import json
import os
import sys
from fractions import Fraction as Fr
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import o4lib as L  # noqa: E402

OUT = os.path.join(HERE, "d_search.jsonl")
STATE = os.path.join(HERE, "d_search_state.json")


def load():
    seen = set()
    if os.path.exists(OUT):
        with open(OUT) as fh:
            for line in fh:
                rec = json.loads(line)
                seen.add(tuple(Fr(v) for v in rec["key"]))
    st = {"p_done": 0}
    if os.path.exists(STATE):
        st = json.load(open(STATE))
    return seen, st


def classify(lab, X1, X2, H, n):
    E = L.Curve(*lab)
    oS = E.order(E.S(), 16)
    if oS is not None:
        return "regular", oS
    if n * n in (X1 * X1 - X1 * X2 + X2 * X2, X1 * X1 + X1 * X2 + X2 * X2):
        return "gamma", None
    return "sporadic", None


def main():
    pmax, hb = int(sys.argv[1]), int(sys.argv[2])
    pari = L.pari()
    seen, st = load()
    start = st["p_done"] + 1
    for p in range(max(2, start), pmax + 1):
        new = []
        for q in range(1, p):
            if gcd(p, q) != 1:
                continue
            X1, X2, H = p * p - q * q, 2 * p * q, p * p + q * q
            pol = pari("(x^2-%d^2)*(x^2-%d^2)*(x^2-%d^2)" % (X1, X2, H))
            pts = pari.hyperellratpoints(pol, hb)
            for P in pts:
                if len(P) < 2 or P[1] == 0:
                    continue
                n = Fr(int(pari.numerator(P[0])), int(pari.denominator(P[0])))
                Y = Fr(int(pari.numerator(P[1])), int(pari.denominator(P[1])))
                if n <= 0:
                    continue  # n -> -n gives the same triple up to sign
                A = H * Y / (X1 * X2 * (n * n - H * H))
                B = (n * n / (X2 * X2) - 1) / A
                C = (n * n / (X1 * X1) - 1) / A
                T = (A, B, C)
                if not L.is_triple(T):
                    continue
                labs = L.order4_labels(T)
                if not labs:
                    continue
                key = L.canon(T)
                if key in seen:
                    continue
                seen.add(key)
                kind, oS = classify(labs[0], Fr(X1), Fr(X2), Fr(H), n)
                rec = {"key": [L.fmt(v) for v in key], "labelled": [L.fmt(v) for v in labs[0]],
                       "pyth": [X1, X2, H], "n": L.fmt(n), "p": p, "q": q, "kind": kind, "order_S": oS,
                       "height": max(L.height(v) for v in key)}
                new.append(rec)
        with open(OUT, "a") as fh:
            for rec in new:
                fh.write(json.dumps(rec) + "\n")
        st["p_done"] = p
        st["hbound"] = hb
        tmp = STATE + ".tmp"
        json.dump(st, open(tmp, "w"))
        os.replace(tmp, STATE)
        for rec in new:
            print(p, rec["kind"], rec["pyth"], rec["n"], rec["key"], flush=True)
    print("done p <=", pmax, "triples:", len(seen))


if __name__ == "__main__":
    main()
