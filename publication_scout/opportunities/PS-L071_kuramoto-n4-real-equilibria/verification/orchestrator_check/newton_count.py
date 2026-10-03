#!/usr/bin/env python3
"""Orchestrator sanity check (float, NOT a certificate): count distinct real equilibria of
P_i = sum_k b_ik sin(theta_i - theta_k) (theta_4 = 0) by damped Newton from a dense grid of starts.
Independent of every other script in this folder (written from the definition)."""
import sys, json, itertools
from fractions import Fraction
import numpy as np
d = json.load(open(sys.argv[1]))
B = np.zeros((4, 4))
for k, v in d['b'].items():
    i, j = int(k[0]) - 1, int(k[1]) - 1; B[i, j] = B[j, i] = float(Fraction(v))
P = np.array([float(Fraction(p)) for p in d['P']])
def F(t):
    th = np.append(t, 0.0)
    return np.array([sum(B[i, k] * np.sin(th[i] - th[k]) for k in range(4) if k != i) for i in range(3)]) - P
def J(t):
    th = np.append(t, 0.0); M = np.zeros((3, 3))
    for i in range(3):
        for k in range(4):
            if k == i: continue
            c = B[i, k] * np.cos(th[i] - th[k]); M[i, i] += c
            if k < 3: M[i, k] -= c
    return M
sols = []
grid = np.linspace(-np.pi, np.pi, 25, endpoint=False)
starts = 0
for t0 in itertools.product(grid, repeat=3):
    starts += 1; t = np.array(t0)
    for _ in range(60):
        try: s = np.linalg.solve(J(t), -F(t))
        except np.linalg.LinAlgError: break
        t = t + s
        if np.linalg.norm(s) < 1e-14: break
    if np.linalg.norm(F(t)) < 1e-10:
        t = (t + np.pi) % (2 * np.pi) - np.pi
        if not any(np.linalg.norm(((t - u) + np.pi) % (2 * np.pi) - np.pi) < 1e-5 for u in sols): sols.append(t)
svs = [np.linalg.svd(J(t), compute_uv=False)[-1] for t in sols]
mind = min(np.linalg.norm(((a - b) + np.pi) % (2*np.pi) - np.pi) for a, b in itertools.combinations(sols, 2))
print(f"starts: {starts}; distinct real equilibria found: {len(sols)}; min smallest singular value of J: {min(svs):.3e}; min pairwise distance: {mind:.3e}")
