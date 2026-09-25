#!/usr/bin/env python3
"""Search X_T(Q) through the genus-2 quotients Y_T and Z_T (research/P02_ORDER4.md, section 4).

For an order-4 labelled triple (A,B,C), a rational point (P, w) of X_T : w^2 = f(P) = d0 d2 + 1 gives
  * a rational point (w, eta) of Y_T : eta^2 = -L(w^2) Delta(w^2)      (eta = (bc/a) y(P)(1 + psi(x)));
  * a rational point (tau, z) of Z_T : z^2 = (1+BC)(tau^2+BC)[(ABC(1+BC) - kappa(tau^2+BC))^2
                                                   - 4B^2C^2(1-tau^2)(tau^2+BC)],   u = (1+BC)/(tau^2+BC).
Conversely a point of Y_T (resp. Z_T) gives u = w^2 (resp. u(tau)); x = x(P) is a root of
BC x^2 + (ABC u - kappa) x + BC(u - 1) (rational iff Delta(u) is a square); P is a coset point iff
Ax+1, Bx+1, Cx+1 are squares; then the 4-cycle d_i = x(P + iR) is built by the group law and all 21
pairs of T u {d0..d3} are tested exactly.  hyperellratpoints(., HB) is complete for points of naive
height <= HB on the given model (ratpoints), so every X_T point whose w (for Y_T) or tau (for Z_T)
has height <= HB is found.

Output: results/P02/order4_theory/xt_search.jsonl (one record per triple; resumable).
Usage: nice -n 5 python3 results/P02/order4_theory/xt_search.py HB
"""
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import o4lib as L  # noqa: E402

sys.set_int_max_str_digits(0)
OUT = os.path.join(HERE, "xt_search.jsonl")


def poly_str(coeffs_low_high, var="x"):
    terms = []
    for i, c in enumerate(coeffs_low_high):
        if c != 0:
            terms.append("(%s)*%s^%d" % (L.pq(c), var, i))
    return "+".join(terms) if terms else "0"


def pmul(p1, p2):
    out = [Fr(0)] * (len(p1) + len(p2) - 1)
    for i, a in enumerate(p1):
        for j, b in enumerate(p2):
            out[i + j] += a * b
    return out


def analyse(lab, hb, pari):
    A, B, C = lab
    ud = L.uline(lab)
    d2, d1, d0 = ud["Delta"]
    kap = ud["kappa"]
    E = L.Curve(*lab)
    bc = B * C
    # Y_T: eta^2 = -L(w^2) Delta(w^2), -L(u) = (bc+1) - bc u
    mL = [bc + 1, Fr(0), -bc]                       # in w: (bc+1) - bc w^2
    Dw = [d0, Fr(0), d1, Fr(0), d2]                 # Delta(w^2)
    Ypol = pmul(mL, Dw)
    # Z_T: (1+bc)(tau^2+bc)[(ABC(1+bc) - kappa(tau^2+bc))^2 - 4 bc^2 (1-tau^2)(tau^2+bc)]
    t2bc = [bc, Fr(0), Fr(1)]
    lin = [A * B * C * (1 + bc) - kap * bc, Fr(0), -kap]            # ABC(1+bc) - kappa(tau^2+bc)
    sq = pmul(lin, lin)
    oth = pmul([Fr(1), Fr(0), Fr(-1)], t2bc)                       # (1-tau^2)(tau^2+bc)
    br = [s - 4 * bc * bc * o for s, o in zip(sq, oth + [Fr(0)] * (len(sq) - len(oth)))]
    Zpol = pmul([(1 + bc) * v for v in t2bc], br)
    found = {}

    def handle(u, src):
        if u in found:
            found[u]["src"].add(src)
            return
        rec = {"u": u, "src": {src}}
        s = L.sqrt_q(d2 * u * u + d1 * u + d0)
        if s is None:
            rec["x_rational"] = False
        else:
            xs = sorted({(-(A * B * C * u - kap) + sg * s) / (2 * bc) for sg in (1, -1)})
            rec["x"] = xs
            rec["coset"] = []
            for xv in xs:
                if xv == 0 or not E.in_coset(xv):
                    rec["coset"].append(None)
                    continue
                P = E.point_from_x(xv)
                cyc = L.cycle(lab, P)
                seven = list(lab) + cyc
                rec["coset"].append({"cycle": cyc, "distinct_nonzero": len(set(seven)) == 7 and 0 not in seven,
                                     "missing": L.all_pairs_missing(seven)})
        found[u] = rec

    for nm, pol in (("Y_T", Ypol), ("Z_T", Zpol)):
        P = pari(poly_str(pol))
        pts = pari.hyperellratpoints(P, hb)
        for pt in pts:
            if len(pt) < 2:
                continue
            t = Fr(str(pt[0]))
            if nm == "Y_T":
                u = t * t
            else:
                if t * t + bc == 0:
                    continue
                u = (1 + bc) / (t * t + bc)
                if not L.is_sq(u):
                    continue      # X_T needs u = w^2
            handle(u, nm)
    out = []
    for u, rec in sorted(found.items()):
        r = {"u": L.fmt(u), "src": sorted(rec["src"])}
        if "x" in rec:
            r["x"] = [L.fmt(v) for v in rec["x"]]
            r["coset"] = [None if c is None else {"cycle": [L.fmt(v) for v in c["cycle"]],
                                                  "distinct_nonzero": c["distinct_nonzero"], "missing": c["missing"]}
                          for c in rec["coset"]]
        else:
            r["x_rational"] = False
        out.append(r)
    hits = [r for r in out for c in r.get("coset", []) if c and c["distinct_nonzero"] and len(c["missing"]) <= 1]
    return out, hits


def main():
    hb = int(sys.argv[1])
    pari = L.pari()
    done = set()
    if os.path.exists(OUT):
        for line in open(OUT):
            r = json.loads(line)
            if r["hb"] >= hb:
                done.add(tuple(r["key"]))
    for line in open(os.path.join(HERE, "xt_ranks.jsonl")):
        r = json.loads(line)
        key = tuple(r["key"])
        if key in done:
            continue
        lab = [Fr(v) for v in r["labelled"]]
        pts, hits = analyse(lab, hb, pari)
        rec = {"key": r["key"], "labelled": r["labelled"], "src": r["src"], "kind": r["kind"], "hb": hb,
               "points": pts, "n_u": len(pts), "hits": hits}
        with open(OUT, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        print(r["src"], r["kind"], "u-values:", len(pts), "coset x:",
              sum(1 for p in pts for c in p.get("coset", []) if c), "HITS:", len(hits), flush=True)


if __name__ == "__main__":
    main()
