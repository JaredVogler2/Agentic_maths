"""Red-team replication for PS-A02: the two n = infinity, k = 2 claims named in the red-team brief,
certified with the monotone directed-rounding iteration + Kingman/Chernoff tail bound (rt_steady_monotone.py).
No Wiener-Hopf roots are used.
Run: python3 rt_steady_claims.py [N_b] [N_a] > rt_steady_claims.log
"""
import sys
from fractions import Fraction as Q
from rt_laws import law, check_class, F0, Fu, G0, Gu, fmt
from rt_steady_monotone import bounds, selftest


def compare(name, small, large, claimed_small, claimed_large, N, P, K, k=2):
    """Certify E[W^k](small) < E[W^k](large)."""
    print("-" * 100)
    print(name)
    lo_s, up_s, info_s = bounds(*small, N, P, K, k, tag="[smaller]")
    lo_l, up_l, info_l = bounds(*large, N, P, K, k, tag="[larger ]")
    certified = bool(up_s.upper() < lo_l.lower())
    gap = lo_l.lower() - up_s.upper()
    print("  claimed values: smaller ~ %s, larger ~ %s" % (claimed_small, claimed_large))
    print("  claimed values inside enclosures: smaller %s, larger %s" % (
        bool(lo_s.lower() <= claimed_small + 5e-6 and claimed_small - 5e-6 <= up_s.upper()),
        bool(lo_l.lower() <= claimed_large + 5e-6 and claimed_large - 5e-6 <= up_l.upper())))
    print("  CERTIFIED  E[W^%d](smaller) <= %s  <  %s <= E[W^%d](larger): %s   (certified gap %s)"
          % (k, up_s.upper().str(15, radius=False), lo_l.lower().str(15, radius=False), k, certified,
             gap.str(6, radius=False)))
    return certified


def main():
    Nb = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    Na = int(sys.argv[2]) if len(sys.argv) > 2 else 800
    print("self-test of the method:")
    assert selftest()
    ok = True
    # ---- (b)-lower at n = infinity ------------------------------------------------------------------
    ca2, Ma, rho, cs2, Ms = Q(4), Q(8), Q(3, 4), Q(1, 2), Q(9, 2)
    F = Fu(ca2, Ma)
    Gx = law({Q(3, 7): Q(49, 67), Q(13, 8): Q(18, 67)})
    Gz = G0(rho, cs2)
    print("=" * 100)
    print("(b)-lower, n = infinity: ca2=4 Ma=8 rho=3/4 cs2=1/2 (Ms=9/2 as in the n=2 claim; the claim at n=inf"
          " needs G in P(3/4,1/2,[0,rho*Ms]) for some Ms >= 13/6)")
    for nm, Lw, args in (("F=F_u", F, (Q(1), ca2, 0, Ma)), ("G", Gx, (rho, cs2, 0, rho * Ms)),
                         ("G_0", Gz, (rho, cs2, 0, rho * Ms))):
        print("  %-6s %-45s class check %s" % (nm, fmt(Lw), check_class(Lw, *args)))
    assert F == law({Q(3, 7): Q(49, 53), 8: Q(4, 53)}) and Gz == law({0: Q(1, 3), Q(9, 8): Q(2, 3)})
    ok &= compare("E[W^2](F_u, G) < E[W^2](F_u, G_0)", (F, Gx), (F, Gz), 74.72784, 76.92076, Nb, 160, 56 * 1400)
    # ---- (a)-upper at n = infinity ------------------------------------------------------------------
    ca2, cs2, rho, Ma, Ms = Q(1, 4), Q(1, 4), Q(3, 4), Q(9, 4), Q(9, 4)
    Fx = law({0: Q(1994, 9975), Q(19, 16): Q(2, 95), Q(5, 4): Q(19, 25), Q(21, 16): Q(2, 105)})
    Fz = F0(ca2)
    Gz = G0(rho, cs2)
    print("=" * 100)
    print("(a)-upper, n = infinity: ca2=cs2=1/4 rho=3/4 Ma=Ms=9/4")
    for nm, Lw, args in (("F", Fx, (Q(1), ca2, 0, Ma)), ("F_0", Fz, (Q(1), ca2, 0, Ma)),
                         ("G_0", Gz, (rho, cs2, 0, rho * Ms))):
        print("  %-6s %-60s class check %s" % (nm, fmt(Lw), check_class(Lw, *args)))
    assert Fz == law({0: Q(1, 5), Q(5, 4): Q(4, 5)}) and Gz == law({0: Q(1, 5), Q(15, 16): Q(4, 5)})
    ok &= compare("E[W^2](F_0, G_0) < E[W^2](F, G_0)", (Fz, Gz), (Fx, Gz), 0.943768449, 0.943861930, Na, 200,
                  16 * 400)
    print("=" * 100)
    print("BOTH STEADY-STATE CLAIMS CERTIFIED:", ok)


if __name__ == "__main__":
    main()
