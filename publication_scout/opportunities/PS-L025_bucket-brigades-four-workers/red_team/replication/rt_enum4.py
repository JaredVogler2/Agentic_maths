"""Red-team independent enumeration of periodic orbits (period <= K) for n = 4 via
free/blocked pattern words (y_i = x_i + r_i s if free, = y_{i+1} if blocked).
Isolated periodic points: exact solve + exact region check + exact re-simulation with rt_sim.
Singular words (det(I-M)=0): feasibility of region ∩ fixed-point space by float LP (scipy),
any LP-feasible point is then checked exactly. Usage: python3 rt_enum4.py K v1 v2 v3 v4"""
import sys, itertools
from fractions import Fraction as Fr
import numpy as np
from scipy.optimize import linprog
from rt_sim import one_reset, orbit

K = int(sys.argv[1]); v = [Fr(x) for x in sys.argv[2:6]]
r = [x / v[3] for x in v]
n = 4; D = 3  # coordinates u = (x2, x3, x4)
# affine expr: (row vector of length D, const)
def aff_const(c): return ([Fr(0)]*D, Fr(c))
def add(a, b): return ([p+q for p, q in zip(a[0], b[0])], a[1]+b[1])
def scl(k, a): return ([k*p for p in a[0]], k*a[1])

def step(X, pat):
    """X: list of 4 affine exprs (x1..x4). pat: tuple of 3 bools blocked for i=1..3.
    returns new X and list of constraints (expr >= 0)."""
    s = add(aff_const(1), scl(Fr(-1), X[3]))
    y = [None]*5; y[4] = aff_const(1); cons = []
    for i in (3, 2, 1):
        free_val = add(X[i-1], scl(r[i-1], s))
        diff = add(free_val, scl(Fr(-1), y[i+1]))   # free_val - y_{i+1}
        if pat[i-1]:
            cons.append(diff); y[i] = y[i+1]
        else:
            cons.append(scl(Fr(-1), diff)); y[i] = free_val
    return [aff_const(0), y[1], y[2], y[3]], cons

def solve_exact(A, b):
    m = len(A); M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(m):
        piv = next((i for i in range(c, m) if M[i][c] != 0), None)
        if piv is None: return None
        M[c], M[piv] = M[piv], M[c]
        for i in range(m):
            if i != c and M[i][c] != 0:
                f = M[i][c] / M[c][c]
                M[i] = [a - f*bb for a, bb in zip(M[i], M[c])]
    return [M[i][m] / M[i][i] for i in range(m)]

def ev(e, x): return sum(p*q for p, q in zip(e[0], x)) + e[1]

pats = list(itertools.product([False, True], repeat=3))
found = {}; n_words = 0; n_sing = 0; n_sing_feasible = 0
base = [aff_const(0)] + [([Fr(int(j == k)) for j in range(D)], Fr(0)) for k in range(D)]
simplex = [base[1], add(base[2], scl(-1, base[1])), add(base[3], scl(-1, base[2])), add(aff_const(1), scl(-1, base[3]))]

def rec(X, cons, depth):
    global n_words, n_sing, n_sing_feasible
    if depth >= 1:
        n_words += 1
        # fixed point: X[k](x) = x_k  for k=1..3
        A = [[X[k+1][0][j] - Fr(int(j == k)) for j in range(D)] for k in range(D)]
        b = [-X[k+1][1] for k in range(D)]
        sol = solve_exact(A, b)
        allc = cons + simplex
        if sol is not None:
            if all(ev(c, sol) >= 0 for c in allc):
                p = [Fr(0)] + sol
                o = orbit(p, v, depth)
                assert o[depth] == p, "exact re-simulation failed"
                per = next(k for k in range(1, depth+1) if o[k] == p)
                key = frozenset(tuple(q) for q in o[:per])
                found[key] = per
        else:
            n_sing += 1
            Aeq = np.array([[float(a) for a in row] for row in A]); beq = np.array([float(x) for x in b])
            Aub = -np.array([[float(a) for a in c[0]] for c in allc]); bub = np.array([float(c[1]) for c in allc])
            res = linprog(np.zeros(D), A_ub=Aub, b_ub=bub, A_eq=Aeq, b_eq=beq, bounds=[(0, 1)]*D, method='highs')
            if res.status == 0:
                n_sing_feasible += 1
                xs = [Fr(x).limit_denominator(10**6) for x in res.x]
                p = [Fr(0)] + xs
                o = orbit(p, v, depth)
                print("SINGULAR feasible word depth", depth, "point", [float(x) for x in xs], "periodic exactly:", o[depth] == p)
    if depth == K: return
    for pat in pats:
        X2, c2 = step(X, pat)
        # map new constraints back: they are already affine in x0
        rec(X2, cons + c2, depth + 1)

rec(base, [], 0)
print(f"v={[str(x) for x in v]} K={K}: words={n_words} singular={n_sing} singular&LP-feasible={n_sing_feasible}")
print(f"distinct periodic orbits found: {len(found)}")
for key, per in sorted(found.items(), key=lambda kv: kv[1]):
    pts = sorted(key)
    print(f"  period {per}: " + "; ".join("(" + ",".join(str(c) for c in q[1:]) + ")" for q in pts))
