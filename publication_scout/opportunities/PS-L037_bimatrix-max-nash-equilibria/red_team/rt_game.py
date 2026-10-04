# Red team: independent equilibrium count via labelled vertex enumeration of BOTH best-response polytopes
# (sympy exact rationals; does not import discovery code). Nondegeneracy check from the definition used in the
# reduction: no point of P has > m tight constraints and no point of Q has > n tight constraints.
import sys, itertools
from fractions import Fraction as Fr
import sympy as sp
def read_game(path):
    L = [l.split() for l in open(path) if l.strip() and not l.startswith('#')]
    i = L.index(['A']); j = L.index(['B'])
    A = [[Fr(x) for x in r] for r in L[i+1:j]]; B = [[Fr(x) for x in r] for r in L[j+1:]]
    return A, B
def polytope(M):  # rows: constraints  a.z <= b ; returns list of (a,b)
    return M
def tight_points(cons, dim, maxk):
    """All points z with >= dim tight constraints that are feasible: returns dict point->set(tight). Also reports any
    feasible point with > dim tight constraints (degeneracy) by checking all (dim+1)-subsets."""
    verts = {}
    for S in itertools.combinations(range(len(cons)), dim):
        Mx = sp.Matrix([[sp.Rational(c.numerator, c.denominator) for c in cons[s][0]] for s in S])
        if Mx.det() == 0: continue
        z = Mx.LUsolve(sp.Matrix([sp.Rational(cons[s][1]) for s in S]))
        z = [Fr(int(sp.fraction(v)[0]), int(sp.fraction(v)[1])) for v in z]
        vals = [sum(a * b for a, b in zip(c[0], z)) - c[1] for c in cons]
        if all(v <= 0 for v in vals):
            verts[tuple(z)] = frozenset(k for k, v in enumerate(vals) if v == 0)
    degenerate = any(len(t) > dim for t in verts.values())
    # a feasible point with > dim tight constraints that is not a vertex cannot exist in a full-dim polytope with
    # linearly independent... check rank-deficient (dim+1)-subsets explicitly:
    for S in itertools.combinations(range(len(cons)), dim + 1):
        Mx = sp.Matrix([[sp.Rational(c.numerator, c.denominator) for c in cons[s][0]] + [sp.Rational(cons[s][1])] for s in S])
        sol = sp.linsolve((Mx[:, :dim], Mx[:, dim]))
        for s in sol:
            if not s.free_symbols:
                z = [Fr(int(sp.fraction(v)[0]), int(sp.fraction(v)[1])) for v in s]
                if all(sum(a * b for a, b in zip(c[0], z)) <= c[1] for c in cons): degenerate = True
            else:
                degenerate = True  # a positive-dimensional set with dim+1 tight constraints (conservative flag)
    return verts, degenerate
def count(A, B):
    m, n = len(A), len(A[0])
    c = 1 - min(min(min(r) for r in A), min(min(r) for r in B))  # shift so all payoffs >= 1
    A = [[a + c for a in r] for r in A]; B = [[b + c for b in r] for r in B]
    # P = {x in R^m: x >= 0, B^T x <= 1}; labels 0..m-1 for x_i = 0, m+j for (B^T x)_j = 1
    consP = [([Fr(-1) if k == i else Fr(0) for k in range(m)], Fr(0)) for i in range(m)] + \
            [([B[i][j] for i in range(m)], Fr(1)) for j in range(n)]
    # Q = {y in R^n: A y <= 1, y >= 0}; labels i for (A y)_i = 1, m+j for y_j = 0
    consQ = [([A[i][j] for j in range(n)], Fr(1)) for i in range(m)] + \
            [([Fr(-1) if k == j else Fr(0) for k in range(n)], Fr(0)) for j in range(n)]
    VP, dP = tight_points(consP, m, None); VQ, dQ = tight_points(consQ, n, None)
    full = frozenset(range(m + n))
    eq = [(x, y) for x, lx in VP.items() for y, ly in VQ.items() if lx | ly == full]
    nash = [(x, y) for x, y in eq if any(x) or any(y)]
    # direct definition check of each Nash equilibrium after normalisation
    for x, y in nash:
        sx, sy = sum(x), sum(y); xs = [v / sx for v in x]; ys = [v / sy for v in y]
        u1 = [sum(A[i][j] * ys[j] for j in range(n)) for i in range(m)]
        u2 = [sum(B[i][j] * xs[i] for i in range(m)) for j in range(n)]
        assert all(xs[i] == 0 or u1[i] == max(u1) for i in range(m)) and all(ys[j] == 0 or u2[j] == max(u2) for j in range(n))
    return len(VP), len(VQ), len(nash), dP or dQ
if __name__ == '__main__':
    checked = 0
    for path in sys.argv[1:]:
        A, B = read_game(path)
        vp, vq, k, deg = count(A, B); checked += 1
        print(f"{path}: |V(P)|={vp} |V(Q)|={vq} Nash equilibria={k} degenerate={deg}")
    print("games checked:", checked)
