"""Red-team replication for PS-A02: the four n = 2, k = 2 counterexample claims (exact).

Written from the task statement only (before reading project code).  For each claim:
  * every law is checked to lie in its class (exact moments, support bounds, positive probabilities);
  * the two-point laws F_0, F_u, G_0, G_u are rebuilt from their definitions;
  * E[W_2^2] is computed by three independent exact methods (rt_transient.EWk asserts they agree);
  * the claimed rational values are compared with ==.
Run: python3 rt_n2_claims.py > rt_n2_claims.log
"""
from fractions import Fraction as Q
from rt_laws import law, check_class, F0, Fu, G0, Gu, fmt, moment
from rt_transient import EWk

CLAIMS = [
    dict(name="(a)-upper & (c)-upper", ca2=Q(1), Ma=Q(3), rho=Q(1, 2), cs2=Q(2), Ms=Q(4),
         F=law({0: Q(32, 65), Q(5, 3): Q(1, 5), Q(13, 6): Q(4, 13)}), G="Gu",
         lhs=("F", "G"), rhs=("F0", "G"), sense=">",
         lhs_val=Q(3333766, 4601025), rhs_val=Q(1399, 1936)),
    dict(name="(b)-lower & (c)-lower", ca2=Q(4), Ma=Q(8), rho=Q(3, 4), cs2=Q(1, 2), Ms=Q(9, 2),
         F="Fu", G=law({Q(3, 7): Q(49, 67), Q(13, 8): Q(18, 67)}),
         lhs=("F", "G"), rhs=("F", "G0"), sense="<",
         lhs_val=Q(38691, 44944), rhs_val=Q(38891, 44944)),
    dict(name="(b)-upper", ca2=Q(11, 4), Ma=Q(9, 2), rho=Q(2, 3), cs2=Q(3), Ms=Q(25, 4),
         F="Fu", G=law({0: Q(171, 245), Q(5, 3): Q(34, 145), Q(49, 12): Q(96, 1421)}),
         lhs=("F", "G"), rhs=("F", "Gu"), sense=">",
         lhs_val=Q(1696610893, 648270000), rhs_val=Q(8861923919, 3443342400)),
    dict(name="(a)-lower", ca2=Q(1, 4), Ma=Q(3, 2), rho=Q(11, 12), cs2=Q(7, 4), Ms=Q(4),
         F=law({Q(1, 4): Q(8, 35), Q(5, 6): Q(9, 28), Q(3, 2): Q(9, 20)}),
         G=law({0: Q(967, 1968), 1: Q(473, 1392), Q(41, 12): Q(803, 4756)}),
         lhs=("F", "G"), rhs=("Fu", "G"), sense="<",
         lhs_val=Q(114355546597303, 51073102725120), rhs_val=Q(116740858267, 52115410944)),
]


def run():
    all_ok = True
    for c in CLAIMS:
        ca2, Ma, rho, cs2, Ms = c["ca2"], c["Ma"], c["rho"], c["cs2"], c["Ms"]
        laws = {"F0": F0(ca2), "Fu": Fu(ca2, Ma), "G0": G0(rho, cs2), "Gu": Gu(rho, cs2, Ms)}
        laws["F"] = laws[c["F"]] if isinstance(c["F"], str) else c["F"]
        laws["G"] = laws[c["G"]] if isinstance(c["G"], str) else c["G"]
        print("=" * 100)
        print("claim %s: ca2=%s Ma=%s rho=%s cs2=%s Ms=%s" % (c["name"], ca2, Ma, rho, cs2, Ms))
        # class membership
        for nm in ("F0", "Fu", "F"):
            ok, msg = check_class(laws[nm], Q(1), ca2, Q(0), Ma)
            print("  %-3s = %-60s in P(1,%s,[0,%s]): %s %s" % (nm, fmt(laws[nm]), ca2, Ma, ok, msg))
            all_ok &= ok
        for nm in ("G0", "Gu", "G"):
            ok, msg = check_class(laws[nm], rho, cs2, Q(0), rho * Ms)
            print("  %-3s = %-60s in P(%s,%s,[0,%s]): %s %s" % (nm, fmt(laws[nm]), rho, cs2, rho * Ms, ok, msg))
            all_ok &= ok
        # extra non-degeneracy facts: ca2 <= Ma - 1 needed for F_u's lower atom >= 0
        print("  feasibility: ca2 <= Ma-1: %s ; cs2 <= Ms-1: %s ; rho<1: %s"
              % (ca2 <= Ma - 1, cs2 <= Ms - 1, rho < 1))
        lhsF, lhsG = laws[c["lhs"][0]], laws[c["lhs"][1]]
        rhsF, rhsG = laws[c["rhs"][0]], laws[c["rhs"][1]]
        L = EWk(lhsF, lhsG, 2, 2)
        R = EWk(rhsF, rhsG, 2, 2)
        print("  E[W_2(%s,%s)^2] = %s  (%.12f)   claimed %s  match=%s"
              % (c["lhs"][0], c["lhs"][1], L, float(L), c["lhs_val"], L == c["lhs_val"]))
        print("  E[W_2(%s,%s)^2] = %s  (%.12f)   claimed %s  match=%s"
              % (c["rhs"][0], c["rhs"][1], R, float(R), c["rhs_val"], R == c["rhs_val"]))
        viol = (L > R) if c["sense"] == ">" else (L < R)
        print("  claimed sense LHS %s RHS holds strictly: %s ; difference L-R = %s (%.6e, rel %.3e)"
              % (c["sense"], viol, L - R, float(L - R), float((L - R) / R)))
        all_ok &= viol and L == c["lhs_val"] and R == c["rhs_val"]
        # the inequality also for k = 1 (sanity: must be EQUAL? no -- E[W_2] depends on more than 2 moments)
        L1, R1 = EWk(lhsF, lhsG, 2, 1), EWk(rhsF, rhsG, 2, 1)
        L3, R3 = EWk(lhsF, lhsG, 2, 3), EWk(rhsF, rhsG, 2, 3)
        print("  side info: k=1: L-R = %.6e ; k=3: L-R = %.6e" % (float(L1 - R1), float(L3 - R3)))
    print("=" * 100)
    print("ALL n=2 CLAIMS REPLICATED:", all_ok)


if __name__ == "__main__":
    run()
