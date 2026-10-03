"""Hypothesis-robustness attack: what if Theorems 1 and 3 of Chen & Whitt (2021a) (unread) used ONE support bound for
both laws?  Two readings are tested:
  R1 (same scaled bound):   M_a = M_s = M, i.e. F on [0, M] and G on [0, rho*M]   (G_u has its top atom at rho*M);
  R2 (same absolute bound): F and G both on [0, M], i.e. rho*M_s = M_a = M       (G_u has its top atom at M).
For each of the six inequalities (k = 2) the script looks for an EXACT counterexample whose laws satisfy the
reading, at n = 2, 3, 4: first-order LP at the relevant extremal law (project gradient routine, float, screening
only), exact confirmation with the red-team's Fraction code, exact class checks.  The 'arbitrary' partner law
((a): G, (b): F) is either the other extremal law or a random law that respects the common bound.
Run: PYTHONDONTWRITEBYTECODE=1 python3 rt_common_M.py > rt_common_M.log
"""
import random
import sys
import time
from fractions import Fraction as Q

sys.path.insert(0, "/home/user/Agentic_maths/publication_scout/DEEP_DIVES/pilots/chen_whitt")
from cw_stationarity import to_vec, moments_and_gradients, lp_best, exact_law_on_support, lattice_q
from rt_laws import law, check_class, F0, Fu, G0, Gu, fmt
from rt_transient import EWk_iter
from rt_alower_k3_search import mix


def rand_law_moments(rng, mean, scv, hi, q):
    """random 3-point law with the given mean and scv on the lattice (1/q)Z within [0, hi]"""
    second = mean * mean * (1 + scv)
    grid = [Q(i, q) for i in range(0, int(hi * q) + 1)]
    for _ in range(400):
        xs = sorted(rng.sample(grid, 3))
        x1, x2, x3 = xs
        A_ = [[1, 1, 1], [x1, x2, x3], [x1 * x1, x2 * x2, x3 * x3]]
        det = lambda m: (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
                         + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
        D0 = det(A_)
        if D0 == 0:
            continue
        ps = []
        for j in range(3):
            mj = [row[:] for row in A_]
            for i, b in enumerate([Q(1), mean, second]):
                mj[i][j] = b
            ps.append(Q(det(mj)) / D0)
        if min(ps) > 0:
            return law(dict(zip(xs, ps)))
    return None


def attempt(ineq, reading, ca2, cs2, rho, M, n, rng):
    """returns a certificate dict or None"""
    Ma = M
    Ms = M if reading == "R1" else M / rho
    top = rho * Ms                                    # upper support limit for G
    F_0, F_u, G_0, G_u = F0(ca2), Fu(ca2, Ma), G0(rho, cs2), Gu(rho, cs2, Ms)
    # the law that is held fixed ("partner") and the extremal law we perturb
    if ineq == "a-upper":   base_F, base_G, vary, sense = F_0, None, "F", 1
    elif ineq == "a-lower": base_F, base_G, vary, sense = F_u, None, "F", -1
    elif ineq == "b-upper": base_F, base_G, vary, sense = None, G_u, "G", 1
    elif ineq == "b-lower": base_F, base_G, vary, sense = None, G_0, "G", -1
    elif ineq == "c-upper": base_F, base_G, vary, sense = F_0, G_u, rng.choice("FG"), 1
    else:                   base_F, base_G, vary, sense = F_u, G_0, rng.choice("FG"), -1
    if base_G is None:
        base_G = rng.choice([G_0, G_u, None])
        if base_G is None:
            qq = rng.choice([4, 6, 8])
            base_G = rand_law_moments(rng, rho, cs2, top, qq)
            if base_G is None:
                return None
    if base_F is None:
        base_F = rng.choice([F_0, F_u, None])
        if base_F is None:
            qq = rng.choice([4, 6, 8])
            base_F = rand_law_moments(rng, Q(1), ca2, Ma, qq)
            if base_F is None:
                return None
    q = lattice_q([Ma, top] + list(base_F) + list(base_G), cap=48)
    if q is None or q * (Ma + top) > 500:
        return None
    A_, B_ = int(Ma * q), int(top * q)
    E, phi, psi = moments_and_gradients(to_vec(base_F, q, A_ + 1), to_vec(base_G, q, B_ + 1), n, 2, q)
    if vary == "F":
        grad, D, mean, second = phi, base_F, Q(1), 1 + ca2
    else:
        grad, D, mean, second = psi, base_G, rho, rho * rho * (1 + cs2)
    cur = float(sum(float(p) * grad[int(x * q)] for x, p in D.items()))
    best, sup = lp_best(grad, q, float(mean), float(second), sense=sense)
    if best is None or sense * (best - cur) <= 1e-10 * abs(cur) + 1e-13:
        return None
    Qd = exact_law_on_support(sorted(sup), q, mean, second)
    if Qd is None:
        return None
    base = EWk_iter(base_F, base_G, n, 2)
    for gam in (Q(1), Q(1, 2), Q(1, 5), Q(1, 20), Q(1, 100)):
        L = law(Qd if gam == 1 else mix(D, Qd, gam))
        F, G = (L, base_G) if vary == "F" else (base_F, L)
        val = EWk_iter(F, G, n, 2)
        if sense * (val - base) > 0:
            okF = check_class(F, Q(1), ca2, Q(0), Ma)[0] and check_class(base_F, Q(1), ca2, Q(0), Ma)[0]
            okG = check_class(G, rho, cs2, Q(0), top)[0] and check_class(base_G, rho, cs2, Q(0), top)[0]
            # which inequality does the pair refute?  (the comparison pair is (base_F, base_G))
            return dict(ineq=ineq, reading=reading, n=n, ca2=ca2, cs2=cs2, rho=rho, Ma=Ma, Ms=Ms, top=top,
                        F=F, G=G, Fcmp=base_F, Gcmp=base_G, val=val, base=base, classes=okF and okG, vary=vary)
    return None


def refutes(c):
    """re-derive, from scratch, which of the six inequalities the certificate refutes under its reading."""
    ca2, cs2, rho, Ma, Ms = c["ca2"], c["cs2"], c["rho"], c["Ma"], c["Ms"]
    F_0, F_u, G_0, G_u = F0(ca2), Fu(ca2, Ma), G0(rho, cs2), Gu(rho, cs2, Ms)
    F, G, Fc, Gc, v, b = c["F"], c["G"], c["Fcmp"], c["Gcmp"], c["val"], c["base"]
    out = []
    if Gc == G and Fc == F_0 and v > b: out.append("a-upper")
    if Gc == G and Fc == F_u and v < b: out.append("a-lower")
    if Fc == F and Gc == G_u and v > b: out.append("b-upper")
    if Fc == F and Gc == G_0 and v < b: out.append("b-lower")
    if Fc == F_0 and Gc == G_u and v > b: out.append("c-upper")
    if Fc == F_u and Gc == G_0 and v < b: out.append("c-lower")
    return out


def main():
    rng = random.Random(11)
    t0 = time.time()
    table = {}
    for reading in ("R1", "R2"):
        for ineq in ("a-upper", "a-lower", "b-upper", "b-lower", "c-upper", "c-lower"):
            got = None
            for attempt_no in range(400):
                ca2 = rng.choice([Q(1, 4), Q(1, 2), Q(1), Q(2), Q(4)])
                cs2 = rng.choice([Q(1, 4), Q(1, 2), Q(1), Q(2), Q(4)])
                rho = rng.choice([Q(1, 2), Q(3, 4), Q(9, 10)])
                d = rng.choice([Q(1, 2), Q(1), Q(2), Q(3), Q(4)])
                M = max(1 + ca2, 1 + cs2) + d
                if reading == "R2" and rho * (1 + cs2) > M:
                    continue
                n = rng.choice([2, 3, 4])
                c = attempt(ineq, reading, ca2, cs2, rho, M, n, rng)
                if c and c["classes"] and ineq in refutes(c):
                    got = c
                    break
            table[(reading, ineq)] = got
            if got:
                print("%s %-8s: n=%d ca2=%s cs2=%s rho=%s Ma=%s Ms=%s (G support <= %s) refutes %s\n     F=%s\n     G=%s\n"
                      "     E[W_n^2] = %s (%.10f) vs extremal/partner %s (%.10f) rel %+.3e" % (
                          reading, ineq, got["n"], got["ca2"], got["cs2"], got["rho"], got["Ma"], got["Ms"], got["top"],
                          refutes(got), fmt(got["F"]), fmt(got["G"]), got["val"], float(got["val"]), got["base"],
                          float(got["base"]), float((got["val"] - got["base"]) / got["base"])), flush=True)
            else:
                print("%s %-8s: none found in 400 attempts" % (reading, ineq), flush=True)
    print("summary:", {"%s/%s" % k: (v is not None) for k, v in table.items()}, "%.0fs" % (time.time() - t0))


if __name__ == "__main__" and len(sys.argv) == 1:
    main()


def verify_log(path="rt_common_M.log"):
    """re-verify every certificate printed in the log with the three exact methods of rt_transient.EWk"""
    import re
    from rt_transient import EWk
    txt = open(path).read()
    blocks = re.findall(r"(R[12]) (\S+)\s*: n=(\d) ca2=(\S+) cs2=(\S+) rho=(\S+) Ma=(\S+) Ms=(\S+) \(G support <= (\S+)\)"
                        r" refutes .*?\n\s+F=\{(.*?)\}\n\s+G=\{(.*?)\}\n\s+E\[W_n\^2\] = (\S+) .*? vs extremal/partner (\S+) ", txt)
    parse = lambda s: law({Q(a.strip()): Q(b.strip()) for a, b in (kv.split(":") for kv in s.split(","))})
    for (rd, ineq, n, ca2, cs2, rho, Ma, Ms, top, Fs, Gs, val, base) in blocks:
        F, G = parse(Fs), parse(Gs)
        v = EWk(F, G, int(n), 2, check=True)          # asserts iteration == brute force == max-walk
        print("verified %s %-8s n=%s: E = %s matches log: %s" % (rd, ineq, n, v, v == Q(val)))


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "verify":
    verify_log()
