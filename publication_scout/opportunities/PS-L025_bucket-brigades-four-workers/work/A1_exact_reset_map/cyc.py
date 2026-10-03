"""Attractor detection: float iteration to find the eventual pattern sequence, then the exact
periodic orbit of the composed affine map (Fractions), plus its Jacobian product.

Affine form of one step with pattern p (p[i] = argmin worker index j >= i, 0-based):
    x'_{i+1} = x_{p[i]} + r_{p[i]} (1 - x_n)      (x_0 := 0 in 0-based indexing)
State vector = (x_2..x_n) -> indices 0..n-2 of the state correspond to workers 1..n-1 (0-based).
"""
from fractions import Fraction as Fr
from bb import reset_float, reset_pattern, fixed_point
import numpy as np


def pattern_float(state, r, tol=1e-12):
    x = (0.0,) + tuple(state)
    n = len(x)
    s = 1 - x[-1]
    vals = [x[j] + r[j] * s for j in range(n)]
    pat = []
    for i in range(n - 1):
        best = min(vals[i:])
        j = next(j for j in range(i, n) if vals[j] <= best + tol)
        pat.append(j)
    return tuple(pat)


def affine_of_pattern(p, r):
    """Return (A, b) exact (lists of Fractions), state' = A state + b. state index k <-> worker k+1."""
    m = len(p)  # = n-1
    n = m + 1
    A = [[Fr(0)] * m for _ in range(m)]
    b = [Fr(0)] * m
    for i, j in enumerate(p):
        # x_j (worker j, 0-based); worker 0 is fixed at 0, worker j>=1 is state[j-1]
        if j >= 1:
            A[i][j - 1] += 1
        # + r_j (1 - x_{n-1})  (x_{n-1} = state[m-1])
        b[i] += Fr(r[j])
        A[i][m - 1] -= Fr(r[j])
    return A, b


def compose(A2, b2, A1, b1):
    m = len(b1)
    A = [[sum(A2[i][k] * A1[k][j] for k in range(m)) for j in range(m)] for i in range(m)]
    b = [sum(A2[i][k] * b1[k] for k in range(m)) + b2[i] for i in range(m)]
    return A, b


def solve_exact(M, y):
    """Gaussian elimination over Fractions; returns solution or None if singular."""
    m = len(y)
    M = [row[:] + [y[i]] for i, row in enumerate(M)]
    for c in range(m):
        piv = next((r_ for r_ in range(c, m) if M[r_][c] != 0), None)
        if piv is None:
            return None
        M[c], M[piv] = M[piv], M[c]
        for r_ in range(m):
            if r_ != c and M[r_][c] != 0:
                f = M[r_][c] / M[c][c]
                M[r_] = [a - f * b for a, b in zip(M[r_], M[c])]
    return [M[i][m] / M[i][i] for i in range(m)]


def minimal_period(seq):
    L = len(seq)
    for p in range(1, L // 2 + 1):
        if all(seq[i] == seq[i + p] for i in range(L - p)):
            return p
    return None


def exact_cycle_from_patterns(pats, r):
    """Given one period of patterns (applied in order), return exact cycle states, A, rho, or None."""
    m = len(pats[0])
    A = [[Fr(int(i == j)) for j in range(m)] for i in range(m)]
    b = [Fr(0)] * m
    for p in pats:
        Ap, bp = affine_of_pattern(p, r)
        A, b = compose(Ap, bp, A, b)
    IA = [[Fr(int(i == j)) - A[i][j] for j in range(m)] for i in range(m)]
    x0 = solve_exact(IA, b)
    if x0 is None:
        return None
    # regenerate the cycle with the exact map and check the patterns are consistent
    states = [tuple(x0)]
    s = tuple(x0)
    for p in pats:
        s2, pat, tie = reset_pattern(s, r)
        s = s2
        states.append(s)
    if states[-1] != states[0]:
        return dict(ok=False, reason='exact map does not close the cycle (pattern inconsistent)')
    Af = np.array([[float(a) for a in row] for row in A])
    rho = max(abs(np.linalg.eigvals(Af))) if m else 0.0
    return dict(ok=True, cycle=states[:-1], A=A, rho=float(rho))


def classify(state, r, n_iter=20000, tail=3000, tol=1e-10):
    rf = [float(c) for c in r]
    s = tuple(float(c) for c in state)
    for _ in range(n_iter - tail):
        s = reset_float(s, rf)
    pats, pts = [], []
    for _ in range(tail):
        pats.append(pattern_float(s, rf))
        pts.append(s)
        s = reset_float(s, rf)
    p = minimal_period(pats)
    if p is None:
        return dict(kind='aperiodic_patterns', last=s)
    # period of the *states* may be p (patterns repeat with the cycle)
    ex = exact_cycle_from_patterns(pats[-p:] if False else pats[:p], r)
    # align: the cycle starting at pts[0] uses pats[0..p-1]
    if ex is None:
        # singular I-A: e.g. a 1-parameter family (neutral). Report period from floats
        return dict(kind='pattern_periodic_singular', period=p, float_pt=pts[0])
    if not ex['ok']:
        return dict(kind='pattern_periodic_inconsistent', period=p, float_pt=pts[0])
    dist = max(abs(a - float(b)) for a, b in zip(pts[0], ex['cycle'][0]))
    # minimal period of the exact states
    cyc = ex['cycle']
    q = minimal_period(cyc + cyc) or len(cyc)
    q = min(q, len(cyc))
    return dict(kind='cycle', period=q, cycle=cyc[:q], rho=ex['rho'], dist=dist,
                attained=dist == 0.0)


def float_period(state, r, burn=100000, pmax=100000, tol=1e-9):
    """Float heuristic: period of the attracting cycle reached from `state` (None if not found)."""
    rf = [float(c) for c in r]
    s = tuple(float(c) for c in state)
    for _ in range(burn):
        s = reset_float(s, rf)
    s0 = s
    for k in range(1, pmax + 1):
        s = reset_float(s, rf)
        if max(abs(a - b) for a, b in zip(s, s0)) < tol:
            return k, s0
    return None, s0


def certify_cycle(s0, k, r):
    """Patterns along k float steps from s0, exact cycle of the composition, check closure."""
    rf = [float(c) for c in r]
    pats = []
    s = s0
    for _ in range(k):
        pats.append(pattern_float(s, rf))
        s = reset_float(s, rf)
    return exact_cycle_from_patterns(pats, r)
