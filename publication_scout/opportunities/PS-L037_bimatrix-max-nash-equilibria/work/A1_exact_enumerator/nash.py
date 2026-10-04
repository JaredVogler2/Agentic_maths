"""Exact Nash-equilibrium enumeration for bimatrix games (A,B), payoffs as Fractions.
Implementation 1 (support_enum): from the definition. For nondegenerate games equilibria have equal-size supports
I (rows), J (cols); solve x_I with B[I,J]^T x = v 1, sum x = 1; y_J with A[I,J] y = u 1, sum y = 1; require x,y > 0
on supports and no pure strategy outside the support doing strictly better.
Implementation 2 (vertex_enum): enumerate all vertices of P={x>=0, B^T x<=1} and Q={y>=0, A y<=1} by solving every
d-subset (resp. n-subset) of the d+n constraints as equalities, keep feasible ones, and match completely labelled pairs.
(Requires positive payoffs so that P,Q are bounded polytopes; the shift used is recorded.)
Nondegeneracy check (nondegenerate): no point of P has more than d tight constraints and no point of Q more than n,
checked exactly on every (d+1)- resp. (n+1)-subset of constraints (affine solution set intersected with the polytope,
via exact LP-free test: the system must be inconsistent, or have a unique solution outside the polytope; a
positive-dimensional solution set is reported as UNDECIDED)."""
from fractions import Fraction as F
from itertools import combinations

def solve(M, rhs):
    """Exact Gaussian elimination. Returns (status, x): status 'unique', 'none', or 'multi'."""
    n = len(M[0]); m = len(M)
    R = [list(map(F, M[i])) + [F(rhs[i])] for i in range(m)]
    piv = []; r = 0
    for c in range(n):
        p = next((i for i in range(r, m) if R[i][c] != 0), None)
        if p is None: continue
        R[r], R[p] = R[p], R[r]
        pv = R[r][c]; R[r] = [v / pv for v in R[r]]
        for i in range(m):
            if i != r and R[i][c] != 0:
                f = R[i][c]; R[i] = [a - f * b for a, b in zip(R[i], R[r])]
        piv.append(c); r += 1
        if r == m: break
    for i in range(r, m):
        if R[i][n] != 0: return 'none', None
    if len(piv) < n: return 'multi', None
    x = [F(0)] * n
    for i, c in enumerate(piv): x[c] = R[i][n]
    return 'unique', x

def support_enum(A, B):
    d, n = len(A), len(A[0]); eqs = []
    for k in range(1, min(d, n) + 1):
        for I in combinations(range(d), k):
            for J in combinations(range(n), k):
                # x on I: for j in J: sum_i x_i B[i][j] - v = 0 ; sum x = 1
                M = [[B[i][j] for i in I] + [-1] for j in J] + [[1] * k + [0]]
                st, sx = solve(M, [0] * k + [1])
                if st != 'unique': continue
                x = sx[:k]; v = sx[k]
                if any(t <= 0 for t in x): continue
                M = [[A[i][j] for j in J] + [-1] for i in I] + [[1] * k + [0]]
                st, sy = solve(M, [0] * k + [1])
                if st != 'unique': continue
                y = sy[:k]; u = sy[k]
                if any(t <= 0 for t in y): continue
                X = [F(0)] * d; Y = [F(0)] * n
                for a, i in enumerate(I): X[i] = x[a]
                for a, j in enumerate(J): Y[j] = y[a]
                # best-response conditions
                if any(sum(X[i] * B[i][j] for i in range(d)) > v for j in range(n)): continue
                if any(sum(A[i][j] * Y[j] for j in range(n)) > u for i in range(d)): continue
                eqs.append((tuple(X), tuple(Y)))
    return eqs

def shift_pos(A, B):
    m = min(min(min(r) for r in A), min(min(r) for r in B))
    s = F(1) - m if m <= 0 else F(0)
    return [[a + s for a in r] for r in A], [[b + s for b in r] for r in B], s

def poly_constraints(A, B):
    """P: x in R^d, constraints k=0..d-1: x_k>=0 (label k); k=d+j: (B^T x)_j <= 1 (label d+j).
       Q: y in R^n, constraints k<d: (A y)_k <= 1 (label k); k=d+j: y_j >= 0 (label d+j).
       Each constraint as (row, rhs) for the equality 'row . z = rhs', and a feasibility test."""
    d, n = len(A), len(A[0])
    P = [([F(1) if t == k else F(0) for t in range(d)], F(0)) for k in range(d)] + \
        [([B[i][j] for i in range(d)], F(1)) for j in range(n)]
    Q = [([A[k][j] for j in range(n)], F(1)) for k in range(d)] + \
        [([F(1) if t == j else F(0) for t in range(n)], F(0)) for j in range(n)]
    return P, Q

def labels_of(z, cons, kind, d):
    """tight labels and feasibility for point z; kind 'P' or 'Q'."""
    tight = set(); feas = True
    for k, (row, rhs) in enumerate(cons):
        val = sum(a * b for a, b in zip(row, z))
        nonneg = (kind == 'P' and k < d) or (kind == 'Q' and k >= d)
        if nonneg:
            if val < 0: feas = False
            elif val == 0: tight.add(k)
        else:
            if val > 1: feas = False
            elif val == 1: tight.add(k)
    return feas, tight

def vertices(cons, dim, kind, d):
    V = {}
    for S in combinations(range(len(cons)), dim):
        st, z = solve([cons[k][0] for k in S], [cons[k][1] for k in S])
        if st != 'unique': continue
        feas, tight = labels_of(z, cons, kind, d)
        if feas: V[tuple(z)] = frozenset(tight)
    return V

def vertex_enum(A, B):
    A2, B2, s = shift_pos(A, B)
    d, n = len(A), len(A[0])
    P, Q = poly_constraints(A2, B2)
    VP = vertices(P, d, 'P', d); VQ = vertices(Q, n, 'Q', d)
    full = frozenset(range(d + n))
    byl = {}
    for y, L in VQ.items(): byl.setdefault(L, []).append(y)
    eqs = []
    for x, L in VP.items():
        for y in byl.get(full - L, []):
            if all(t == 0 for t in x) and all(t == 0 for t in y): continue
            sx = sum(x); sy = sum(y)
            eqs.append((tuple(t / sx for t in x), tuple(t / sy for t in y)))
    return eqs, len(VP), len(VQ)

def nondegenerate(A, B):
    """Return (True/False/None, n_subsets_checked). None = undecided (positive-dimensional tight set)."""
    A2, B2, s = shift_pos(A, B)
    d, n = len(A), len(A[0])
    P, Q = poly_constraints(A2, B2)
    checked = 0; undecided = False
    for cons, dim, kind in ((P, d, 'P'), (Q, n, 'Q')):
        for S in combinations(range(d + n), dim + 1):
            checked += 1
            st, z = solve([cons[k][0] for k in S], [cons[k][1] for k in S])
            if st == 'none': continue
            if st == 'multi': undecided = True; continue
            feas, _ = labels_of(z, cons, kind, d)
            if feas: return False, checked
    return (None if undecided else True), checked
