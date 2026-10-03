"""Independent checker for SSP gap certificates (PS-L034). Shares no code with work/.
Checks from the definitions, in exact rational arithmetic:
 (P) primal: every listed pattern a satisfies l.a >= L, x >= 0, sum_j x_j a_j <= b, sum x = zLP   => z_LP >= zLP
 (D) dual: y >= 0, b.y = zLP, and y.a >= 1 for every packing pattern a (depth-first enumeration of all
     patterns that become covering only at their last used item, a superset of the minimal packing patterns;
     y >= 0 makes non-minimal patterns dominated)                                                          => z_LP <= zLP
 (I) IP lower bound: listed bins each have l.a >= L and total usage <= b, count = zIP
 (U) IP upper bound: CP-SAT (1 worker) proves that zIP+1 bins cannot all be covered (status INFEASIBLE)
Prints the number of objects checked. Exit code 0 only if all pass.
usage: python3 check_certificate.py cert.json [more.json ...]
"""
import sys, json, itertools, math
from fractions import Fraction as F


def check(cert):
    L = int(cert["L"]); l = [int(v) for v in cert["l"]]; b = [int(v) for v in cert["b"]]; m = len(l)
    assert m == len(b) and m > 0 and all(v > 0 for v in l) and all(v > 0 for v in b) and L > 0
    zLP = F(cert["zLP"]); zIP = int(cert["zIP"]); gap = F(cert["gap"])
    assert gap == zLP - zIP, "gap != zLP - zIP"
    # (P)
    use = [F(0)] * m; tot = F(0); npat = 0
    for e in cert["lp_primal"]:
        a = [int(v) for v in e["pattern"]]; x = F(e["x"])
        assert len(a) == m and all(v >= 0 for v in a), "bad pattern"
        assert sum(ai * li for ai, li in zip(a, l)) >= L, "primal pattern is not a packing pattern"
        assert x >= 0, "negative x"
        for i in range(m): use[i] += a[i] * x
        tot += x; npat += 1
    assert npat > 0, "empty primal"
    assert all(use[i] <= b[i] for i in range(m)), "primal violates availability"
    assert tot == zLP, "primal value != zLP"
    # (D)
    y = [F(v) for v in cert["lp_dual"]]
    assert len(y) == m and all(v >= 0 for v in y), "dual negative/size"
    assert sum(bi * yi for bi, yi in zip(b, y)) == zLP, "dual value != zLP"
    # depth-first enumeration in input order; stop extending once l.a >= L. Every minimal packing pattern is
    # visited (its prefix sums stay < L until its last used item), every visited leaf is a packing pattern.
    nd = 0; minval = None
    stack = [(0, 0, F(0))]
    while stack:
        k, s, v = stack.pop()
        if s >= L:
            nd += 1
            if minval is None or v < minval: minval = v
            assert v >= 1, "dual infeasible at a packing pattern"
            continue
        if k == m:
            continue
        for c in range(0, -(-(L - s) // l[k]) + 1):
            stack.append((k + 1, s + c * l[k], v + c * y[k]))
    assert nd > 0
    # (I)
    use = [0] * m; nb = 0
    for a in cert["ip_solution"]:
        a = [int(v) for v in a]
        assert sum(ai * li for ai, li in zip(a, l)) >= L, "IP bin not covered"
        for i in range(m): use[i] += a[i]
        nb += 1
    assert all(use[i] <= b[i] for i in range(m)), "IP solution over-uses items"
    assert nb == zIP, "IP solution count != zIP"
    # (U)
    from ortools.sat.python import cp_model
    K = zIP + 1
    md = cp_model.CpModel()
    c = [[md.NewIntVar(0, b[i], f"c{k}_{i}") for i in range(m)] for k in range(K)]
    for i in range(m): md.Add(sum(c[k][i] for k in range(K)) <= b[i])
    for k in range(K): md.Add(sum(l[i] * c[k][i] for i in range(m)) >= L)
    for k in range(K - 1):  # symmetry breaking: bins lexicographically by first item count (valid: bins interchangeable)
        md.Add(c[k][0] >= c[k + 1][0])
    s = cp_model.CpSolver(); s.parameters.num_workers = 1; s.parameters.max_time_in_seconds = 1200
    st = s.Solve(md)
    assert st == cp_model.INFEASIBLE, f"CP-SAT did not prove infeasibility of {K} bins (status {s.StatusName(st)})"
    return {"dual_patterns_checked": nd, "min_dual_pattern_value": str(minval), "primal_columns": npat,
            "ip_bins": nb, "cpsat_status_for_zIP_plus_1": "INFEASIBLE"}


if __name__ == "__main__":
    files = sys.argv[1:]; assert files, "no certificates given"
    ok = 0
    for fn in files:
        info = check(json.load(open(fn)))
        print("PASS", fn, json.dumps(info)); ok += 1
    print(f"certificates checked: {ok}")
