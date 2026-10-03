#!/usr/bin/env python3
"""Independent check of the branch-and-bound on small instances.

Enumerates EVERY K-stage design (cumulative N_1<...<N_K <= Nb, boundaries
0 <= R_1 <= ... <= R_K <= N_k - 1, optionally R_k - R_{k-1} <= n_k) with no
pruning at all, evaluates alpha/power/EN with exact INTEGER arithmetic
(probabilities scaled by the common denominator 100^N_K, p given in
hundredths), and returns the exact optimal and minimax designs.  Shares no
code with kstage.c or exact_eval.py.

usage: brute_force.py K p0 p1 alpha beta Nb inccap
"""
import sys, itertools, json
from math import comb
from fractions import Fraction as F


def run(K, p0, p1, al, be, Nb, inccap):
    P0, P1 = round(float(p0) * 100), round(float(p1) * 100)
    A, B = F(al), F(be)
    best_opt = None   # (EN, design)
    best_mm = None    # (N, EN, design)
    count = 0

    def stage_tables(P, n):
        # integer weights of Bin(n, P/100) scaled by 100^n
        return [comb(n, y) * P**y * (100 - P)**(n - y) for y in range(n + 1)]

    def evaluate(Ns, Rs, P):
        # returns (rej, reach list) as Fractions; integer DP scaled by 100^N
        dist = {0: 1}
        prev = 0
        scale = 1
        reach = []
        for N, R in zip(Ns, Rs):
            n = N - prev
            reach.append(F(sum(dist.values()), scale))
            t = stage_tables(P, n)
            new = {}
            for x, w in dist.items():
                for y, v in enumerate(t):
                    new[x + y] = new.get(x + y, 0) + w * v
            scale *= 100**n
            dist = {x: w for x, w in new.items() if x > R}
            prev = N
        return F(sum(dist.values()), scale), reach

    for NK in range(K, Nb + 1):
        for cuts in itertools.combinations(range(1, NK), K - 1):
            Ns = list(cuts) + [NK]

            def rec(k, Rs):
                nonlocal best_opt, best_mm, count
                if k == K:
                    count += 1
                    a, reach = evaluate(Ns, Rs, P0)
                    if a > A:
                        return
                    b, _ = evaluate(Ns, Rs, P1)
                    if b < 1 - B:
                        return
                    sizes = [Ns[0]] + [Ns[i] - Ns[i - 1] for i in range(1, K)]
                    en = sum(s * r for s, r in zip(sizes, reach))
                    d = list(zip(Rs, Ns))
                    if best_opt is None or en < best_opt[0]:
                        best_opt = (en, [d])
                    elif en == best_opt[0]:
                        best_opt[1].append(d)
                    key = (NK, en)
                    if best_mm is None or key < best_mm[0]:
                        best_mm = (key, [d])
                    elif key == best_mm[0]:
                        best_mm[1].append(d)
                    return
                lo = Rs[-1] if Rs else 0
                hi = Ns[k] - 1
                if inccap:
                    prevN = Ns[k - 1] if k else 0
                    hi = min(hi, lo + Ns[k] - prevN)
                for R in range(lo, hi + 1):
                    rec(k + 1, Rs + [R])
            rec(0, [])
    return best_opt, best_mm, count


if __name__ == '__main__':
    K, p0, p1, al, be, Nb, inccap = sys.argv[1:8]
    bo, bm, cnt = run(int(K), p0, p1, al, be, int(Nb), int(inccap))
    out = dict(K=int(K), p0=p0, p1=p1, alpha=al, beta=be, Nb=int(Nb), inccap=int(inccap), designs_enumerated=cnt,
               optimal=None if bo is None else dict(EN=float(bo[0]), EN_exact=str(bo[0]), designs=[', '.join(f'{r}/{n}' for r, n in d) for d in bo[1]]),
               minimax=None if bm is None else dict(N=bm[0][0], EN=float(bm[0][1]), EN_exact=str(bm[0][1]), designs=[', '.join(f'{r}/{n}' for r, n in d) for d in bm[1]]))
    assert cnt > 0
    print(json.dumps(out))
