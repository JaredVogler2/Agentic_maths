#!/usr/bin/env python3
"""Exact rational evaluator of K-stage single-arm futility designs.

Written from the definition, independently of work/A1_exact_bnb/kstage.c.

A design is a list of (R_k, N_k) with CUMULATIVE sizes N_1 < ... < N_K and
CUMULATIVE futility boundaries R_k. The trial stops for futility after stage k
if the cumulative number of responses X_k <= R_k. H0 is rejected iff
X_k > R_k for every k. With response probability p:
  rej(p)  = P_p(X_k > R_k for all k)
  EN(p)   = N_1 + sum_{k>=2} (N_k - N_{k-1}) * P_p(X_j > R_j for all j < k)
  PET_k   = P_p(stop exactly at stage k)
All quantities are exact Fractions; p is parsed from its decimal string.

Two independent implementations:
  eval_dp   : dynamic programming over the cumulative response count.
  eval_enum : explicit enumeration of all per-stage response vectors
              (x_1,...,x_K), multiplying binomial pmfs (exponential; small N).
"""
from fractions import Fraction as F
from math import comb
import itertools, sys


def frac(p):
    return p if isinstance(p, F) else F(str(p))


def pmf(n, p):
    p = frac(p)
    q = 1 - p
    return [comb(n, x) * p**x * q**(n - x) for x in range(n + 1)]


def check_design(design):
    Ns = [N for _, N in design]
    assert all(Ns[i] < Ns[i + 1] for i in range(len(Ns) - 1)), "sizes must increase"
    assert Ns[0] >= 1


def eval_dp(design, p):
    """design: list of (R_k, N_k) cumulative. returns dict of exact Fractions."""
    check_design(design)
    p = frac(p)
    dist = {0: F(1)}          # running (not yet stopped) mass by cumulative count
    prevN = 0
    en = F(0)
    pets = []
    for (R, N) in design:
        n = N - prevN
        cont = sum(dist.values())
        en += n * cont
        b = pmf(n, p)
        new = {}
        for x, w in dist.items():
            for y in range(n + 1):
                new[x + y] = new.get(x + y, F(0)) + w * b[y]
        stop = sum(w for x, w in new.items() if x <= R)
        pets.append(stop)
        dist = {x: w for x, w in new.items() if x > R}
        prevN = N
    rej = sum(dist.values())
    return {"rej": rej, "EN": en, "PET": pets}


def eval_enum(design, p):
    """Brute-force enumeration over all response vectors (x_1..x_K)."""
    check_design(design)
    p = frac(p)
    sizes, prev = [], 0
    for _, N in design:
        sizes.append(N - prev)
        prev = N
    pm = [pmf(n, p) for n in sizes]
    K = len(design)
    rej = F(0)
    reach = [F(0)] * K      # P(reach stage k) = P(not stopped before k)
    pets = [F(0)] * K
    for xs in itertools.product(*[range(n + 1) for n in sizes]):
        w = F(1)
        for k in range(K):
            w *= pm[k][xs[k]]
        cum = 0
        stopped_at = None
        for k in range(K):
            cum += xs[k]
            if cum <= design[k][0]:
                stopped_at = k
                break
        last = K - 1 if stopped_at is None else stopped_at
        for k in range(last + 1):
            reach[k] += w
        if stopped_at is None:
            rej += w
        else:
            pets[stopped_at] += w
    en = sum(sizes[k] * reach[k] for k in range(K))
    return {"rej": rej, "EN": en, "PET": pets}


def feasible(design, p0, p1, alpha, beta, ev=eval_dp):
    a = ev(design, p0)
    b = ev(design, p1)
    ok = a["rej"] <= frac(alpha) and b["rej"] >= 1 - frac(beta)
    return ok, a, b


def parse(s):
    """'0/8, 1/13, 2/19' -> [(0,8),(1,13),(2,19)]"""
    out = []
    for tok in s.replace(" ", "").split(","):
        r, n = tok.split("/")
        out.append((int(r), int(n)))
    return out


if __name__ == "__main__":
    # usage: exact_eval.py "0/8,1/13,2/19" p0 p1 alpha beta
    d = parse(sys.argv[1])
    p0, p1, al, be = sys.argv[2:6]
    ok, a, b = feasible(d, p0, p1, al, be)
    print("design", d, "feasible", ok)
    print("alpha", float(a["rej"]), "power", float(b["rej"]), "EN0", float(a["EN"]),
          "PET0", [round(float(x), 4) for x in a["PET"]])
