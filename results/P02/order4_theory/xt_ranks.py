#!/usr/bin/env python3
"""Rank table for the diagonal curves of order-4 triples (research/P02_ORDER4.md, section 4) and the
complete determination of 4-cycle SEPTUPLES through T when the septuple curve G_T has rank 0.

For each order-4 triple T (labelled (A,B,C), 2R = T_A):
  * E_T, F_Y, F_Z (o4lib.curves_of): ellrank bounds (PARI 2.15, effort 1, seeded), torsion;
  * the twelve "coset curves" W^2 = q(x) of the x-line, q = (vx+1) bcN(x), (vx+1)(v'x+1) bcN(x),
    (vx+1) G(x), (vx+1)(v'x+1) G(x)  (v, v' in {A,B,C}), with
        N(x) = BC + kappa x - BC x^2  (d0 d2 + 1 = N(d0)/(BC(A d0 + 1))),
        G(x) = (p^2+1) x^2 - 2(s1 + 3p) x + (s1^2 - 4 s2 - 3)  (d1 d3 + 1 = G(d0)/(p d0 - 1)^2),
        p = ABC, s1 = A+B+C, s2 = AB+AC+BC:  every coset point P whose 4-cycle has a square diagonal
    gives a rational point on each N-curve (diagonal (d0,d2)) or each G-curve (diagonal (d1,d3));
    the "natural" points x = 0, phi(0) (N-curves) and x = d+, d- (G-curves) come from the degenerate
    4-cycle through S (d0 = 0) and are recorded with their orders;
  * the septuple curve G_T : w0^2 = u, w1^2 = rho(u) (genus 1; genus 0 when uR^2 = k), as the quartic
    Z^2 = (w0^2 - uR)(uR w0^2 - uR^2 + k); its Jacobian (ellfromeqn) rank; if the rank is 0 (upper
    bound 0, i.e. certified by 2-descent), G_T(Q) is either empty or has exactly #Jac(Q)_tors points;
    we search G_T(Q) (hyperellratpoints) and, if the count is reached, map every point to
    u0 = w0^2 -> x (roots of BC x^2 + (ABC u0 - kappa) x + BC(u0 - 1)) -> coset test -> 4-cycle,
    which determines ALL 4-cycle septuples through T (no assumption on E_T).
Output: results/P02/order4_theory/xt_ranks.jsonl (one record per triple; resumable).
Usage: nice -n 5 python3 results/P02/order4_theory/xt_ranks.py [--no-coset-curves] [--max-height H]
"""
import json
import os
import signal
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import o4lib as L  # noqa: E402

sys.set_int_max_str_digits(0)

OUT = os.path.join(HERE, "xt_ranks.jsonl")


class TO(Exception):
    pass


def _alarm(signum, frame):
    raise TO()


signal.signal(signal.SIGALRM, _alarm)


def timed(fn, secs):
    signal.alarm(secs)
    try:
        return fn()
    finally:
        signal.alarm(0)


def triples_to_do():
    out = []
    seen = set()
    src = os.path.join(HERE, "d_search.jsonl")
    if os.path.exists(src):
        for line in open(src):
            r = json.loads(line)
            out.append((r["kind"], [Fr(v) for v in r["labelled"]], "d_search p=%d" % r["p"]))
    # C8 members n = 3..5 (STRUCTURE 6.3) and the Gamma-family (k <= 2)
    sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "src", "p02"))
    C8 = [("9600/8897", "-6727/9840", "-32759/52080"),
          ("-12588840/3438799", "803551/15461160", "-202620431/111998040"),
          ("443606486400/78353251967", "-110805013463/632190765360", "116417548327079/20562616147920")]
    for i, T in enumerate(C8):
        out.append(("regular", [Fr(v) for v in T], "C8 n=%d" % (i + 3)))
    for g in L.gamma_family(2):
        out.append(("gamma", list(g["triple"]), "Gamma k=%d t=%d" % (g["k"], g["t"])))
    res = []
    for kind, T, src in out:
        labs = L.order4_labels(T)
        if not labs:
            continue
        key = L.canon(T)
        if key in seen:
            continue
        seen.add(key)
        res.append((kind, labs[0], src, key))
    return res


def curve_with_map(pari, q_coeffs, root=None):
    """W^2 = q(x) (coeffs low -> high, Fractions), degree 3 or 4 (degree 4 needs a rational root).
    Returns (ellinit, xmap) with xmap(X) the x-coordinate of a Weierstrass point with abscissa X."""
    q = [Fr(c) for c in q_coeffs]
    while q and q[-1] == 0:
        q.pop()
    if len(q) == 5:
        r = Fr(root)
        # x = r + 1/xi: xi^4 q(r + 1/xi) = cubic(xi); coefficients via Taylor expansion at r
        import sympy as sp
        X = sp.Symbol("X")
        qe = sum(sp.Rational(c.numerator, c.denominator) * X ** i for i, c in enumerate(q))
        sh = sp.Poly(sp.expand(qe.subs(X, X + sp.Rational(r.numerator, r.denominator))), X).all_coeffs()[::-1]
        sh = [Fr(int(sp.numer(c)), int(sp.denom(c))) for c in sh]  # sh[i] = coeff of X^i, sh[0] = 0
        assert sh[0] == 0
        # xi^4 * sum_i sh[i] xi^-i = sh[1] xi^3 + sh[2] xi^2 + sh[3] xi + sh[4]
        c3, c2, c1, c0 = sh[1], sh[2], sh[3], sh[4]
        E = L.ell_from_cubic(c3, c2, c1, c0)
        return E, (lambda Xw: None if Xw == 0 else r + c3 / Xw)
    assert len(q) == 4
    c0, c1, c2, c3 = q
    E = L.ell_from_cubic(c3, c2, c1, c0)
    return E, (lambda Xw: Xw / c3)


def polymul(p1, p2):
    out = [Fr(0)] * (len(p1) + len(p2) - 1)
    for i, a in enumerate(p1):
        for j, b in enumerate(p2):
            out[i + j] += a * b
    return out


def analyse(kind, lab, src, key, pari, coset_curves=True):
    A, B, C = lab
    rec = {"kind": kind, "src": src, "key": [L.fmt(v) for v in key], "labelled": [L.fmt(v) for v in lab],
           "height": max(L.height(v) for v in key)}
    md = L.mu_data(*lab)
    rec["mu"], rec["w"] = L.fmt(md["mu"]), L.fmt(md["w"])
    E = L.Curve(*lab)
    rec["order_S"] = E.order(E.S(), 16)
    cv = L.curves_of(lab)

    def rank(Ec, secs=120):
        pari.setrand(1)
        try:
            r = timed(lambda: pari.ellrank(Ec, 1), secs)
            return [int(r[0]), int(r[1]), len(r[3])], r[3]
        except TO:
            return None, None
        except Exception as e:  # noqa: BLE001
            return ["err: %s" % str(e)[:80]], None

    for nm in ("E_T", "F_Y", "F_Z"):
        rk, _ = rank(cv[nm])
        rec["rank_" + nm] = rk
        rec["tors_" + nm] = [int(v) for v in pari.elltors(cv[nm])[1]]
    ud = L.uline(lab)
    rec["uR"], rec["uRp"], rec["uL"], rec["k"] = (L.fmt(ud[k]) for k in ("uR", "uRp", "uL", "k"))
    uR, k = ud["uR"], ud["k"]
    # ------------------------------------------------ natural points on F_Z, F_Y
    d2, d1, d0 = ud["Delta"]
    Dl = lambda u: d2 * u * u + d1 * u + d0  # noqa: E731
    Ll = lambda u: B * C * (u - 1) - 1  # noqa: E731
    sk = L.sqrt_q(k)
    upm = [uR + sk, uR - sk] if sk is not None else []
    rec["k_is_square"] = sk is not None
    rec["u_pm"] = [L.fmt(v) for v in upm]
    rec["u_pm_squares"] = [L.is_sq(v) for v in upm]
    nat = {}
    for nm, Ec, fz, c3 in (("F_Z", cv["F_Z"], lambda u: u * Dl(u), d2),
                           ("F_Y", cv["F_Y"], None, None)):
        lst = []
        for u in [Fr(1)] + upm:
            if nm == "F_Z":
                z = L.sqrt_q(u * Dl(u))
                if z is None:
                    lst.append({"u": L.fmt(u), "on": False})
                    continue
                Pw = [pari(L.pq(c3 * u)), pari(L.pq(c3 * z))]
            else:
                # F_Y model: (z U^2)^2 = (l1 + l0 U)(d2 + d1 U + d0 U^2), U = 1/u, cubic c3' = l0 d0
                if u == 0:
                    continue
                l1, l0 = -B * C, B * C + 1
                U = 1 / u
                val = (l1 + l0 * U) * (d2 + d1 * U + d0 * U * U)
                zz = L.sqrt_q(val)
                if zz is None:
                    lst.append({"u": L.fmt(u), "on": False})
                    continue
                c3p = l0 * d0
                Pw = [pari(L.pq(c3p * U)), pari(L.pq(c3p * zz))]
            ok = bool(pari.ellisoncurve(Ec, Pw))
            o = int(pari.ellorder(Ec, Pw)) if ok else None
            lst.append({"u": L.fmt(u), "on": ok, "order": o if o else "infinite"})
        nat[nm] = lst
    rec["natural_points"] = nat
    # ------------------------------------------------ septuple curve G_T
    if uR * uR == k:
        rec["G_T"] = {"genus": 0, "note": "rho(u) = uR u/(u - uR): the u-line septuple condition is a conic"}
    else:
        qc = [uR * (uR * uR - k), Fr(0), -(uR * uR - k) - uR * uR, Fr(0), uR]   # (w^2-uR)(uR w^2-(uR^2-k))
        g = {"genus": 1}
        known = []
        for up in upm:
            s = L.sqrt_q(up)
            if s is None or s == 0:
                continue
            Z = L.sqrt_q(sum(c * s ** i for i, c in enumerate(qc)))
            if Z is None:
                continue
            for sw in (s, -s):
                for sz in ([Z, -Z] if Z != 0 else [Z]):
                    known.append((sw, sz))
        g["fixed_point_points"] = len(set(known))
        base = next(((w0, Z) for (w0, Z) in known if Z != 0), None)
        if base is None:
            g["note"] = "no base point with Z != 0 among the fixed-point points"
            rec["G_T"] = g
        else:
            ai, toq = L.quartic_weierstrass(qc, base[0], base[1])
            J = pari.ellinit([L.pq(v) for v in ai])
            rk, gens = rank(J)
            tors = pari.elltors(J)
            g["jac_rank"] = rk
            g["jac_tors"] = [int(v) for v in tors[1]]
            g["jac_tors_order"] = int(tors[0])
            g["jac_conductor"] = str(pari.ellglobalred(J)[0])
            # images of all torsion points
            pts = set(known)
            G = tors[2]
            orders = [int(v) for v in tors[1]]
            import itertools
            for idx in itertools.product(*[range(o) for o in orders]):
                P = [0]
                for gi, e in zip(G, idx):
                    P = pari.elladd(J, P, pari.ellmul(J, gi, e))
                if len(P) == 1:
                    pts.add(base)
                    continue
                r2 = toq(Fr(str(P[0])), Fr(str(P[1])))
                if r2 is not None:
                    pts.add(r2)
            g["torsion_images"] = len(pts)

            def examine(w0):
                u0 = w0 * w0
                out = {"u0": L.fmt(u0), "rho_fixed": u0 in upm}
                s = L.sqrt_q(Dl(u0))
                if s is None:
                    out["x_rational"] = False
                    return out
                kap = ud["kappa"]
                xs = sorted({(-(A * B * C * u0 - kap) + sg * s) / (2 * B * C) for sg in (1, -1)})
                out["x"] = [L.fmt(v) for v in xs]
                out["coset"] = []
                for xv in xs:
                    if xv == 0 or not E.in_coset(xv):
                        out["coset"].append(False)
                        continue
                    Pp = E.point_from_x(xv)
                    cyc = L.cycle(lab, Pp)
                    seven = list(lab) + cyc
                    out["coset"].append({"cycle": [L.fmt(v) for v in cyc],
                                         "distinct_nonzero": len(set(seven)) == 7 and 0 not in seven,
                                         "missing": L.all_pairs_missing(seven)})
                return out

            if rk and isinstance(rk[0], int) and rk[1] == 0:
                g["complete"] = (len(pts) == int(tors[0]))
                g["points"] = [examine(w0) for w0 in sorted({abs(w) for (w, _) in pts})]
                g["septuples"] = [pp for pp in g["points"] for cc in pp.get("coset", []) if isinstance(cc, dict)
                                  and cc["distinct_nonzero"] and not cc["missing"]]
            else:
                # search: small combinations of generators plus torsion
                found = []
                gens = gens if gens is not None else []
                if len(gens) >= 1:
                    rng = range(-15, 16) if len(gens) == 1 else range(-5, 6)
                    for co in itertools.product(rng, repeat=len(gens)):
                        P = [0]
                        for gi, e in zip(gens, co):
                            P = pari.elladd(J, P, pari.ellmul(J, gi, e))
                        for idx in itertools.product(*[range(o) for o in orders]):
                            Q = P
                            for gi, e in zip(G, idx):
                                Q = pari.elladd(J, Q, pari.ellmul(J, gi, e))
                            if len(Q) == 1:
                                continue
                            r2 = toq(Fr(str(Q[0])), Fr(str(Q[1])))
                            if r2 is None:
                                continue
                            ex = examine(r2[0])
                            if ex.get("x_rational") is False:
                                continue
                            found.append({"coeffs": list(co), "tors": list(idx), **ex})
                g["search"] = {"generators": len(gens), "box": [rng.start, rng.stop - 1] if gens else None,
                               "x_rational_hits": found[:50], "n_x_rational": len(found)}
                g["septuples"] = [pp for pp in found for cc in pp.get("coset", []) if isinstance(cc, dict)
                                  and cc["distinct_nonzero"] and not cc["missing"]]
            rec["G_T"] = g
    # ------------------------------------------------ coset curves
    if coset_curves:
        kap = ud["kappa"]
        p3, s1, s2 = A * B * C, A + B + C, A * B + A * C + B * C
        Npol = [B * C * B * C, B * C * kap, -B * C * B * C]  # bc*N(x), low -> high
        Gpol = [s1 * s1 - 4 * s2 - 3, -2 * (s1 + 3 * p3), p3 * p3 + 1]
        lin = {"a": [Fr(1), A], "b": [Fr(1), B], "c": [Fr(1), C]}
        roots = {"a": -1 / A, "b": -1 / B, "c": -1 / C}
        phi0 = -1 / A + (A - B) * (A - C) / (A * B * C)
        r_, s_, t_ = L.sqrt_q(A * B + 1), L.sqrt_q(A * C + 1), L.sqrt_q(B * C + 1)
        dpm = [s1 + 2 * p3 + 2 * r_ * s_ * t_, s1 + 2 * p3 - 2 * r_ * s_ * t_]
        cc = {}
        for base, bp, nat in (("N", Npol, [Fr(0), phi0]), ("G", Gpol, dpm)):
            for sub in ("a", "b", "c", "ab", "ac", "bc"):
                q = bp
                for ch in sub:
                    q = polymul(q, lin[ch])
                root = roots[sub[0]] if len(sub) == 2 else None
                try:
                    Ec, xmap = curve_with_map(pari, q, root)
                except Exception as e:  # noqa: BLE001
                    cc[base + "_" + sub] = {"err": str(e)[:80]}
                    continue
                rk, _ = rank(Ec, 90)
                # natural points
                nats = []
                for xv in nat:
                    qv = sum(c * xv ** i for i, c in enumerate(q))
                    Wv = L.sqrt_q(qv)
                    if Wv is None:
                        nats.append({"x": L.fmt(xv), "on_curve": False})
                        continue
                    # Weierstrass abscissa: cubic X = c3 x ; quartic X = c3'/(x - r)
                    if root is None:
                        c3 = q[3]
                        Xw, Yw = c3 * xv, c3 * Wv
                    else:
                        if xv == root:
                            nats.append({"x": L.fmt(xv), "on_curve": True, "order": "2-torsion"})
                            continue
                        # recompute the cubic of curve_with_map
                        import sympy as sp
                        X = sp.Symbol("X")
                        qe = sum(sp.Rational(c.numerator, c.denominator) * X ** i for i, c in enumerate(q))
                        sh = sp.Poly(sp.expand(qe.subs(X, X + sp.Rational(root.numerator, root.denominator))), X).all_coeffs()[::-1]
                        c3p = Fr(int(sp.numer(sh[1])), int(sp.denom(sh[1])))
                        xi = 1 / (xv - root)
                        Xw, Yw = c3p * xi, c3p * Wv * xi * xi
                    Pw = [pari(L.pq(Xw)), pari(L.pq(Yw))]
                    ok = bool(pari.ellisoncurve(Ec, Pw))
                    o = int(pari.ellorder(Ec, Pw)) if ok else None
                    nats.append({"x": L.fmt(xv), "on_curve": ok, "order": o if o else "infinite"})
                cc[base + "_" + sub] = {"rank": rk, "tors": [int(v) for v in pari.elltors(Ec)[1]], "natural_points": nats}
        rec["coset_curves"] = cc
    return rec


def main():
    coset = "--no-coset-curves" not in sys.argv
    hmax = None
    if "--max-height" in sys.argv:
        hmax = int(sys.argv[sys.argv.index("--max-height") + 1])
    pari = L.pari()
    done = set()
    if os.path.exists(OUT):
        for line in open(OUT):
            done.add(tuple(json.loads(line)["key"]))
    for kind, lab, src, key in triples_to_do():
        skey = tuple(L.fmt(v) for v in key)
        if skey in done:
            continue
        if hmax and max(L.height(v) for v in key) > hmax:
            continue
        t0 = time.time()
        rec = analyse(kind, lab, src, key, pari, coset_curves=coset)
        rec["seconds"] = round(time.time() - t0, 1)
        with open(OUT, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        g = rec["G_T"]
        print(src, kind, rec["labelled"], "E_T", rec["rank_E_T"], "F_Y", rec["rank_F_Y"], "F_Z", rec["rank_F_Z"],
              "G_T", g.get("genus"), g.get("jac_rank"), "sept:", len(g.get("septuples", [])) if "septuples" in g else "-",
              "(%.0fs)" % rec["seconds"], flush=True)


if __name__ == "__main__":
    main()
