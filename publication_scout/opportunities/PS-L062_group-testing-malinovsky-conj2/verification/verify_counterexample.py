"""PS-L062 independent verifier (implementation B). Shares no code with work/nested_dp.py.

Given a certificate JSON {"p": [...rationals...], "tree": decision tree}, it
 1. enumerates all 2^N defect vectors x (x_i = 1 defective), each with exact probability prod p_i^x_i q_i^(1-x_i);
 2. runs the tree on x, re-deriving from scratch the Sobel-Groll nested bookkeeping (binomial set B, contaminated set
    D, classified set C) and asserting at every step that the test is legal for a NESTED procedure
    (D nonempty -> test is a nonempty PROPER subset of D; D empty -> test is a nonempty subset of B), that no
    classified unit is retested, and that at the end every unit is classified and the classification equals x;
 3. sums the exact expected number of tests.
Then it computes GPTA (Malinovsky 2020 Def. 1; returned unit goes to the front of the remaining order) for EVERY
initial order by direct simulation on all 2^N vectors (no recursion/memo), and reports min over orders.
Exit code 0 and "VIOLATION CONFIRMED" iff E[tree] < min_order E[GPTA] exactly.
"""
import json, sys
from fractions import Fraction as F
from itertools import permutations, product


def run_tree(tree, x, N):
    B, D, C = set(range(N)), set(), {}
    node, ntests = tree, 0
    while node is not None:
        T = set(node["test"])
        assert T, "empty test"
        assert not (T & set(C)), "retesting a classified unit"
        if D:
            assert T < D, f"nested violation: test {T} not a proper subset of contaminated {D}"
        else:
            assert T <= B, f"test {T} not inside binomial set {B}"
        ntests += 1
        positive = any(x[i] for i in T)
        if D:
            if positive:
                B |= (D - T); D = set(T)
            else:
                for i in T: C[i] = 0
                D = D - T
        else:
            B -= T
            if positive:
                D = set(T)
            else:
                for i in T: C[i] = 0
        if len(D) == 1:
            (i,) = D; C[i] = 1; D = set()
        node = node["pos"] if positive else node["neg"]
    assert not D and not B, f"tree stopped with unclassified units B={B} D={D}"
    assert len(C) == N and all(C[i] == x[i] for i in range(N)), "wrong classification"
    return ntests


def gpta_tests(order, x, q):
    seq = list(order); n = 0
    while seq:
        if len(seq) == 1:
            return n + 1
        a, b = seq[0], seq[1]; rest = seq[2:]
        n += 1
        if not (x[a] or x[b]):
            seq = rest; continue
        hi, lo = (a, b) if q[a] >= q[b] else (b, a)   # test unit with larger prob. of being good
        n += 1
        if x[hi] == 0:
            seq = rest            # other unit defective by deduction
        else:
            seq = [lo] + rest     # returned unit to the front
    return n


def main(path):
    cert = json.load(open(path))
    p = [F(s) for s in cert["p"]]; q = [1 - v for v in p]; N = len(p)
    lo, hi = F(2928932, 10**7), F(3819660, 10**7)   # inner rational bounds: 1-1/sqrt2=0.29289321.., (3-sqrt5)/2=0.38196601..
    inside = all(F(29289322, 10**8) < v < F(38196601, 10**8) for v in p)
    configs = list(product((0, 1), repeat=N))
    prob = {x: _prob(x, p, q) for x in configs}
    assert sum(prob.values()) == 1
    Etree = sum(prob[x] * run_tree(cert["tree"], x, N) for x in configs)
    best, arg, norders = None, None, 0
    for order in permutations(range(N)):
        E = sum(prob[x] * gpta_tests(order, x, q) for x in configs); norders += 1
        if best is None or E < best:
            best, arg = E, order
    print(f"N={N} p={cert['p']} all p strictly inside R-range: {inside}")
    print(f"checked {len(configs)} defect vectors for the tree; {norders} GPTA orders x {len(configs)} vectors")
    print(f"E[tree]       = {Etree} = {float(Etree):.15f}")
    print(f"min E[GPTA]   = {best} = {float(best):.15f}  (order {arg})")
    if "claimed_value" in cert:
        print("tree value equals claimed DP value:", Etree == F(cert["claimed_value"]))
    gap = best - Etree
    print(f"gap = min GPTA - tree = {gap} = {float(gap):.6e}")
    if gap > 0 and inside:
        print("VIOLATION CONFIRMED"); return 0
    print("no violation"); return 1


def _prob(x, p, q):
    r = F(1)
    for xi, pi, qi in zip(x, p, q):
        r *= pi if xi else qi
    return r


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
