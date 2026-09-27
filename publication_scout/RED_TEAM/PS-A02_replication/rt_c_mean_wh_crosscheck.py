"""Wiener-Hopf/Arb (project code) cross-check of three case-(c) MEAN violations at n = infinity that the root-free
cumulant check found: the headline n=2 (c)-upper laws, the n=2 LG laws ((c)-lower) and the lower-F certificate.
Run: PYTHONDONTWRITEBYTECODE=1 python3 rt_c_mean_wh_crosscheck.py > rt_c_mean_wh_crosscheck.log"""
import json, sys
from fractions import Fraction as Q
sys.path.insert(0, "/home/user/Agentic_maths/publication_scout/DEEP_DIVES/pilots/chen_whitt")
from cw_steady_exact import steady_moments
from rt_laws import law, F0, Fu, G0, Gu, fmt
tg = json.load(open("/home/user/Agentic_maths/publication_scout/DEEP_DIVES/pilots/chen_whitt/certificates/cw_steady_targeted.json"))
lowerF = [r for r in tg if r["pair"] == "lower"][0]
cases = [
    ("UF n=2 pair at n=inf, (c)-upper mean: (ca2,Ma,rho,cs2,Ms)=(1,3,1/2,2,4)", law({0: Q(32, 65), Q(5, 3): Q(1, 5), Q(13, 6): Q(4, 13)}),
     Gu(Q(1, 2), Q(2), Q(4)), F0(Q(1)), Gu(Q(1, 2), Q(2), Q(4)), 1),
    ("LG n=2 pair at n=inf, (c)-lower mean: (4,8,3/4,1/2,9/2)", Fu(Q(4), Q(8)), law({Q(3, 7): Q(49, 67), Q(13, 8): Q(18, 67)}),
     Fu(Q(4), Q(8)), G0(Q(3, 4), Q(1, 2)), -1),
    ("lower-F (a)/(c)-lower mean: (1/4,9/4,3/4,2,4)", law({Q(x): Q(p) for x, p in lowerF["law"].items()}), G0(Q(3, 4), Q(2)),
     Fu(Q(1, 4), Q(9, 4)), G0(Q(3, 4), Q(2)), -1),
]
for name, F, G, Fe, Ge, sense in cases:
    a, _ = steady_moments(F, G); b, _ = steady_moments(Fe, Ge)
    ok = bool(a[1] > b[1]) if sense == 1 else bool(a[1] < b[1])
    print("%s\n   F=%s G=%s\n   WH E[W]: pair %s vs extremal %s -> mean ordering of (c) violated (certified): %s" % (name, fmt(F), fmt(G), a[1].str(14), b[1].str(14), ok))
