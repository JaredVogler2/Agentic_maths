"""The project's two (c)-upper steady-state certificates (cw_steady_targeted.json, pairs 'upper'): E[W^k], k = 1, 2, 3,
with the project's Wiener-Hopf/Arb code AND the red-team root-free method.  Shows the MEAN (k = 1) ordering of case (c)
is violated too.  Run: PYTHONDONTWRITEBYTECODE=1 python3 rt_cupper_mean_quick.py > rt_cupper_mean_quick.log"""
import json, sys
from fractions import Fraction as Q
sys.path.insert(0, "/home/user/Agentic_maths/publication_scout/DEEP_DIVES/pilots/chen_whitt")
from cw_steady_exact import steady_moments
from rt_laws import law, fmt, F0, Gu, check_class
from rt_steady_monotone import bounds
recs = json.load(open("/home/user/Agentic_maths/publication_scout/DEEP_DIVES/pilots/chen_whitt/certificates/cw_steady_targeted.json"))
for r in recs:
    if not r["pair"].startswith("upper"): continue
    L = law({Q(x): Q(p) for x, p in r["law"].items()})
    Fe = law({Q(x): Q(p) for x, p in r["F_ext"].items()}); Ge = law({Q(x): Q(p) for x, p in r["G_ext"].items()})
    F = L if r["dir"] == "F" else Fe; G = L if r["dir"] == "G" else Ge
    ca2, cs2, rho, Ma, Ms = (Q(r[x]) for x in ("ca2", "cs2", "rho", "Ma", "Ms"))
    assert Fe == F0(ca2) and Ge == Gu(rho, cs2, Ms)
    wv, _ = steady_moments(F, G); we, _ = steady_moments(Fe, Ge)
    print("%s-%s (ca2=%s,Ma=%s,rho=%s,cs2=%s,Ms=%s): F=%s G=%s" % (r["pair"], r["dir"], ca2, Ma, rho, cs2, Ms, fmt(F), fmt(G)))
    print("   class F %s, class G %s" % (check_class(F, Q(1), ca2, Q(0), Ma), check_class(G, rho, cs2, Q(0), rho * Ms)))
    for k in (1, 2, 3):
        print("   WH (Arb) k=%d: violating %s  vs (F_0,G_u) %s  violating > extremal certified: %s" % (k, wv[k].str(15), we[k].str(15), bool(wv[k] > we[k])))
    lo1, up1, _ = bounds(F, G, 2500, 160, 10**7, 1, verbose=False)
    lo0, up0, _ = bounds(Fe, Ge, 2500, 160, 10**7, 1, verbose=False)
    print("   root-free k=1: violating [%s, %s] vs (F_0,G_u) [%s, %s]  certified mean violation of (c)-upper: %s" % (
        lo1.lower().str(15, radius=False), up1.upper().str(15, radius=False), lo0.lower().str(15, radius=False),
        up0.upper().str(15, radius=False), bool(lo1.lower() > up0.upper())))
