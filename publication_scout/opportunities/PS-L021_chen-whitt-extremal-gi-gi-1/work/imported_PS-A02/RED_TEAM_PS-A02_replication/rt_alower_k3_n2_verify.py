"""Three-method exact verification of the n = 2 and n = 4, k = 3 counterexamples to (a)-lower found by
rt_alower_k3_search.py (seeds 6 and 1).
Run: python3 rt_alower_k3_n2_verify.py > rt_alower_k3_n2_verify.log"""
from fractions import Fraction as Q
from rt_laws import law, check_class, Fu, fmt
from rt_transient import EWk
ca2, Ma, rho = Q(1), Q(9, 4), Q(9, 10)
F = law({Q(1, 10): Q(25, 129), Q(1, 4): Q(5, 12), Q(9, 4): Q(67, 172)})
G = law({Q(1, 4): Q(1379, 1613), Q(16, 5): Q(13, 1613), Q(19, 4): Q(117, 1613), Q(49, 10): Q(104, 1613)})
print("F =", fmt(F), "class P(1,1,[0,9/4]):", check_class(F, Q(1), ca2, Q(0), Ma))
print("F_u =", fmt(Fu(ca2, Ma)))
m1 = sum(p * x for x, p in G.items()); m2 = sum(p * x * x for x, p in G.items())
print("G =", fmt(G), "sum", sum(G.values()), "mean", m1, "scv", m2 / m1 ** 2 - 1, "support max", max(G))
a = EWk(F, G, 2, 3, check=True); b = EWk(Fu(ca2, Ma), G, 2, 3, check=True)
print("n=2 k=3 (three exact methods agree): E[W_2(F,G)^3] =", a, "=", float(a))
print("                                     E[W_2(F_u,G)^3] =", b, "=", float(b))
print("violation of (a)-lower (E(F) < E(F_u)):", a < b, " rel diff %.3e" % float((a - b) / b))
for k in (1, 2):
    print("  side info k=%d: E(F)-E(F_u) = %.4e" % (k, float(EWk(F, G, 2, k) - EWk(Fu(ca2, Ma), G, 2, k))))

print("-" * 80)
ca2, Ma = Q(1, 4), Q(3, 2)
F = law({Q(1, 4): Q(1, 25), Q(1, 2): Q(2, 5), Q(3, 4): Q(1, 15), Q(3, 2): Q(37, 75)})
G = law({Q(3, 4): Q(43, 46), Q(11, 4): Q(21, 460), Q(15, 4): Q(9, 460)})
print("n=4 example: F =", fmt(F), "class P(1,1/4,[0,3/2]):", check_class(F, Q(1), ca2, Q(0), Ma), " F_u =", fmt(Fu(ca2, Ma)))
print("G =", fmt(G), "mean", sum(p * x for x, p in G.items()))
for n in (2, 3, 4):
    a = EWk(F, G, n, 3, check=True); b = EWk(Fu(ca2, Ma), G, n, 3, check=True)
    print("n=%d k=3 (three exact methods agree): E[W(F,G)^3]=%s (%.12f)  E[W(F_u,G)^3]=%s (%.12f)  F below F_u: %s" % (n, a, float(a), b, float(b), a < b))
