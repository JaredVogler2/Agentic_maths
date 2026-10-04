"""Construct d x n games from dual cyclic polytopes P=C_d(N)^Delta, Q=C_n(N)^Delta (N=d+n), Q labelled by the swap
permutation pi (eq. (10) of arXiv:2609.24878; for odd N the last label is fixed, eq. (14)), via the affine
transformation of von Stengel (1999, Prop. 2.1) at the artificial pair (P-vertex on facets 1..d, Q-vertex on facets
d+1..N). Exact rationals. Moment curve points t_i = i (i=1..N), centre = vertex barycentre."""
from fractions import Fraction as F
from nash import solve

def swap(N):
    p = []
    for i in range(1, N + 1):
        if N % 2 == 1 and i == N: p.append(i)
        else: p.append(i + 1 if i % 2 == 1 else i - 1)
    return p  # p[i-1] = label of facet i

def dual_cyclic(dim, N, ts=None):
    ts = ts or [F(i) for i in range(1, N + 1)]
    pts = [[t ** e for e in range(1, dim + 1)] for t in ts]
    c = [sum(p[e] for p in pts) / N for e in range(dim)]
    return [[p[e] - c[e] for e in range(dim)] for p in pts]  # facet normals a_i: a_i . z <= 1

def transform(normals, S, others):
    """normals: facet rows; S: list of facet indices tight at the chosen vertex (become coordinates >= 0, in order);
    others: facet indices in order -> constraints g . x <= 1. Returns list of g (one per 'others')."""
    dim = len(normals[0])
    AS = [normals[k] for k in S]
    # z0 solves AS z = 1 ; z = z0 - AS^{-1} x  ->  a_j.z = a_j.z0 - (a_j AS^{-1}) x
    st, z0 = solve(AS, [1] * dim); assert st == 'unique'
    # w_j = a_j AS^{-1}  <=> AS^T w_j = a_j
    ASt = [[AS[r][c] for r in range(dim)] for c in range(dim)]
    G = []
    for j in others:
        a = normals[j]
        st, w = solve(ASt, a); assert st == 'unique'
        r = 1 - sum(x * y for x, y in zip(a, z0)); assert r > 0, "vertex not strictly inside other facet"
        G.append([-wi / r for wi in w])
    return G

def cyclic_game(d, n, perm=None):
    N = d + n
    lab = perm or swap(N)              # lab[i] = label (1-based) of Q facet i (0-based position)
    pos = {lab[i]: i for i in range(N)}  # label -> Q facet position
    Pn = dual_cyclic(d, N); Qn = dual_cyclic(n, N)
    # P: facets 0..d-1 tight at artificial vertex (labels 1..d), others labels d+1..N -> B columns
    Gp = transform(Pn, list(range(d)), list(range(d, N)))
    B = [[Gp[j][i] for j in range(n)] for i in range(d)]
    # Q: tight facets = positions of labels d+1..N (player 2 strategies), others = labels 1..d -> rows of A
    S = [pos[d + 1 + j] for j in range(n)]
    Gq = transform(Qn, S, [pos[k + 1] for k in range(d)])
    A = [Gq[i] for i in range(d)]
    return A, B
