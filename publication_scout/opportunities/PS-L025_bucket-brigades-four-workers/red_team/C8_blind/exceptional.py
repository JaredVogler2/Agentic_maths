"""Compute, for given decreasing speeds (n=4), the candidate exceptional periodic orbit of each rotation class
of zero sets (empty, one, adjacent, opposite), exactly, and test admissibility by iterating the TRUE map."""
from fractions import Fraction as F
from bbmap import reset_min, gaps, zeroset
import itertools

n = 4
def rot(Z): return frozenset((k % n) + 1 for k in Z)

def solve_linear(A, b):
    """Exact Gaussian elimination; returns unique solution or None."""
    m = len(A); A = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(m):
        p = next((r for r in range(c, m) if A[r][c] != 0), None)
        if p is None: return None
        A[c], A[p] = A[p], A[c]
        for r in range(m):
            if r != c and A[r][c] != 0:
                f = A[r][c] / A[c][c]
                A[r] = [A[r][k] - f*A[c][k] for k in range(m+1)]
    return [A[i][m]/A[i][i] for i in range(m)]

def leader(i, Z):
    j = i
    while j < n and j in Z: j += 1
    return j

def face_step(d, Z, r):
    """Linear 'no new glue' step in gap coordinates (r indexed 1..n, r[n]=1)."""
    if n in Z:
        return [d[n-1]] + d[:n-1]
    s = d[n-1]
    out = [r[leader(1, Z)]*s]
    for k in range(2, n+1):
        out.append(d[k-2] + (r[leader(k, Z)] - r[leader(k-1, Z)])*s)
    return out

def candidate(Z0, v):
    """Fixed point of the p-step face map on the face {d_k=0, k in Z0, sum d = 1}."""
    r = {i+1: v[i]/v[n-1] for i in range(n)}
    free = [k for k in range(1, n+1) if k not in Z0]
    # unknowns: d_f for f in free. Equations: P(d) = d on free coords except one, plus sum = 1.
    def P(d):
        Z = Z0
        while True:
            d = face_step(d, Z, r); Z = rot(Z)
            if Z == Z0: return d
    # P is linear: build matrix by applying to basis vectors
    cols = []
    for f in free:
        e = [F(0)]*n; e[f-1] = F(1); cols.append(P(e))
    m = len(free)
    A = []; b = []
    for row_i, f in enumerate(free[:-1]):
        A.append([cols[j][f-1] - (1 if free[j] == f else 0) for j in range(m)]); b.append(F(0))
    A.append([F(1)]*m); b.append(F(1))
    sol = solve_linear(A, b)
    if sol is None: return None
    d = [F(0)]*n
    for j, f in enumerate(free): d[f-1] = sol[j]
    return d

def d_to_x(d):
    x = [F(0)]
    for k in range(n-1): x.append(x[-1] + d[k])
    return x

def check_orbit(x, v, maxp=4):
    """Return exact period if x is periodic under the true map with period <= maxp, else None."""
    y = x
    for p in range(1, maxp+1):
        y = reset_min(y, v)
        if y == x: return p
    return None

CLASSES = {'fixed(empty)': frozenset(), 'one-zero': frozenset({1}), 'adjacent': frozenset({1, 2}), 'opposite': frozenset({1, 3})}

def exceptional_orbits(v):
    res = {}
    for name, Z0 in CLASSES.items():
        d = candidate(Z0, v)
        if d is None: res[name] = None; continue
        x = d_to_x(d)
        ok = all(dk > 0 for k, dk in enumerate(d) if (k+1) not in Z0) and all(xk >= 0 for xk in x)
        orbit = []
        if ok:
            p = check_orbit(x, v)
            # admissible iff true map reproduces periodic orbit with the right zero-set pattern
            y = x; Z = Z0
            for t in range(p or 0):
                if zeroset(y) != Z: ok = False
                orbit.append(tuple(y[1:])); y = reset_min(y, v); Z = rot(Z)
            if p is None: ok = False
        res[name] = (ok, orbit if ok else tuple(x[1:]))
    return res

if __name__ == '__main__':
    for v in [(4,3,2,1), (5,3,2,1), (3,2,F(3,2),1), (10,3,2,1), (F(11,10),F(105,100),F(101,100),1), (100,99,2,1), (2,F(19,10),F(18,10),1)]:
        v = [F(a) for a in v]
        print('v =', [str(a) for a in v])
        for name, val in exceptional_orbits(v).items():
            if val is None: print('  ', name, 'singular'); continue
            ok, orb = val
            print('  ', name, 'ADMISSIBLE' if ok else 'not admissible', [tuple(str(c) for c in s) for s in orb] if ok else tuple(str(c) for c in orb))
