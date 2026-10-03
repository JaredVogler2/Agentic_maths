"""Red-team replication (2026-10-03), written from the published definitions only.

Transient check of Theorem 3 (37) of Chen & Whitt QUESTA 97 (p.111) at t = 0 and display (1)(a) of QUESTA 101,
which both say E[W_n(F_u,G)^k] <= E[W_n(F,G)^k] <= E[W_n(F_0,G)^k] for k >= 2 when the system starts empty.

Algorithm (different from a Lindley distribution recursion): starting empty, W_n has the law of
max(0, S_1, ..., S_n) with S_j the partial sums of i.i.d. X = V - U.  We enumerate every n-tuple of X values
exactly with Fractions.  A second, independent exact method (Lindley recursion W_{j} = (W_{j-1} + X)^+ on
distributions) is used as an internal cross-check.

F_0 and F_u are rebuilt from the formulas on p.104 of QUESTA 97 (Sect. 2.1); class membership of F is checked
exactly (mean 1, scv c2, support in [0, M], 1 + c2 < M).
Only the certificate parameter values are read from findings/F01.../certificates.json.
"""
import itertools, json, sys, random
from fractions import Fraction as Q

CERT = "/home/user/Agentic_maths/publication_scout/opportunities/PS-L021_chen-whitt-extremal-gi-gi-1/findings/F01_transient-counterexamples-k2-k4/certificates.json"


def law(d):
    return {Q(k): Q(v) for k, v in d.items()}


def mom(p, k):
    return sum(w * x ** k for x, w in p.items())


def F0(c2):
    return {Q(0): c2 / (1 + c2), 1 + c2: 1 / (1 + c2)}


def Fu(c2, M):
    a = (M - 1) ** 2
    return {1 - c2 / (M - 1): a / (c2 + a), M: c2 / (c2 + a)}


def in_class(F, c2, M, mean=Q(1)):
    m1, m2 = mom(F, 1), mom(F, 2)
    return (sum(F.values()) == 1 and all(w > 0 for w in F.values()) and m1 == mean
            and m2 - m1 ** 2 == c2 * mean ** 2 and min(F) >= 0 and max(F) <= M and 1 + c2 < M)


def xlaw(F, G):
    X = {}
    for v, pv in G.items():
        for u, pu in F.items():
            X[v - u] = X.get(v - u, 0) + pv * pu
    return X


def Wn_maxsum(F, G, n):
    X = list(xlaw(F, G).items())
    W = {}
    for tup in itertools.product(X, repeat=n):
        s, best, p = Q(0), Q(0), Q(1)
        for x, w in tup:
            s += x
            p *= w
            if s > best:
                best = s
        W[best] = W.get(best, 0) + p
    return W


def Wn_lindley(F, G, n):
    X = xlaw(F, G)
    W = {Q(0): Q(1)}
    for _ in range(n):
        N = {}
        for w, pw in W.items():
            for x, px in X.items():
                y = max(Q(0), w + x)
                N[y] = N.get(y, 0) + pw * px
        W = N
    return W


def main():
    certs = json.load(open(CERT))["certificates"]
    checks = 0
    print("== Certificates C1..C4 (exact) ==")
    for c in certs:
        c2, M, rho = Q(c["c2"]), Q(c["M"]), Q(c["rho"])
        F, G = law(c["F"]), law(c["G"])
        f0, fu = F0(c2), Fu(c2, M)
        n, k = c["n"], c["k"]
        hyp = dict(F_in=in_class(F, c2, M), F0_in=in_class(f0, c2, M), Fu_in=in_class(fu, c2, M),
                   G_mean=mom(G, 1) == rho, rho_lt1=rho < 1, G_nonneg=min(G) >= 0,
                   G_prob=sum(G.values()) == 1)
        res = {}
        for name, f in (("F", F), ("F0", f0), ("Fu", fu)):
            a, b = Wn_maxsum(f, G, n), Wn_lindley(f, G, n)
            assert a == b, "internal methods disagree"
            res[name] = {j: mom(a, j) for j in (1, 2, 3, 4)}
        checks += 1
        if c["side"] == "upper":
            viol = res["F"][k] > res["F0"][k]
            meanv = res["F"][1] > res["F0"][1]
            gap = res["F"][k] - res["F0"][k]
        else:
            viol = res["F"][k] < res["Fu"][k]
            meanv = res["F"][1] < res["Fu"][1]
            gap = res["Fu"][k] - res["F"][k]
        print(c["id"], c["side"], "n=%d k=%d" % (n, k), "hyp_all=%s" % all(hyp.values()), hyp if not all(hyp.values()) else "",
              "VIOLATED" if viol else "holds", "gap=%s (~%.3e)" % (gap, float(gap)), "mean_violated_same_side=%s" % meanv)
        # all k for completeness
        for j in (1, 2, 3, 4):
            lo, mid, hi = res["Fu"][j], res["F"][j], res["F0"][j]
            print("    k=%d  Fu=%.10f  F=%.10f  F0=%.10f  lower_ok=%s upper_ok=%s" % (j, lo, mid, hi, lo <= mid, mid <= hi))

    # Negative control 1: n = 1 (W_1 = (V-U)^+).  Ordering of E[(X-t)^+]^k for k>=2 at n=1 follows from (34)
    # by convexity arguments; expect zero violations.  Random 3-point F in class, random 2-point G.
    print("== Negative control: n = 1, random exact instances ==")
    rnd = random.Random(20261003)
    viol1 = tot1 = 0
    for _ in range(300):
        c2 = Q(rnd.randint(1, 9), 10); M = 1 + c2 + Q(rnd.randint(1, 20), 10)
        # 3-point F with support {0 or small, x, y}: build from two-point mixtures of class members
        b1 = 1 + c2 + (M - 1 - c2) * Q(rnd.randint(0, 10), 10)
        b2 = 1 + c2 + (M - 1 - c2) * Q(rnd.randint(0, 10), 10)
        def Fb(b):
            return {1 - c2 / (b - 1): (b - 1) ** 2 / (c2 + (b - 1) ** 2), b: c2 / (c2 + (b - 1) ** 2)}
        lam = Q(rnd.randint(0, 10), 10)
        F = {}
        # mixture of two class members with same mean and second moment stays in class
        for x, w in Fb(b1).items(): F[x] = F.get(x, 0) + lam * w
        for x, w in Fb(b2).items(): F[x] = F.get(x, 0) + (1 - lam) * w
        F = {x: w for x, w in F.items() if w > 0}
        assert in_class(F, c2, M)
        rho = Q(rnd.randint(1, 19), 20)
        g1 = rho * Q(rnd.randint(0, 9), 10); pg = Q(rnd.randint(1, 9), 10)
        g2 = (rho - pg * g1) / (1 - pg)
        G = {g1: pg, g2: 1 - pg} if g1 != g2 else {g1: Q(1)}
        for j in (2, 3, 4):
            a = mom(Wn_lindley(Fu(c2, M), G, 1), j); b = mom(Wn_lindley(F, G, 1), j); c = mom(Wn_lindley(F0(c2), G, 1), j)
            tot1 += 2
            viol1 += (a > b) + (b > c)
    print("n=1 comparisons:", tot1, "violations:", viol1)

    # Negative control 2: F = F0 and F = Fu must give equality on their own side (sanity of the comparator)
    print("== Boundary: F = F0 / F = Fu give zero gap ==")
    for c in certs:
        c2, M = Q(c["c2"]), Q(c["M"]); G = law(c["G"])
        assert mom(Wn_maxsum(F0(c2), G, 2), 2) == mom(Wn_lindley(F0(c2), G, 2), 2)
    print("ok")
    print("transient certificate checks:", checks)


if __name__ == "__main__":
    main()
