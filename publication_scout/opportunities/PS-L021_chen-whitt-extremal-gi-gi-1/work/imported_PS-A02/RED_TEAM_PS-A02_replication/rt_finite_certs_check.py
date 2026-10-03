"""Independent audit of the project's 17 finite-n certificates (cw_counterexamples.json + cw_counterexamples_n2_extra.json).

For each record (read-only): (1) the extremal/comparison laws are rebuilt from the recorded parameters with the
red-team's own definitions and compared; (2) every law is checked to lie in its class (exact moments, support,
positivity); (3) E[W_n^k] of both pairs is recomputed with three independent exact methods; (4) the set of
inequalities of display (1) that the record refutes is re-derived from scratch (not from the tag).
Run: python3 rt_finite_certs_check.py > rt_finite_certs_check.log
"""
import json
from fractions import Fraction as Q

from rt_laws import law, check_class, F0, Fu, G0, Gu, fmt
from rt_transient import EWk

SRC = "/home/user/Agentic_maths/publication_scout/DEEP_DIVES/pilots/chen_whitt/certificates"
P = lambda d: law({Q(x): Q(p) for x, p in d.items()})

recs = json.load(open(SRC + "/cw_counterexamples.json")) + json.load(open(SRC + "/cw_counterexamples_n2_extra.json"))
all_ok = True
refuted = {}
for r in recs:
    ca2, cs2, rho, Ma, Ms = (Q(r[x]) for x in ("ca2", "cs2", "rho", "Ma", "Ms"))
    n, k = r["n"], r["k"]
    F, G, Fe, Ge = P(r["F"]), P(r["G"]), P(r["F_ext"]), P(r["G_ext"])
    F_0, F_u, G_0, G_u = F0(ca2), Fu(ca2, Ma), G0(rho, cs2), Gu(rho, cs2, Ms)
    names = {id(None): None}
    nameF = {str(F_0): "F_0", str(F_u): "F_u"}.get(str(Fe), "F(other)")
    nameG = {str(G_0): "G_0", str(G_u): "G_u"}.get(str(Ge), "G(other)")
    cls = [check_class(L, Q(1), ca2, Q(0), Ma)[0] for L in (F, Fe)] + \
          [check_class(L, rho, cs2, Q(0), rho * Ms)[0] for L in (G, Ge)]
    v = EWk(F, G, n, k, check=True)
    e = EWk(Fe, Ge, n, k, check=True)
    vals_ok = v == Q(r["E_violating"]) and e == Q(r["E_extremal"])
    # which inequalities are refuted (derived from the laws, not from the tag)
    ref = []
    if G == Ge and Fe == F_0 and v > e: ref.append("(a)-upper")
    if G == Ge and Fe == F_u and v < e: ref.append("(a)-lower")
    if F == Fe and Ge == G_u and v > e: ref.append("(b)-upper")
    if F == Fe and Ge == G_0 and v < e: ref.append("(b)-lower")
    if Fe == F_0 and Ge == G_u and v > e: ref.append("(c)-upper")
    if Fe == F_u and Ge == G_0 and v < e: ref.append("(c)-lower")
    ok = all(cls) and vals_ok and len(ref) > 0
    all_ok &= ok
    for x in ref:
        refuted.setdefault((x, k), []).append(n)
    print("%-8s n=%d k=%d  (ca2,Ma,rho,cs2,Ms)=(%s,%s,%s,%s,%s)  comparison pair (%s,%s)  classes %s  exact values match %s"
          "  refutes %s  rel %+.3e" % (r["tag"], n, k, ca2, Ma, rho, cs2, Ms, nameF, nameG, all(cls), vals_ok, ref,
                                       float((v - e) / e)))
print("-" * 100)
for key in sorted(refuted):
    print("  %-10s k=%d refuted at n = %s" % (key[0], key[1], sorted(set(refuted[key]))))
print("ALL 17 FINITE CERTIFICATES PASS:", all_ok and len(recs) == 17)
