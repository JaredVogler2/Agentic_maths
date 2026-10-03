"""Symbolic face analysis for n=4 (own derivation). Gap coordinates d_1..d_n, sum 1.
On the regime Z_{t+1} = rot(Z_t) (no new glue), the one-step map is linear in d:
  if n in Z: d' = rot(d)  (s = d_n = 0, nothing moves)
  else: d'_1 = r_{L(1)} d_n ; d'_k = d_{k-1} + (r_{L(k)} - r_{L(k-1)}) d_n  (k=2..n), r_{L(n)} = r_n = 1,
  L(i) = leader of i's cluster = max j>=i with d_i=...=d_{j-1}=0.
"""
import sympy as sp
n = 4
r1, r2, r3 = sp.symbols('r1 r2 r3', positive=True)
r = {1: r1, 2: r2, 3: r3, 4: sp.Integer(1)}

def leader(i, Z):
    j = i
    while j < n and j in Z:
        j += 1
    return j

def rot(Z): return frozenset((k % n) + 1 for k in Z)

def step_matrix(Z):
    M = sp.zeros(n, n)
    if n in Z:
        for k in range(1, n+1):
            M[(k % n), k-1] = 1  # d'_{k+1} = d_k
        return M
    M[0, n-1] = r[leader(1, Z)]
    for k in range(2, n+1):
        M[k-1, k-2] = 1
        M[k-1, n-1] += r[leader(k, Z)] - r[leader(k-1, Z)]
    return M

def composite(Z0):
    Z = Z0; M = sp.eye(n); p = 0; seq = []
    while True:
        M = step_matrix(Z) * M; seq.append(Z); Z = rot(Z); p += 1
        if Z == Z0: break
    return sp.simplify(M), p, seq

def reduced(M, Z0):
    free = [k for k in range(1, n+1) if k not in Z0]
    # tangent space: vectors supported on free coords with sum 0; basis e_f - e_last
    last = free[-1]
    basis = []
    for f in free[:-1]:
        e = sp.zeros(n, 1); e[f-1] = 1; e[last-1] = -1; basis.append(e)
    if not basis: return None
    B = sp.Matrix.hstack(*basis)
    MB = M * B
    # express MB in basis B (restricted to free coords except last)
    idx = [f-1 for f in free[:-1]]
    return sp.simplify(MB.extract(idx, list(range(len(basis)))))

classes = {'empty': frozenset(), 'one': frozenset({1}), 'adjacent': frozenset({1, 2}), 'opposite': frozenset({1, 3})}
if __name__ == '__main__':
    for name, Z0 in classes.items():
        M, p, seq = composite(Z0)
        # check M preserves face (zero coords map to zero coords)
        for k in Z0:
            assert all(sp.simplify(M[k-1, j]) == 0 for j in range(n) if (j+1) not in Z0), (name, k)
        A = reduced(M, Z0)
        lam = sp.symbols('lam')
        cp = sp.factor(A.charpoly(lam).as_expr())
        print(name, 'period', p, 'Z-seq', [sorted(z) for z in seq])
        print('   reduced linear part', A.tolist())
        print('   charpoly', cp)
