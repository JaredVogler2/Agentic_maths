#!/usr/bin/env python3
"""Theorem 5.3 of research/P02_ORDER4.md (septuple exclusion when rank Jac(G_T)(Q) = 0), extended with
isogeny-class bounds, for every screened order-4 triple whose Jac(G_T) was not settled by ellrank at effort 1.

Input: xt_ranks.jsonl and xt_ranks_build.jsonl (records of xt_ranks.analyse).  A record is "unsettled" when
G_T has genus 1 and the recorded Jac(G_T) bounds [r, R, found] have r < R or found < R.

For each unsettled triple:
  1. Jac(G_T) is rebuilt exactly as in xt_ranks.analyse (quartic Z^2 = (w^2 - uR)(uR w^2 - uR^2 + k), Connell's
     map at the first natural point with Z != 0), and its conductor is compared with the recorded one;
  2. ellrank (seeded, effort 1, then 2 if still open) on every curve of the isogeny class (ellisomat).  Rank is an
     isogeny invariant, and ellrank's upper bound C - T - s (2-Selmer rank C, 2-torsion rank T, s = rank of
     Sha[2]/2Sha[4] from the Cassels pairing, as documented by PARI) is unconditional on each curve, so
        upper  = min over the class of ellrank's upper bound (C, T, s recorded; C also from ell2cover),
        points = max over the class of the number of independent points ellrank returns (unconditional
                 lower bound; PARI's own lower bound may use a parity deduction and is recorded separately);
  3. upper = 0: rank Jac(G_T)(Q) = 0, and with the recorded torsion of order 8 and 8 torsion images the
     hypotheses of Theorem 5.3 hold (no 4-cycle septuple through T, at any height);
  4. points >= 1: a point of infinite order is mapped back to Jac(G_T) by the dual isogeny, and the points
     kP + t (|k| <= 15, t torsion) are sent to G_T and tested as in section 5.4 (u0 = w0^2, Delta(u0) a square,
     x in the coset, the 4-cycle, all 21 pairs).
Output: gt_isogeny.jsonl (one record per triple; resumable).  Usage (repository root):
    nice -n 5 python3 results/P02/order4_theory/gt_isogeny.py
"""
import itertools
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
OUT = os.path.join(HERE, "gt_isogeny.jsonl")
INPUTS = ("xt_ranks.jsonl", "xt_ranks_build.jsonl")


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


def jacobian(lab, pari):
    """(J, toq, known points, u-line data) for G_T of the labelled triple, as in xt_ranks.analyse."""
    A, B, C = lab
    ud = L.uline(lab)
    uR, k = ud["uR"], ud["k"]
    if uR * uR == k:
        return None
    sk = L.sqrt_q(k)
    upm = [uR + sk, uR - sk] if sk is not None else []
    qc = [uR * (uR * uR - k), Fr(0), -(uR * uR - k) - uR * uR, Fr(0), uR]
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
    base = next(((w0, Z) for (w0, Z) in known if Z != 0), None)
    if base is None:
        return None
    ai, toq = L.quartic_weierstrass(qc, base[0], base[1])
    J = pari.ellinit([L.pq(v) for v in ai])
    return J, toq, known, ud, upm, qc


def examine(lab, ud, upm, w0):
    """Section 5.4 test of a point of G_T with first coordinate w0."""
    A, B, C = lab
    E = L.Curve(*lab)
    u0 = w0 * w0
    out = {"u0": L.fmt(u0), "rho_fixed": u0 in upm}
    d2, d1, d0 = ud["Delta"]
    s = L.sqrt_q(d2 * u0 * u0 + d1 * u0 + d0)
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
        cyc = L.cycle(lab, E.point_from_x(xv))
        seven = list(lab) + cyc
        out["coset"].append({"cycle": [L.fmt(v) for v in cyc],
                             "distinct_nonzero": len(set(seven)) == 7 and 0 not in seven,
                             "missing": L.all_pairs_missing(seven)})
    return out


def rank_on(pari, E, effort, secs=300):
    """ellrank bounds.  PARI documents upper = C - T - s with C the 2-Selmer rank, T the rank of E[2](Q) and s the
    rank of Sha[2]/2Sha[4] from the 2-part of the Cassels pairing, so the upper bound is unconditional; C is also
    read off ell2cover (a basis of the everywhere locally soluble 2-covers) as a cross-check: C - T - s = upper."""
    pari.setrand(1)
    try:
        r = timed(lambda: pari.ellrank(E, effort), secs)
        out = {"lower": int(r[0]), "upper": int(r[1]), "s_sha": int(r[2]), "found": len(r[3])}
        C = len(pari.ell2cover(E))
        T = sum(1 for v in pari.elltors(E)[1] if int(v) % 2 == 0)
        out.update({"selmer2_rank_C": C, "torsion2_rank_T": T, "C_minus_T_minus_s": C - T - out["s_sha"]})
        return out, list(r[3])
    except TO:
        return {"status": "timeout"}, []
    except Exception as ex:  # noqa: BLE001
        return {"status": "error: %s" % str(ex)[:80]}, []


def analyse(rec, pari):
    lab = tuple(Fr(v) for v in rec["labelled"])
    g0 = rec["G_T"]
    out = {"key": rec["key"], "labelled": rec["labelled"], "src": rec["src"], "kind": rec["kind"],
           "recorded": {k: g0.get(k) for k in ("jac_rank", "jac_tors", "jac_tors_order", "torsion_images",
                                                "jac_conductor")}}
    jb = jacobian(lab, pari)
    if jb is None:
        out["status"] = "no Jacobian model"
        return out
    J, toq, known, ud, upm, qc = jb
    cond = str(pari.ellglobalred(J)[0])
    out["conductor_matches"] = cond == g0.get("jac_conductor")
    if not out["conductor_matches"]:
        raise AssertionError("rebuilt Jac(G_T) differs from the recorded one: %s" % rec["key"])
    # ellisomat(J): entries [E_i, f_i, g_i] with f_i: J -> E_i and g_i: E_i -> J on J's own model (for i = 0,
    # E_0 = [-c4/48, -c6/864] and f_0, g_0 are the coordinate changes); checked below on every mapped point
    iso = pari.ellisomat(J)
    curves = [pari.ellinit(entry[0]) for entry in iso[0]]
    duals = [entry[2] for entry in iso[0]]
    out["class_size"] = len(curves)
    per = []
    best_pts, best_i = [], None
    for effort in (1, 2):
        per = []
        for i, Ei in enumerate(curves):
            info, pts = rank_on(pari, Ei, effort)
            info["effort"] = effort
            per.append(info)
            if len(pts) > len(best_pts):
                best_pts, best_i = pts, i
        ups = [p["upper"] for p in per if "upper" in p]
        if ups and (min(ups) == 0 or len(best_pts) == min(ups)):
            break
    ups = [p["upper"] for p in per if "upper" in p]
    los = [p["lower"] for p in per if "lower" in p]
    out["per_curve"] = per
    out["upper"] = min(ups) if ups else None
    out["pari_lower"] = max(los) if los else None
    out["points_lower"] = len(best_pts)
    out["rank_settled"] = out["upper"] is not None and out["upper"] == out["points_lower"]
    tors_ok = g0.get("jac_tors_order") == 8 and g0.get("torsion_images") == 8
    out["theorem_5_3"] = bool(out["upper"] == 0 and tors_ok)
    if out["theorem_5_3"]:
        out["statement"] = ("rank Jac(G_T)(Q) = 0 (2-descent bound 0 on an isogenous curve); Jac(G_T)(Q)_tors has "
                            "order 8 and its images are the 8 natural points: no 4-cycle septuple through T")
    if best_pts:
        # a point of infinite order on Jac(G_T): the dual isogeny of E_i -> J
        P = pari.ellisogenyapply(duals[best_i], best_pts[0])
        if not pari.ellisoncurve(J, P) or int(pari.ellorder(J, P)) != 0:
            raise AssertionError("mapped point is not a point of infinite order on Jac(G_T)")
        tors = pari.elltors(J)
        G, orders = tors[2], [int(v) for v in tors[1]]
        found = []
        for kk in range(-15, 16):
            Pk = pari.ellmul(J, P, kk)
            for idx in itertools.product(*[range(o) for o in orders]):
                Q = Pk
                for gi, e in zip(G, idx):
                    Q = pari.elladd(J, Q, pari.ellmul(J, gi, e))
                if len(Q) == 1:
                    continue
                r2 = toq(Fr(str(Q[0])), Fr(str(Q[1])))
                if r2 is None:
                    continue
                ex = examine(lab, ud, upm, r2[0])
                if ex.get("x_rational") is False:
                    continue
                found.append({"k": kk, "tors": list(idx), **ex})
        out["search"] = {"box": [-15, 15], "x_rational_hits": found[:50], "n_x_rational": len(found),
                         "non_torsion_x_rational": [f for f in found if f["k"] != 0][:20]}
        out["septuples"] = [f for f in found for cc in f.get("coset", []) if isinstance(cc, dict)
                            and cc["distinct_nonzero"] and not cc["missing"]]
    out["status"] = "done"
    return out


def selmer_of_settled(pari):
    """(C, T, s) of ellrank on Jac(G_T) itself for every record settled at rank 0 by xt_ranks.analyse (the
    Theorem 5.3 exclusions of section 5.3), written to gt_selmer_rank0.jsonl: C - T = 0 means a pure 2-Selmer bound,
    s > 0 means the bound also uses the Cassels pairing."""
    out_path = os.path.join(HERE, "gt_selmer_rank0.jsonl")
    rows = []
    for f in INPUTS:
        path = os.path.join(HERE, f)
        if not os.path.exists(path):
            continue
        for line in open(path):
            rec = json.loads(line)
            g = rec.get("G_T") or {}
            if g.get("genus") != 1 or g.get("jac_rank") != [0, 0, 0]:
                continue
            lab = tuple(Fr(v) for v in rec["labelled"])
            J = jacobian(lab, pari)[0]
            if str(pari.ellglobalred(J)[0]) != g.get("jac_conductor"):
                raise AssertionError("rebuilt Jac(G_T) differs from the recorded one: %s" % rec["key"])
            info, _ = rank_on(pari, J, 1)
            rows.append({"key": rec["key"], "src": rec["src"], "labelled": rec["labelled"], "J": info,
                         "complete": g.get("complete"), "torsion_images": g.get("torsion_images")})
            print(rec["src"], info, flush=True)
    with open(out_path, "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")


def analytic_check(pari, max_conductor=10 ** 13, secs=600):
    """Independent cross-check of the rank-0 exclusions: ellanalyticrank on the minimal model of Jac(G_T) when the
    conductor is at most max_conductor.  L(J, 1) != 0 implies rank 0 (Gross-Zagier-Kolyvagin), but PARI's value is a
    floating-point evaluation, not a certified one; recorded as a consistency check only (gt_analytic.jsonl)."""
    rows = []
    for f in ("gt_selmer_rank0.jsonl", "gt_isogeny.jsonl"):
        path = os.path.join(HERE, f)
        if not os.path.exists(path):
            continue
        for line in open(path):
            rec = json.loads(line)
            if f == "gt_isogeny.jsonl" and not rec.get("theorem_5_3"):
                continue
            lab = tuple(Fr(v) for v in rec["labelled"])
            Jm = pari.ellminimalmodel(jacobian(lab, pari)[0])
            N = int(pari.ellglobalred(Jm)[0])
            row = {"key": rec["key"], "src": rec["src"], "conductor": str(N)}
            if N > max_conductor:
                row["status"] = "skipped (conductor > %d)" % max_conductor
            else:
                t0 = time.time()
                try:
                    ar = timed(lambda: pari.ellanalyticrank(Jm), secs)
                    row.update({"status": "ok", "analytic_rank": int(ar[0]), "L_value": str(ar[1])[:20],
                                "seconds": round(time.time() - t0, 1)})
                except TO:
                    row["status"] = "timeout"
                except Exception as ex:  # noqa: BLE001
                    row["status"] = "error: %s" % str(ex)[:60]
            rows.append(row)
            print(row, flush=True)
    with open(os.path.join(HERE, "gt_analytic.jsonl"), "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")


def main():
    pari = L.pari()
    if "--selmer-settled" in sys.argv:
        selmer_of_settled(pari)
        return
    if "--analytic" in sys.argv:
        analytic_check(pari)
        return
    done = set()
    if os.path.exists(OUT):
        done = {tuple(json.loads(line)["key"]) for line in open(OUT)}
    for f in INPUTS:
        path = os.path.join(HERE, f)
        if not os.path.exists(path):
            continue
        for line in open(path):
            rec = json.loads(line)
            g = rec.get("G_T") or {}
            jr = g.get("jac_rank")
            if g.get("genus") != 1 or not isinstance(jr, list) or len(jr) != 3 or not isinstance(jr[0], int):
                continue
            if jr[0] == jr[1] == jr[2]:
                continue                                  # settled at effort 1
            if tuple(rec["key"]) in done:
                continue
            t0 = time.time()
            res = analyse(rec, pari)
            res["seconds"] = round(time.time() - t0, 1)
            with open(OUT, "a") as fh:
                fh.write(json.dumps(res) + "\n")
            done.add(tuple(rec["key"]))
            print(rec["src"], rec["labelled"], "recorded", jr, "class", res.get("class_size"), "upper", res.get("upper"),
                  "points", res.get("points_lower"), "T5.3" if res.get("theorem_5_3") else "",
                  "x-rational non-torsion:", len((res.get("search") or {}).get("non_torsion_x_rational", [])),
                  "(%.0fs)" % res["seconds"], flush=True)


if __name__ == "__main__":
    main()
