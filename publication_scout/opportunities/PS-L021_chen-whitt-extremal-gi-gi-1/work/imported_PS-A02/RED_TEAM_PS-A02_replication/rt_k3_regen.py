"""k = 3 steady-state claims that exist only as log lines (cw_steady_upper.txt, cw_steady_lower.txt): regenerate
the exact laws with the project's own deterministic procedure (large-n gradient -> LP -> exact law on the LP
support -> mixture with the logged gamma), then certify the ordering with the root-free method and check class
membership independently.  Project modules are imported read-only.
Run: PYTHONDONTWRITEBYTECODE=1 python3 rt_k3_regen.py > rt_k3_regen.log
"""
import sys
import math
from fractions import Fraction as Fr

sys.path.insert(0, "/home/user/Agentic_maths/publication_scout/DEEP_DIVES/pilots/chen_whitt")
from cw_lattice import F0 as pF0, Fu as pFu
from cw_stationarity import to_vec, moments_and_gradients, lp_best, exact_law_on_support, mix, lattice_q
from rt_laws import law, check_class, F0, Fu, G0, Gu, fmt
from rt_steady_monotone import bounds, find_gamma_theta, phi_arb
from rt_transient import increment_law

CONFIGS = [  # (pair, dir, k, ca2, cs2, rho, Ma, Ms, gamma_logged, logged violating, logged extremal)
    ("upper", "F", 3, Fr(1, 2), Fr(1), Fr(3, 4), Fr(5, 2), Fr(3), Fr(1, 20), "58.95394495", "58.94540784"),
    ("upper", "G", 3, Fr(1, 2), Fr(1), Fr(3, 4), Fr(5, 2), Fr(3), Fr(1, 20), "58.94915372", "58.94540784"),
    ("lower", "G", 3, Fr(2), Fr(1, 4), Fr(1, 2), Fr(4), Fr(9, 4), Fr(1), "5.021789621", "5.144079936"),
]


def choose_N(F, G, k, target):
    X = increment_law(F, G)
    gamma, theta = find_gamma_theta(X)
    ph = float(phi_arb(X, theta).mid())
    C = (k / (math.e * float(theta))) ** k * float(gamma) / float(gamma - theta)
    return int(math.ceil(math.log(target / C) / math.log(ph))) + 1


for pair, which, k, ca2, cs2, rho, Ma, Ms, gam, lv, le in CONFIGS:
    upper = pair == "upper"
    Fd = pF0(ca2) if upper else pFu(ca2, Ma)
    Gd = {rho * x: p for x, p in (pFu(cs2, Ms) if upper else pF0(cs2)).items()}
    q = lattice_q([Ma, rho * Ms] + list(Fd) + list(Gd), cap=48)
    A_ = int(Ma * q); B_ = int(rho * Ms * q)
    E, phi, psi = moments_and_gradients(to_vec(Fd, q, A_ + 1), to_vec(Gd, q, B_ + 1), 150, k, q)
    sense = 1 if upper else -1
    grad, D = (phi, Fd) if which == "F" else (psi, Gd)
    mean, second = (1.0, 1 + float(ca2)) if which == "F" else (float(rho), float(rho) ** 2 * (1 + float(cs2)))
    best, sup = lp_best(grad, q, mean, second, sense=sense)
    Qd = exact_law_on_support(sorted(sup), q, Fr(1) if which == "F" else rho,
                              (1 + ca2) if which == "F" else rho * rho * (1 + cs2))
    L = Qd if gam == 1 else mix(D, Qd, gam)
    L = law({x: p for x, p in L.items() if p != 0})
    F = L if which == "F" else law(Fd)
    G = L if which == "G" else law(Gd)
    Fe, Ge = law(Fd), law(Gd)
    # independent re-derivation of the extremal laws and class checks
    Fe2 = F0(ca2) if upper else Fu(ca2, Ma)
    Ge2 = Gu(rho, cs2, Ms) if upper else G0(rho, cs2)
    cF = check_class(F, Fr(1), ca2, Fr(0), Ma)
    cG = check_class(G, rho, cs2, Fr(0), rho * Ms)
    print("=" * 110)
    print("%s dir=%s k=%d ca2=%s cs2=%s rho=%s Ma=%s Ms=%s gamma=%s" % (pair, which, k, ca2, cs2, rho, Ma, Ms, gam))
    print("  regenerated law: %s" % fmt(L))
    print("  extremal laws match independent definitions: %s ; F in class %s ; G in class %s" % (
        Fe == Fe2 and Ge == Ge2, cF, cG))
    target = 1e-3 * abs(float(lv) - float(le))
    N = max(choose_N(F, G, k, target), choose_N(Fe, Ge, k, target))
    lo_v, up_v, _ = bounds(F, G, N, 160, 10 ** 7, k, verbose=False)
    lo_e, up_e, _ = bounds(Fe, Ge, N, 160, 10 ** 7, k, verbose=False)
    cert = bool(lo_v.lower() > up_e.upper()) if upper else bool(up_v.upper() < lo_e.lower())
    print("  root-free: violating [%s, %s] (log %s) ; extremal [%s, %s] (log %s) ; N=%d" % (
        lo_v.lower().str(12, radius=False), up_v.upper().str(12, radius=False), lv,
        lo_e.lower().str(12, radius=False), up_e.upper().str(12, radius=False), le, N))
    print("  k=3 steady-state violation certified independently: %s" % cert, flush=True)
