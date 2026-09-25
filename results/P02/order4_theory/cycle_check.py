#!/usr/bin/env python3
"""Exact check of the 4-cycle lemma, the closed forms u0 = d0 d2 + 1 = f(d0), u1 = d1 d3 + 1 = rho(u0)
= G(d0)/(abc d0 - 1)^2, and the R-edge square identity, on coset points of the order-4 triples of
xt_ranks.jsonl whose E_T generators PARI finds (ellrank, effort 1).

For each triple: P = S + 2 * sum(m_i G_i) + t (t in 2E(Q)_tors = <R>), |m_i| <= M, P of infinite order;
the cycle d_i = x(P + iR) is built with the exact group law (o4lib.Curve), and all 21 pairs of
T u {d0..d3} are tested.  Output: results/P02/order4_theory/cycle_check.json.
Usage: nice -n 5 python3 results/P02/order4_theory/cycle_check.py [M]
"""
import itertools
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import o4lib as L  # noqa: E402

sys.set_int_max_str_digits(0)


def main():
    M = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    pari = L.pari()
    out = []
    for line in open(os.path.join(HERE, "xt_ranks.jsonl")):
        r = json.loads(line)
        lab = [Fr(v) for v in r["labelled"]]
        A, B, C = lab
        E = L.Curve(*lab)
        Rp = E.R()
        # PARI model: E_abc -> monic (X = abc x, Y = abc y)
        abc = A * B * C
        Em = pari.ellinit([0, L.pq(A * B + A * C + B * C), 0, L.pq(A * B * A * C + A * B * B * C + A * C * B * C),
                           L.pq(A * B * A * C * B * C)])
        pari.setrand(1)
        try:
            rk = pari.ellrank(Em, 1)
        except Exception:  # noqa: BLE001
            continue
        gens = rk[3]
        if len(gens) == 0:
            out.append({"src": r["src"], "gens": 0})
            continue
        G = [(Fr(str(g[0])) / abc, Fr(str(g[1])) / abc) for g in gens]
        for g in G:
            assert E.on(g)
        ud = L.uline(lab)
        uR, k = ud["uR"], ud["k"]
        s1, s2 = A + B + C, A * B + A * C + B * C
        n_cyc = n_deg = 0
        bad = []
        pattern = {}
        for co in itertools.product(range(-M, M + 1), repeat=len(G)):
            if all(c == 0 for c in co):
                continue
            Q = None
            for c, g in zip(co, G):
                Q = E.add(Q, E.mul(g, 2 * c))
            for i in range(4):
                P = E.add(E.add(E.S(), Q), E.mul(Rp, i))
                if P is None:
                    continue
                cyc = L.cycle(lab, P)
                if cyc is None:
                    continue
                seven = list(lab) + cyc
                if len(set(seven)) < 7 or 0 in seven:
                    n_deg += 1
                    continue
                n_cyc += 1
                miss = L.all_pairs_missing(seven)
                key = str(miss)
                pattern[key] = pattern.get(key, 0) + 1
                d0, d1, d2, d3 = cyc
                u0 = d0 * d2 + 1
                u1 = d1 * d3 + 1
                G0 = (abc * abc + 1) * d0 * d0 - 2 * (s1 + 3 * abc) * d0 + (s1 * s1 - 4 * s2 - 3)
                ok = (u0 == L.diag_f(lab, d0) and u1 == G0 / (abc * d0 - 1) ** 2 and (u1 - uR) * (u0 - uR) == k
                      and set(miss) <= {(3, 5), (4, 6)})
                if not ok:
                    bad.append(co)
        rec = {"src": r["src"], "kind": r["kind"], "gens": len(G), "box": M, "cycles": n_cyc, "degenerate": n_deg,
               "missing_pattern_counts": pattern, "failures": [list(b) for b in bad]}
        out.append(rec)
        print(r["src"], r["kind"], "gens", len(G), "cycles", n_cyc, "degenerate", n_deg, "patterns", pattern,
              "FAIL" if bad else "ok", flush=True)
    json.dump(out, open(os.path.join(HERE, "cycle_check.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
