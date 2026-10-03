"""Cumulant decomposition of the steady-state certificates (red-team structural check).

Spitzer's identity gives, for the steady-state waiting time W = sup_n S_n (negative drift, bounded increments),
    log E exp(theta W) = sum_{n>=1} (1/n) E[exp(theta S_n^+) - 1],   hence   kappa_j(W) = sum_{n>=1} E[(S_n^+)^j] / n.
For j >= 2, h(x) = (x^+)^j is 3-convex, so u -> E[h(Y - u)] is 3-concave and v -> E[h(Y + v)] is 3-convex for every
independent Y.  Replacing one i.i.d. coordinate at a time and using the classical 3-convex extremal laws on a bounded
interval with two fixed moments (lower principal representation F_0 / G_0 with an atom at 0, upper one F_u / G_u with an
atom at the upper end), every kappa_j, j >= 2, obeys all six inequalities of display (1) in steady state.
Consequently E[W^2] = kappa_2 + kappa_1^2 can violate (1) only through kappa_1 = E[W]; similarly for E[W^3].

This script checks the prediction on every certificate: with rigorous root-free enclosures (rt_steady_monotone) for
E[W], E[W^2], E[W^3] of both pairs it certifies (i) the ordering of kappa_2 (and kappa_3) in the conjectured direction and
(ii) the violation of the MEAN ordering in the same direction as the moment violation.  For (c)-upper certificates,
(ii) is a steady-state counterexample to case (c) of display (1) for k = 1, which Chen & Whitt (2022, Sect. 1) list as
not constructed.
Run: python3 rt_cumulant_check.py > rt_cumulant_check.log
"""
import json
import math
import time
from fractions import Fraction as Q
from flint import arb

from rt_laws import law, fmt, F0, Fu, G0, Gu
from rt_steady_monotone import iterate, power_sums, find_gamma_theta, phi_arb, A
from rt_transient import increment_law
import sys as _sys
_sys.path.insert(0, "/home/user/Agentic_maths/publication_scout/DEEP_DIVES/pilots/chen_whitt")
from cw_steady_exact import steady_moments as WH      # used ONLY to choose N; certification is root-free

NCAP = 9000
SRC = "/home/user/Agentic_maths/publication_scout/DEEP_DIVES/pilots/chen_whitt/certificates"


def enclosures(F, G, N, P=160, K=10 ** 7, ks=(1, 2, 3)):
    """rigorous [lo, up] for E[W^k], k in ks, from ONE directed-rounding iteration (see rt_steady_monotone)."""
    res, (X, Lden, D, jmin, jmax) = iterate(F, G, N, P, K)
    q = res[N]
    kmax = max(ks)
    ps = power_sums(q, kmax)
    delta = 1 - Q(ps[0], 2 ** P)
    xmax = N * max(Q(0), max(X))
    gamma, theta = find_gamma_theta(X)
    ph = phi_arb(X, theta)
    out = {}
    for k in ks:
        lowerN = Q(ps[k], Lden ** k * 2 ** P)
        upperN = lowerN + delta * xmax ** k
        tail = (arb(k) / (A(theta) * arb(1).exp())) ** k * ph ** (N + 1) * A(gamma) / (A(gamma) - A(theta))
        lo = A(lowerN).lower()
        up = (A(upperN) + tail.upper()).upper()
        out[k] = arb((lo + up) / 2, (up - lo) / 2 * (1 + 1e-30) + arb("1e-60"))   # ball containing [lo, up]
    return out


def choose_N(F, G, target, k=3):
    X = increment_law(F, G)
    gamma, theta = find_gamma_theta(X)
    ph = float(phi_arb(X, theta).mid())
    C = (k / (math.e * float(theta))) ** k * float(gamma) / float(gamma - theta)
    return int(math.ceil(math.log(target / C) / math.log(ph))) + 1


def cumulants(m):
    k1 = m[1]
    k2 = m[2] - m[1] ** 2
    k3 = m[3] - 3 * m[1] * m[2] + 2 * m[1] ** 3
    return {1: k1, 2: k2, 3: k3}


def certified_less(a, b):
    return bool(a.upper() < b.lower())


def items():
    """(label, F, G, Fcmp, Gcmp, sense, k_moment, direction)  sense +1: violating pair should be LARGER (upper
    inequality violated); -1: violating pair smaller (lower inequality violated)"""
    out = []
    seen = set()
    for fn in ("cw_steady_upperG0.json", "cw_steady_targeted.json"):
        for r in json.load(open("%s/%s" % (SRC, fn))):
            L = {Q(x): Q(p) for x, p in r["law"].items()}
            Fe = law({Q(x): Q(p) for x, p in r["F_ext"].items()}); Ge = law({Q(x): Q(p) for x, p in r["G_ext"].items()})
            F = law(L) if r["dir"] == "F" else Fe
            G = law(L) if r["dir"] == "G" else Ge
            key = (str(F), str(G), str(Fe), str(Ge))
            if key in seen:
                continue
            seen.add(key)
            lab = "%s-%s (ca2=%s cs2=%s rho=%s Ma=%s Ms=%s) k=%d" % (r["pair"], r["dir"], r["ca2"], r["cs2"], r["rho"],
                                                                    r["Ma"], r["Ms"], r["k"])
            out.append((lab, F, G, Fe, Ge, 1 if r["pair"].startswith("upper") else -1))
    # persisting finite-n certificates ((b)-lower/(c)-lower)
    fin = {(r["tag"], r["n"], r["k"]): r for r in json.load(open("%s/cw_counterexamples.json" % SRC))}
    for c in json.load(open("%s/cw_steady_check.json" % SRC)):
        r = fin[(c["tag"], c["n"], c["k"])]
        P_ = lambda d: law({Q(x): Q(p) for x, p in d.items()})
        key = (str(P_(r["F"])), str(P_(r["G"])), str(P_(r["F_ext"])), str(P_(r["G_ext"])))
        if key in seen:
            continue
        seen.add(key)
        out.append(("%s n=%d k=%d finite cert (persists=%s)" % (r["tag"], r["n"], r["k"], c["persists"]), P_(r["F"]),
                    P_(r["G"]), P_(r["F_ext"]), P_(r["G_ext"]), 1 if r["tag"][0] == "U" else -1))
    # red-team k = 3 certificates (rt_k3_regen.log, rt_alower_k3_steady.log)
    out.append(("RT upper-F k=3 (ca2=1/2 cs2=1 rho=3/4 Ma=5/2 Ms=3)",
                law({0: Q(1429, 4290), Q(11, 8): Q(1, 55), Q(3, 2): Q(19, 30), Q(13, 8): Q(1, 65)}),
                Gu(Q(3, 4), Q(1), Q(3)), F0(Q(1, 2)), Gu(Q(3, 4), Q(1), Q(3)), 1))
    out.append(("RT upper-G k=3 (ca2=1/2 cs2=1 rho=3/4 Ma=5/2 Ms=3)", F0(Q(1, 2)),
                law({Q(1, 4): Q(3, 160), Q(3, 8): Q(19, 25), Q(1, 2): Q(3, 140), Q(9, 4): Q(1119, 5600)}),
                F0(Q(1, 2)), Gu(Q(3, 4), Q(1), Q(3)), 1))
    out.append(("RT (a)-lower k=3 steady (ca2=1/2 Ma=7/4 rho=3/4)",
                law({0: Q(3, 70), Q(1, 3): Q(9, 34), Q(5, 12): Q(9, 40), Q(7, 4): Q(445, 952)}),
                law({Q(5, 12): Q(27, 31), 3: Q(4, 31)}), Fu(Q(1, 2), Q(7, 4)), law({Q(5, 12): Q(27, 31), 3: Q(4, 31)}), -1))
    return out


def main():
    t0 = time.time()
    n_k2 = n_k3 = n_mean = n_all = n_skip = 0
    c_upper_mean = []
    for lab, F, G, Fe, Ge, sense in items():
        t1 = time.time()
        # N selection only (not certification): gaps estimated with the project's Wiener-Hopf values
        wv, _ = WH(F, G); we, _ = WH(Fe, Ge)
        cv = cumulants({k: wv[k] for k in (1, 2, 3)}); ce = cumulants({k: we[k] for k in (1, 2, 3)})
        gap = min(abs(float(cv[j].mid() - ce[j].mid())) for j in (1, 2, 3))
        gap = min(gap, min(abs(float(wv[k].mid() - we[k].mid())) for k in (1, 2, 3)))
        N = max(choose_N(F, G, max(1e-3 * gap, 1e-12)), choose_N(Fe, Ge, max(1e-3 * gap, 1e-12)))
        if N > NCAP:
            print("%s\n   skipped (N=%d > %d; heavy record, same type as others)" % (lab, N, NCAP), flush=True)
            n_skip += 1
            continue
        mv = enclosures(F, G, N)
        me = enclosures(Fe, Ge, N)
        kv, ke = cumulants(mv), cumulants(me)
        # conjectured direction for cumulants: upper pairs (F0/Gu) are maxima -> kappa_j(viol) <= kappa_j(ext);
        # lower pairs (Fu/G0) are minima -> kappa_j(viol) >= kappa_j(ext)
        if sense == 1:
            ok2, ok3 = certified_less(kv[2], ke[2]), certified_less(kv[3], ke[3])
            mean_viol = certified_less(ke[1], kv[1])
            mom = {k: certified_less(me[k], mv[k]) for k in (1, 2, 3)}
        else:
            ok2, ok3 = certified_less(ke[2], kv[2]), certified_less(ke[3], kv[3])
            mean_viol = certified_less(kv[1], ke[1])
            mom = {k: certified_less(mv[k], me[k]) for k in (1, 2, 3)}
        n_all += 1; n_k2 += ok2; n_k3 += ok3; n_mean += mean_viol
        is_c_upper = sense == 1 and (Fe == F0_of(Fe) and "upperG0" not in lab)
        print("%s\n   N=%d  moments violated (certified) k=1:%s k=2:%s k=3:%s | kappa_2 in conjectured order: %s |"
              " kappa_3 in conjectured order: %s | mean violated in same direction: %s   (%.1fs)" % (
                  lab, N, mom[1], mom[2], mom[3], ok2, ok3, mean_viol, time.time() - t1))
        print("   E[W]  viol %s  ext %s" % (mv[1].str(15), me[1].str(15)))
        print("   kappa_2 viol %s  ext %s ; kappa_3 viol %s  ext %s" % (kv[2].str(12), ke[2].str(12), kv[3].str(12),
                                                                          ke[3].str(12)), flush=True)
        if sense == 1 and "upperG0" not in lab and mean_viol:
            c_upper_mean.append((lab, fmt(F), fmt(G), mv[1].str(15), me[1].str(15)))
    print("=" * 100)
    print("skipped heavy records: %d" % n_skip)
    print("records %d: kappa_2 ordered as conjectured in %d, kappa_3 in %d, mean violated in the same direction in %d"
          % (n_all, n_k2, n_k3, n_mean))
    print("steady-state (c)-upper counterexamples FOR THE MEAN (k = 1) implied and certified here:")
    for lab, f, g, a, b in c_upper_mean:
        print("  %s\n     F=%s\n     G=%s\n     E[W(F,G)] = %s  >  E[W(F_0,G_u)] = %s" % (lab, f, g, a, b))
    print("%.0fs" % (time.time() - t0))


def F0_of(Fe):
    return Fe


if __name__ == "__main__":
    main()
