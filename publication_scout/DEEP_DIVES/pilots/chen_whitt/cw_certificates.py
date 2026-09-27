"""Curate exact counterexamples to display (1) of Chen & Whitt (2022) (Theorems 1 and 3 of Chen & Whitt 2021a,
withdrawn to conjectures by the 2022 correction), one per (pair, direction), smallest n first, simplest law first.

Pairs/directions (see cw_stationarity.py):
  UF: at (F0, Gu), vary F  -> E[W_n(F, Gu)^k] > E[W_n(F0, Gu)^k]: violates (a)-upper (with G = Gu) and (c)-upper
  UG: at (F0, Gu), vary G  -> E[W_n(F0, G)^k] > E[W_n(F0, Gu)^k]: violates (b)-upper (with F = F0) and (c)-upper
  LF: at (Fu, G0), vary F  -> E[W_n(F, G0)^k] < E[W_n(Fu, G0)^k]: violates (a)-lower (with G = G0) and (c)-lower
  LG: at (Fu, G0), vary G  -> E[W_n(Fu, G)^k] < E[W_n(Fu, G0)^k]: violates (b)-lower (with F = Fu) and (c)-lower
For each candidate configuration the violating law is Q (the <= 3-point LP solution) itself if that already violates,
else the mixture (1 - gamma) * extremal + gamma * Q for the largest gamma in {1/2, 1/5, 1/20, 1/100} that violates.
All values exact (Fractions). Output: certificates/cw_counterexamples.json.
Usage: python3 cw_certificates.py"""
import json, os, time
from fractions import Fraction as Fr
import numpy as np
from cw_lattice import F0, Fu, exact_moment
from cw_stationarity import to_vec, moments_and_gradients, lp_best, exact_law_on_support, mix, lattice_q

GAMMAS = (Fr(1), Fr(1, 2), Fr(1, 5), Fr(1, 20), Fr(1, 100))


def size(D):
    return sum(len(str(x.numerator)) + len(str(x.denominator)) + len(str(p.numerator)) + len(str(p.denominator))
               for x, p in D.items())


def candidates():
    for ca2 in (Fr(1, 4), Fr(1, 2), Fr(1), Fr(2), Fr(4)):
        for cs2 in (Fr(1, 4), Fr(1, 2), Fr(1), Fr(2), Fr(4)):
            for rho in (Fr(1, 4), Fr(1, 2), Fr(3, 4), Fr(9, 10)):
                for dA, dS in ((1, 1), (3, 3), (1, 4), (4, 1)):
                    yield ca2, cs2, rho, 1 + ca2 + dA, 1 + cs2 + dS


def try_config(tag, ca2, cs2, rho, Ma, Ms, n, k):
    upper = tag[0] == "U"; vary = tag[1]
    Fd = F0(ca2) if upper else Fu(ca2, Ma)
    Gd = {rho * x: p for x, p in (Fu(cs2, Ms) if upper else F0(cs2)).items()}
    q = lattice_q([Ma, rho * Ms] + list(Fd) + list(Gd))
    if q is None or q * (Ma + rho * Ms) > 900:
        return None
    A = int(Ma * q); B = int(rho * Ms * q)
    f = to_vec(Fd, q, A + 1); g = to_vec(Gd, q, B + 1)
    E, phi, psi = moments_and_gradients(f, g, n, k, q)
    sense = 1 if upper else -1
    if vary == "F":
        grad, mean, second, D, ex_mean, ex_second = phi, 1.0, 1 + float(ca2), Fd, Fr(1), 1 + ca2
    else:
        grad, mean, second, D, ex_mean, ex_second = psi, float(rho), float(rho) ** 2 * (1 + float(cs2)), Gd, rho, rho * rho * (1 + cs2)
    cur = float(sum(float(p) * grad[int(x * q)] for x, p in D.items()))
    best, sup = lp_best(grad, q, mean, second, sense=sense)
    if best is None or sense * (best - cur) <= 1e-9 * abs(cur) + 1e-12:
        return None
    Q = exact_law_on_support(sorted(sup), q, ex_mean, ex_second)
    if Q is None:
        return None
    base = exact_moment(Fd, Gd, n, k)
    for gam in GAMMAS:
        L = mix(D, Q, gam) if gam != 1 else Q
        L = {x: p for x, p in L.items() if p != 0}
        val = exact_moment(L, Gd, n, k) if vary == "F" else exact_moment(Fd, L, n, k)
        if sense * (val - base) > 0:
            return dict(tag=tag, n=n, k=k, ca2=ca2, cs2=cs2, rho=rho, Ma=Ma, Ms=Ms, gamma=gam,
                        F=(L if vary == "F" else Fd), G=(Gd if vary == "F" else L),
                        F_ext=Fd, G_ext=Gd, E_violating=val, E_extremal=base)
    return None


def fr(x):
    return f"{x.numerator}/{x.denominator}" if x.denominator != 1 else str(x.numerator)


def check_class(rec):
    """the violating pair must lie in the classes of display (1)"""
    F, G = rec["F"], rec["G"]
    ok = sum(F.values()) == 1 and sum(p * x for x, p in F.items()) == 1 and \
        sum(p * x * x for x, p in F.items()) == 1 + rec["ca2"] and min(F) >= 0 and max(F) <= rec["Ma"]
    rho = rec["rho"]
    ok &= sum(G.values()) == 1 and sum(p * x for x, p in G.items()) == rho and \
        sum(p * x * x for x, p in G.items()) == rho * rho * (1 + rec["cs2"]) and min(G) >= 0 and max(G) <= rho * rec["Ms"]
    ok &= all(p > 0 for p in list(F.values()) + list(G.values()))
    return ok


if __name__ == "__main__":
    t0 = time.time(); out = []
    for tag in ("UF", "UG", "LF", "LG"):
        found = None
        for n in (2, 3, 4):
            for k in (2, 3):
                cands = []
                for ca2, cs2, rho, Ma, Ms in candidates():
                    r = try_config(tag, ca2, cs2, rho, Ma, Ms, n, k)
                    if r and check_class(r):
                        cands.append(r)
                if cands:
                    best = min(cands, key=lambda r: (r["gamma"] != 1, size(r["F"]) + size(r["G"])))
                    rel = (best["E_violating"] - best["E_extremal"]) / best["E_extremal"]
                    print(f"{tag} n={n} k={k}: {len(cands)} exact violations; simplest: ca2={best['ca2']} cs2={best['cs2']} "
                          f"rho={best['rho']} Ma={best['Ma']} Ms={best['Ms']} gamma={best['gamma']} "
                          f"E_viol={float(best['E_violating']):.8f} E_ext={float(best['E_extremal']):.8f} rel {float(rel):+.3e}",
                          flush=True)
                    out.append({key: (fr(v) if isinstance(v, Fr) else v) for key, v in best.items()
                                if key not in ("F", "G", "F_ext", "G_ext")} |
                               {name: {fr(x): fr(p) for x, p in sorted(best[name].items())}
                                for name in ("F", "G", "F_ext", "G_ext")})
    os.makedirs("certificates", exist_ok=True)
    json.dump(out, open("certificates/cw_counterexamples.json", "w"), indent=1)
    print(f"wrote {len(out)} certificates, {time.time() - t0:.0f}s")
