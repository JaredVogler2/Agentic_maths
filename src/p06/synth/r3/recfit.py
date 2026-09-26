#!/usr/bin/env python3
"""R3 step 1: search for linear recursion identities of the (s,t) fibre tables (k = 2, m = 0).
For a target row  F_n(s0, .)  (or column F_n(., t0)) find integer combinations of shifted rows/marginals of
F_{n-1} and F_{n-2} that reproduce it for ALL n in the fitting range (exact rational solve + integrality check).
EXPERIMENTAL (identities of numbers; each needs a combinatorial decomposition on both families to be useful).
"""
import json
import os
import sys
from collections import defaultdict
from fractions import Fraction
import itertools
import sympy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE.rsplit('/src/', 1)[0]
d = json.load(open(os.path.join(ROOT, 'results/P06/synth/r3/fibres_k2.json')))
T = {}
for n in range(2, 10):
    F = defaultdict(int)
    for s, t, c in d['tables'][f'm0_n{n}']['gog']:
        F[(s, t)] = c
    T[n] = F


def vec_t(F, n, s=None):
    """function t -> value: row s (or t-marginal if s is None)"""
    if s is None:
        return lambda t: sum(v for (ss, tt), v in F.items() if tt == t)
    return lambda t: F.get((s, t), 0)


def vec_s(F, n, t=None):
    if t is None:
        return lambda s: sum(v for (ss, tt), v in F.items() if ss == s)
    return lambda s: F.get((s, t), 0)


def fit(target, basis, ns, rng):
    """target(n) -> function of index; basis: list of (name, fn(n) -> function).  Solve exactly."""
    rows, rhs = [], []
    for n in ns:
        tg = target(n)
        bs = [b(n) for _, b in basis]
        for i in rng(n):
            rows.append([f(i) for f in bs])
            rhs.append(tg(i))
    M = sympy.Matrix(rows)
    b = sympy.Matrix(rhs)
    try:
        sol, params = M.gauss_jordan_solve(b)
    except ValueError:
        return None
    if params.shape[0] > 0:
        sol = sol.subs({p: 0 for p in params})
    return [sympy.nsimplify(x) for x in sol]


def main():
    ns = list(range(5, 10))
    out = {}
    # rows s = s0 in terms of t-marginals of n-1, n-2 (shifted) and rows s' of n-1 (shifted)
    for s0 in (2, 3, 4):
        basis = []
        for j in range(0, 3):
            basis.append((f"T[n-1](t-{j})", lambda n, j=j: (lambda t, f=vec_t(T[n - 1], n - 1): f(t - j))))
            basis.append((f"T[n-2](t-{j})", lambda n, j=j: (lambda t, f=vec_t(T[n - 2], n - 2): f(t - j))))
            for s1 in range(1, s0 + 1):
                basis.append((f"F[n-1]({s1},t-{j})", lambda n, j=j, s1=s1: (lambda t, f=vec_t(T[n - 1], n - 1, s1): f(t - j))))
        sol = fit(lambda n: vec_t(T[n], n, s0), [(nm, b) for nm, b in basis], ns, lambda n: range(1, n + 1))
        out[f"s={s0}"] = None if sol is None else {nm: str(c) for (nm, _), c in zip(basis, sol) if c != 0}
        print(f"row s={s0}:", out[f"s={s0}"], flush=True)
    for t0 in (2, 3):
        basis = []
        for j in range(0, 3):
            basis.append((f"S[n-1](s-{j})", lambda n, j=j: (lambda s, f=vec_s(T[n - 1], n - 1): f(s - j))))
            basis.append((f"S[n-2](s-{j})", lambda n, j=j: (lambda s, f=vec_s(T[n - 2], n - 2): f(s - j))))
            for t1 in range(1, t0 + 1):
                basis.append((f"F[n-1](s-{j},{t1})", lambda n, j=j, t1=t1: (lambda s, f=vec_s(T[n - 1], n - 1, t1): f(s - j))))
        sol = fit(lambda n: vec_s(T[n], n, t0), basis, ns, lambda n: range(1, n))
        out[f"t={t0}"] = None if sol is None else {nm: str(c) for (nm, _), c in zip(basis, sol) if c != 0}
        print(f"column t={t0}:", out[f"t={t0}"], flush=True)
    json.dump(out, open(os.path.join(ROOT, 'results/P06/synth/r3/recfit.json'), 'w'), indent=1)


if __name__ == "__main__":
    main()
