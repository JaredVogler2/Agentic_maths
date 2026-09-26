#!/usr/bin/env python3
"""R3 step 1: the s = 1 and t = 1 fibre recursions as W-frame operations (same on both families).
  D1 (s = 1 fibre):  delete position 1 of every row.                   (s,t) -> (?, t-1)
  D2 (t = 1 fibre):  delete position 1 of every row, subtract 1.       (s,t) -> (s-1, ?)
Checks, for Gog and Mo (W-frame) and k = 2, 3: D1 maps the s = 1 fibre of (n,k) bijectively onto (n-1,k) with
t -> t-1; D2 maps the t = 1 fibre bijectively onto (n-1,k) with s -> s-1.  VERIFIED_FINITE_RESULT for the n run.
"""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import wframe as W


def D1(R):
    return tuple(row[1:] for row in R)


def D2(R):
    return tuple(tuple(v - 1 for v in row[1:]) for row in R)


if __name__ == "__main__":
    NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    for K in (2, 3):
        for n in range(K + 2, NMAX + 1):
            for fam, gen in (('Gog', W.gen_gog_w), ('Mo', W.gen_mo_w)):
                small = set(gen(n - 1, K))
                img1, img2 = [], []
                for R in gen(n, K):
                    s, t = W.st_w(R)
                    if s == 1:
                        X = D1(R)
                        assert X in small and W.st_w(X)[1] == t - 1
                        img1.append(X)
                    if t == 1:
                        X = D2(R)
                        assert X in small and W.st_w(X)[0] == s - 1
                        img2.append(X)
                assert len(img1) == len(set(img1)) == len(small), (fam, n, K)
                assert len(img2) == len(set(img2)) == len(small), (fam, n, K)
            print(f"k={K} n={n}: D1, D2 bijective onto (n-1,k) for Gog and Mo, stats shift as stated", flush=True)
