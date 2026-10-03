"""Red-team cross-check of EVERY unique steady-state certificate of the project with the root-free method
(rt_steady_monotone.bounds), plus exact class-membership checks and a re-derivation of the extremal laws from the
recorded parameters.  Project JSON files are only read.

For each unique record (violating pair, extremal pair, k, sense):
  * the violating law is in its class (exact moments, support in [0, Ma] or [0, rho*Ms], positive masses);
  * F_ext, G_ext equal F_0/F_u/G_0/G_u rebuilt from (ca2, Ma, rho, cs2, Ms) by rt_laws (independent code);
  * root-free enclosures of E[W^k] for both pairs; the recorded Arb value must lie inside; the ordering must be
    certified by the enclosures alone.
N is chosen per record so that the tail bound is below 1e-3 of the recorded gap.
Run: python3 rt_crosscheck_certs.py > rt_crosscheck_certs.log
"""
import json
import math
import sys
import time
from fractions import Fraction as Q
from flint import arb

from rt_laws import law, check_class, F0, Fu, G0, Gu
from rt_steady_monotone import bounds, find_gamma_theta, phi_arb, A
from rt_transient import increment_law

SRC = "/home/user/Agentic_maths/publication_scout/DEEP_DIVES/pilots/chen_whitt/certificates"


def parse_law(d):
    return law({Q(x): Q(p) for x, p in d.items()})


def ball(s):
    return arb(s)


def choose_N(F, G, k, target):
    X = increment_law(F, G)
    gamma, theta = find_gamma_theta(X)
    ph = float(phi_arb(X, theta).mid())
    C = (k / (math.e * float(theta))) ** k * float(gamma) / float(gamma - theta)
    N = int(math.ceil(math.log(target / C) / math.log(ph))) + 1
    return max(N, 50)


def records():
    """unique (F, G, Fe, Ge, k, sense, params, recorded values)"""
    out = {}
    for fn in ("cw_steady_upperG0.json", "cw_steady_targeted.json"):
        for r in json.load(open("%s/%s" % (SRC, fn))):
            Lw = r["law"]
            F = Lw if r["dir"] == "F" else r["F_ext"]
            G = Lw if r["dir"] == "G" else r["G_ext"]
            key = (json.dumps(F, sort_keys=True), json.dumps(G, sort_keys=True), json.dumps(r["F_ext"], sort_keys=True),
                   json.dumps(r["G_ext"], sort_keys=True), r["k"])
            par = dict(pair=r["pair"], dir=r["dir"], ca2=Q(r["ca2"]), cs2=Q(r["cs2"]), rho=Q(r["rho"]), Ma=Q(r["Ma"]),
                       Ms=Q(r["Ms"]))
            if key not in out:
                out[key] = dict(F=parse_law(F), G=parse_law(G), Fe=parse_law(r["F_ext"]), Ge=parse_law(r["G_ext"]),
                                k=r["k"], sense=1 if r["pair"].startswith("upper") else -1, params=[par],
                                vio=r["steady_violating"], ext=r["steady_extremal"], src=fn)
            else:
                out[key]["params"].append(par)
    fin = {(r["tag"], r["n"], r["k"]): r for r in json.load(open("%s/cw_counterexamples.json" % SRC))}
    for c in json.load(open("%s/cw_steady_check.json" % SRC)):
        r = fin[(c["tag"], c["n"], c["k"])]
        key = (json.dumps(r["F"], sort_keys=True), json.dumps(r["G"], sort_keys=True), json.dumps(r["F_ext"], sort_keys=True),
               json.dumps(r["G_ext"], sort_keys=True), r["k"])
        par = dict(pair=r["tag"] + "-persist" if c["persists"] else r["tag"] + "-NOT-persist", dir=r["tag"][1],
                   ca2=Q(r["ca2"]), cs2=Q(r["cs2"]), rho=Q(r["rho"]), Ma=Q(r["Ma"]), Ms=Q(r["Ms"]))
        if key not in out:
            out[key] = dict(F=parse_law(r["F"]), G=parse_law(r["G"]), Fe=parse_law(r["F_ext"]), Ge=parse_law(r["G_ext"]),
                            k=r["k"], sense=1 if r["tag"][0] == "U" else -1, params=[par], vio=c["steady_violating"],
                            ext=c["steady_extremal"], src="cw_steady_check.json", persists=c["persists"])
        else:
            out[key]["params"].append(par)
    return list(out.values())


def extremal_ok(rec):
    """F_ext, G_ext rebuilt from parameters; the violating laws in their classes (for EVERY duplicate's params)."""
    msgs = []
    ok = True
    for p in rec["params"]:
        upper = p["pair"].startswith("upper") or p["pair"][0] == "U"
        if p["pair"].startswith("upperG0"):
            Fe, Ge = F0(p["ca2"]), G0(p["rho"], p["cs2"])
        elif upper:
            Fe, Ge = F0(p["ca2"]), Gu(p["rho"], p["cs2"], p["Ms"])
        else:
            Fe, Ge = Fu(p["ca2"], p["Ma"]), G0(p["rho"], p["cs2"])
        if Fe != rec["Fe"] or Ge != rec["Ge"]:
            ok = False; msgs.append("extremal law mismatch for params %s" % p)
        okF, mF = check_class(rec["F"], Q(1), p["ca2"], Q(0), p["Ma"])
        okG, mG = check_class(rec["G"], p["rho"], p["cs2"], Q(0), p["rho"] * p["Ms"])
        if not (okF and okG):
            ok = False; msgs.append("class failure %s %s for params %s" % (mF, mG, p))
    return ok, msgs


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    recs = records()
    print("unique steady-state records: %d" % len(recs))
    n_ok = n_cert = n_inside = n_rev = 0
    n_np = sum(1 for r in recs if r.get("persists") is False)
    for i, rec in enumerate(recs):
        t0 = time.time()
        k, sense = rec["k"], rec["sense"]
        eo, msgs = extremal_ok(rec)
        vio_b, ext_b = ball(rec["vio"]), ball(rec["ext"])
        gap = abs(float(vio_b.mid()) - float(ext_b.mid()))
        target = max(1e-3 * gap, 1e-14)
        Nv = choose_N(rec["F"], rec["G"], k, target)
        Ne = choose_N(rec["Fe"], rec["Ge"], k, target)
        N = max(Nv, Ne)
        if only == "light" and N > 6000:
            print("[%2d] skipped (N=%d)" % (i, N)); continue
        lo_v, up_v, iv = bounds(rec["F"], rec["G"], N, 160, 10 ** 7, k, verbose=False)
        lo_e, up_e, ie = bounds(rec["Fe"], rec["Ge"], N, 160, 10 ** 7, k, verbose=False)
        inside_v = bool(vio_b.lower() >= lo_v.lower()) and bool(vio_b.upper() <= up_v.upper())
        inside_e = bool(ext_b.lower() >= lo_e.lower()) and bool(ext_b.upper() <= up_e.upper())
        if sense == 1:
            cert = bool(lo_v.lower() > up_e.upper())
            rev = bool(up_v.upper() < lo_e.lower())
        else:
            cert = bool(up_v.upper() < lo_e.lower())
            rev = bool(lo_v.lower() > up_e.upper())
        notpersist = rec.get("persists") is False
        if notpersist:
            # the project claims the finite-n violation does NOT persist: the reverse ordering must be certified
            n_rev += rev
        else:
            n_cert += cert
        n_ok += eo; n_inside += inside_v and inside_e
        p = rec["params"][0]
        print("[%2d] %-18s k=%d ca2=%s cs2=%s rho=%s Ma=%s Ms=%s (dups %d) N=%d  class+extremal %s %s" % (
            i, p["pair"] + "-" + p["dir"], k, p["ca2"], p["cs2"], p["rho"], p["Ma"], p["Ms"], len(rec["params"]), N,
            eo, "; ".join(msgs)))
        print("     violating: recorded %s  root-free [%s, %s] inside=%s" % (rec["vio"], lo_v.lower().str(16, radius=False),
              up_v.upper().str(16, radius=False), inside_v))
        print("     extremal : recorded %s  root-free [%s, %s] inside=%s" % (rec["ext"], lo_e.lower().str(16, radius=False),
              up_e.upper().str(16, radius=False), inside_e))
        if notpersist:
            print("     [finite-n certificate that the project says does NOT persist] reverse ordering certified: %s"
                  "   (%.1fs)" % (rev, time.time() - t0), flush=True)
        else:
            print("     violation ordering certified by root-free enclosures (sense %+d): %s   (%.1fs)" % (
                sense, cert, time.time() - t0), flush=True)
    print("SUMMARY: records %d (%d steady-state violation certificates, %d finite-n certificates the project says do"
          " not persist); class+extremal OK %d; recorded values inside root-free enclosures %d; violation orderings"
          " certified independently %d of %d; non-persistence (reverse ordering) certified %d of %d"
          % (len(recs), len(recs) - n_np, n_np, n_ok, n_inside, n_cert, len(recs) - n_np, n_rev, n_np))


if __name__ == "__main__":
    main()
