#!/usr/bin/env python3
"""R3 step 1: the s = 2 fibre.  On Mo(n,k) (W-frame) "delete position 2 of every row" maps the s = 2 fibre
k-to-1 onto Mo(n-1,k); the preimages are the k chains 1 <= R_1(2) <= ... <= R_k(2) = 2 of 1s and 2s, and
t = t' + [R_1(2) = 1].  Hence  #{s=2, t} = (k-1) T_{n-1}(t-1) + T_{n-1}(t)  (T = t-marginal).
Check the map on Mo and the numerical identity on Gog (where no realisation is known yet).
"""
import sys
from collections import Counter
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import wframe as W

if __name__ == "__main__":
    NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    for K in (2, 3):
        for n in range(K + 2, NMAX + 1):
            small = list(W.gen_mo_w(n - 1, K))
            Tm = Counter(W.st_w(R)[1] for R in small)
            smallset = set(small)
            fib = Counter()
            for R in W.gen_mo_w(n, K):
                s, t = W.st_w(R)
                if s == 2:
                    X = tuple(row[:1] + row[2:] for row in R)
                    assert X in smallset and W.st_w(X)[1] == t - (1 if R[0][1] == 1 else 0)
                    fib[X] += 1
            assert all(fib[X] == K for X in smallset), (n, K)
            gG = Counter(W.st_w(R)[1] for R in W.gen_gog_w(n, K) if W.st_w(R)[0] == 2)
            TG = Counter(W.st_w(R)[1] for R in W.gen_gog_w(n - 1, K))
            ok = all(gG[t] == (K - 1) * TG[t - 1] + TG[t] for t in range(1, n + 1))
            print(f"k={K} n={n}: Mo s=2 fibre is {K}-to-1 onto Mo(n-1,{K}) (checked); Gog identity holds: {ok}", flush=True)
