"""Re-derive specific steady-state certificates (exact law + Arb-certified moments) for given configurations, using the
same procedure as cw_steady_stationarity.py (large-n gradient -> LP -> mixture -> rigorous steady state).
Usage: python3 cw_steady_targeted.py  (configurations listed below; output certificates/cw_steady_targeted.json)"""
import json
from fractions import Fraction as Fr
from cw_lattice import F0, Fu
from cw_stationarity import to_vec, moments_and_gradients, lp_best, exact_law_on_support, mix, lattice_q
from cw_steady_exact import steady_moments
CONFIGS = [  # (pair, dir, k, ca2, cs2, rho, Ma, Ms) taken from cw_steady_upper.txt / cw_steady_lower.txt
    ("upper", "F", 2, Fr(1, 4), Fr(4), Fr(3, 4), Fr(9, 4), Fr(6)),     # (a)-upper with G = Gu, (c)-upper
    ("upper", "G", 2, Fr(1, 2), Fr(1), Fr(3, 4), Fr(5, 2), Fr(3)),     # (b)-upper with F = F0, (c)-upper
    ("lower", "F", 2, Fr(1, 4), Fr(2), Fr(3, 4), Fr(9, 4), Fr(4)),     # (a)-lower with G = G0, (c)-lower
]
out = []
for pair, which, k, ca2, cs2, rho, Ma, Ms in CONFIGS:
    upper = pair == "upper"
    Fd = F0(ca2) if upper else Fu(ca2, Ma)
    Gd = {rho * x: p for x, p in (Fu(cs2, Ms) if upper else F0(cs2)).items()}
    q = lattice_q([Ma, rho * Ms] + list(Fd) + list(Gd), cap=48)
    A = int(Ma * q); B = int(rho * Ms * q)
    E, phi, psi = moments_and_gradients(to_vec(Fd, q, A + 1), to_vec(Gd, q, B + 1), 150, k, q)
    sense = 1 if upper else -1
    grad, D = (phi, Fd) if which == "F" else (psi, Gd)
    mean, second = (1.0, 1 + float(ca2)) if which == "F" else (float(rho), float(rho) ** 2 * (1 + float(cs2)))
    best, sup = lp_best(grad, q, mean, second, sense=sense)
    Q = exact_law_on_support(sorted(sup), q, Fr(1) if which == "F" else rho, (1 + ca2) if which == "F" else rho * rho * (1 + cs2))
    base = steady_moments(Fd, Gd)[0][k]
    for gam in (Fr(1), Fr(1, 2), Fr(1, 5), Fr(1, 20)):
        L = Q if gam == 1 else mix(D, Q, gam)
        L = {x: p for x, p in L.items() if p != 0}
        val = steady_moments(L, Gd)[0][k] if which == "F" else steady_moments(Fd, L)[0][k]
        if (upper and val > base) or (not upper and val < base):
            rec = dict(pair=pair, dir=which, k=k, ca2=str(ca2), cs2=str(cs2), rho=str(rho), Ma=str(Ma), Ms=str(Ms), gamma=str(gam),
                       law={str(x): str(p) for x, p in sorted(L.items())},
                       F_ext={str(x): str(p) for x, p in sorted(Fd.items())}, G_ext={str(x): str(p) for x, p in sorted(Gd.items())},
                       steady_violating=val.str(15), steady_extremal=base.str(15))
            out.append(rec)
            print(pair, which, k, "gamma", gam, val.str(12), "vs", base.str(12)); break
    else:
        print(pair, which, k, "NOT REPRODUCED")
json.dump(out, open("certificates/cw_steady_targeted.json", "w"), indent=1)
