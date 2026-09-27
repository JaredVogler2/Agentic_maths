"""Steady-state (n = infinity) first-order test of the conjectured extremal pairs, with rigorous confirmation.

Screening: the transient gradient at a large n (default 150) approximates the steady-state first-order condition
(the influence of one U_i on W_n decays once the queue empties). Candidate ascent (upper pairs) or descent (lower
pairs) directions come from the moment-constrained LP (cw_stationarity.lp_best). Confirmation: the mixture
(1 - gamma) * extremal + gamma * Q is evaluated with the rigorous Wiener-Hopf steady-state method
(cw_steady_exact.steady_moments); a violation is recorded only if the Arb balls are strictly ordered.

Pairs: 'upper' = (F0, Gu) [violations refute (a)-upper with G = Gu or (b)-upper with F = F0, and (c)-upper];
       'lower' = (Fu, G0) [violations refute (a)-lower with G = G0 or (b)-lower with F = Fu, and (c)-lower];
       'upperG0' = (F0, G0) varying F only [refutes (a)-upper with G = G0].
Usage: python3 cw_steady_stationarity.py PAIR [NBIG] [K_LIST]"""
import sys, time, json
from fractions import Fraction as Fr
from cw_lattice import F0, Fu
from cw_stationarity import to_vec, moments_and_gradients, lp_best, exact_law_on_support, mix, lattice_q
from cw_steady_exact import steady_moments

GAMMAS = (Fr(1), Fr(1, 2), Fr(1, 5), Fr(1, 20))


def run(pair, nbig=150, ks=(2, 3)):
    t0 = time.time(); found = []; tested = 0
    for ca2 in (Fr(1, 4), Fr(1, 2), Fr(1), Fr(2), Fr(4)):
        for cs2 in (Fr(1, 4), Fr(1, 2), Fr(1), Fr(2), Fr(4)):
            for rho in (Fr(1, 4), Fr(1, 2), Fr(3, 4)):
                for dA, dS in ((1, 1), (3, 3), (1, 4), (4, 1)):
                    Ma = 1 + ca2 + dA; Ms = 1 + cs2 + dS
                    if pair == "upper":
                        Fd, Gd, sense, dirs = F0(ca2), {rho * x: p for x, p in Fu(cs2, Ms).items()}, 1, ("F", "G")
                    elif pair == "lower":
                        Fd, Gd, sense, dirs = Fu(ca2, Ma), {rho * x: p for x, p in F0(cs2).items()}, -1, ("F", "G")
                    else:
                        Fd, Gd, sense, dirs = F0(ca2), {rho * x: p for x, p in F0(cs2).items()}, 1, ("F",)
                    q = lattice_q([Ma, rho * Ms] + list(Fd) + list(Gd), cap=48)
                    if q is None or q * (Ma + rho * Ms) > 400:
                        continue
                    A = int(Ma * q); B = int(rho * Ms * q)
                    f = to_vec(Fd, q, A + 1); g = to_vec(Gd, q, B + 1)
                    for k in ks:
                        tested += 1
                        E, phi, psi = moments_and_gradients(f, g, nbig, k, q)
                        base = None
                        for which in dirs:
                            grad = phi if which == "F" else psi
                            D = Fd if which == "F" else Gd
                            mean = 1.0 if which == "F" else float(rho)
                            second = 1 + float(ca2) if which == "F" else float(rho) ** 2 * (1 + float(cs2))
                            cur = float(sum(float(p) * grad[int(x * q)] for x, p in D.items()))
                            best, sup = lp_best(grad, q, mean, second, sense=sense)
                            if best is None or sense * (best - cur) <= 1e-9 * abs(cur) + 1e-12:
                                continue
                            ex_mean = Fr(1) if which == "F" else rho
                            ex_second = (1 + ca2) if which == "F" else rho * rho * (1 + cs2)
                            Q = exact_law_on_support(sorted(sup), q, ex_mean, ex_second)
                            if Q is None:
                                continue
                            if base is None:
                                base = steady_moments(Fd, Gd)[0][k]
                            for gam in GAMMAS:
                                L = Q if gam == 1 else mix(D, Q, gam)
                                L = {x: p for x, p in L.items() if p != 0}
                                try:
                                    val = steady_moments(L, Gd)[0][k] if which == "F" else steady_moments(Fd, L)[0][k]
                                except AssertionError:
                                    continue
                                if (sense == 1 and val > base) or (sense == -1 and val < base):
                                    rec = dict(pair=pair, dir=which, k=k, ca2=str(ca2), cs2=str(cs2), rho=str(rho), Ma=str(Ma),
                                               Ms=str(Ms), gamma=str(gam),
                                               law={str(x): str(p) for x, p in sorted(L.items())},
                                               F_ext={str(x): str(p) for x, p in sorted(Fd.items())},
                                               G_ext={str(x): str(p) for x, p in sorted(Gd.items())},
                                               steady_violating=val.str(15), steady_extremal=base.str(15))
                                    found.append(rec)
                                    print(f"CERTIFIED n=oo violation: {pair} dir={which} k={k} ca2={ca2} cs2={cs2} rho={rho} "
                                          f"Ma={Ma} Ms={Ms} gamma={gam}: {val.mid().str(10)} vs {base.mid().str(10)}", flush=True)
                                    break
    print(f"{pair}: configurations x k tested {tested}, certified steady-state violations {len(found)}, "
          f"{time.time() - t0:.0f}s", flush=True)
    return found


if __name__ == "__main__":
    pair = sys.argv[1]
    nbig = int(sys.argv[2]) if len(sys.argv) > 2 else 150
    ks = tuple(int(x) for x in sys.argv[3].split(",")) if len(sys.argv) > 3 else (2, 3)
    found = run(pair, nbig, ks)
    json.dump(found, open(f"certificates/cw_steady_{pair}.json", "w"), indent=1)
