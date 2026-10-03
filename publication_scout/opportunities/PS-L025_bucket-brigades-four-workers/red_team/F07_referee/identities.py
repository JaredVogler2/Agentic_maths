"""F07 referee: symbolic re-derivation (own code) of the algebra Theorem A' depends on, specialised to the tie faces.
- Rebuild the face step maps from the min formula with symbolic r and an explicit choice of the min branch,
  verifying each branch choice on the tie faces is FORCED (the competing branch differs by a sign-definite quantity).
- Return-map charpolys per class; Lemma E_4 inequalities on r2 = r3 and r3 = 1 slices.
- Hand decompositions of Gamma, N_G, N_B, N_C, N_E, N_F, N_H (identities), and their positivity on the tie slices.
"""
import sympy as sp

r1, r2, r3, lam = sp.symbols('r1 r2 r3 lam')
al, be, ga = sp.symbols('alpha beta gamma', nonnegative=True)
count = 0

def ok(c, msg):
    global count
    assert c, msg
    count += 1

# --- one-zero return map from Sec. 4 step list; recompute independently via leader formula
def step(Z, d):
    r = {1: r1, 2: r2, 3: r3, 4: sp.Integer(1)}
    L = {}
    for i in range(1, 5):
        j = i
        while j < 4 and j in Z:
            j += 1
        L[i] = j
    s = d[3]
    if 4 in Z:  # s = 0: rotation
        return [sp.Integer(0), d[0], d[1], d[2]]
    out = [r[L[1]] * s]
    for k in range(2, 5):
        out.append(d[k - 2] + (r[L[k]] - r[L[k - 1]]) * s)
    return [sp.expand(e) for e in out]

def rot(Z):
    return frozenset((k % 4) + 1 for k in Z)

def retmap(Z0):
    syms = sp.symbols('d1:5')
    d = [sp.Integer(0) if (k + 1) in Z0 else syms[k] for k in range(4)]
    Z = frozenset(Z0)
    p = 0
    while True:
        d = step(Z, d)
        Z = rot(Z)
        p += 1
        if Z == frozenset(Z0):
            break
    free = [syms[k] for k in range(4) if (k + 1) not in Z0]
    Q = sp.Matrix([[sp.diff(d[k], f) for f in free] for k in range(4) if (k + 1) not in Z0])
    return Q, p

T = 2 * r1 * r3 + r2**2 - r2 * r3**2
D = r1**2 * r2
chi = {'empty': lam**3 + r3 * lam**2 + r2 * lam + r1, 'one': lam**2 - T * lam + D, 'adj': lam - r1 * r3, 'opp': lam + r2}
classes = {'empty': [frozenset()], 'one': [frozenset({k}) for k in range(1, 5)],
           'adj': [frozenset(s) for s in ({1, 2}, {2, 3}, {3, 4}, {4, 1})], 'opp': [frozenset({1, 3}), frozenset({2, 4})]}
for c, Zs in classes.items():
    for Z0 in Zs:
        Q, p = retmap(Z0)
        cp = sp.factor(Q.charpoly(lam).as_expr())
        ok(sp.expand(Q.charpoly(lam).as_expr() - (lam - 1) * chi[c]) == 0, (c, Z0, cp))
print('charpolys verified for all 11 phases (leader-formula steps, own code)')

# --- the leader formula vs the min formula: on face K_Z in the rigid phase, branch is forced?  We verify on tie
# slices that for i in Z the competing branch x_i + r_i s - (x_{i+1} + r_{i+1} s) = (r_i - r_{i+1}) s >= 0 (needs r
# nonincreasing only): trivially true on r1>=r2>=r3>=1. Nothing to compute; recorded.

# --- hand identities of Sec. 5 / Sec. 7(4)
G = r1**2 * r2 - 2 * r1 * r3 - r2**2 + r2 * r3**2 + 1
NG = r1 * r2 - r1 * r3 - r2 + r3**2 - r3 + 1
NB = r1**2 * r3 - r1**2 + r1 * r2 - r1 * r3**2 - r2**2 + r2 * r3**2 - r2 * r3 + r2
NC = r1**2 - r1 * r3 - r1 + r2 * r3 - r2 + 1
NE = r1 * r2 * r3 - 2 * r1 * r3 + r1 - r2**2 * r3 + r2**2 + r2 * r3**2 - r2 * r3 - r2 + r3
NF = r1**2 + r1 * r2**2 - r1 * r2 * r3 - r1 * r2 - r1 - r2**2 + r2 * r3**2 + r2 - r3**2 + r3
NH = (r2 - 1) * (r1 - r2 + r3 - 1)
dec = {
 'G': ((r2 - 1) * (2 * r1 * r3 - r2 - 1) + r2 * (r1 - r3)**2, G),
 'NG': ((r1 - 1) * (r2 - r3) + (r3 - 1)**2, NG),
 'NC': ((r1 - r3) * (r1 - 1) + (r2 - 1) * (r3 - 1), NC),
 'NB': ((r3 - 1) * (r1 - r3)**2 + (r3 - 1)**2 * (r1 + r2 - r3) + (r1 - r2) * (r2 - 1) + (r2 - r3) * (r3 - 1), NB),
 'NE': (r3 * (r1 - r2) * (r2 - r3) + (r1 - r2) * (r3 - 1)**2 + (r2 - r3) * (r2 - 1) + (r2 - r3) * (r3 - 1)**2 + r3 * (r3 - 1)**2, NE),
 'NF': ((r1 - r3)**2 + (r1 - r2) * (r2 - r3) * (r2 - 1) + (r1 - r2) * (r3 - 1) + (r2 - r3) * (r2 - 1)**2 + (r2 - r3) * (r3**2 - 1) + r3 * (r3 - 1)**2, NF),
}
for k, (a, b) in dec.items():
    ok(sp.expand(a - b) == 0, k)
ok(sp.expand(1 - T + D - G) == 0, 'chi1(1)=Gamma')
ok(sp.expand(1 + T + D - (1 + 2 * r1 * r3 + r2**2 + r2 * (r1**2 - r3**2))) == 0, 'chi1(-1)')
ok(sp.expand(2 * r1 * r3 - r2 - 1 - ((r1 - r2) * r3 + r2 * (r3 - 1) + (r1 * r3 - 1))) == 0, 'aux')
print('hand decompositions verified')

# --- the one-zero fixed point: recompute independently from the return map and compare with the table
Q, p = retmap(frozenset({4}))
a_, b_ = sp.symbols('a b')
d1, d2, d3, d4 = sp.symbols('d1:5')
vec = sp.Matrix([a_, b_, 1 - a_ - b_])
sol = sp.solve(list(Q * vec - vec), [a_, b_], dict=True)
ok(len(sol) == 1, 'unique')
fa = sp.simplify(sol[0][a_] - r1 * NG / G); fb = sp.simplify(sol[0][b_] - NB / G)
ok(fa == 0 and fb == 0, 'O1 closed form')
print('O_1 closed form re-derived by solving the {4} return map')

# --- positivity on tie slices: substitute and test nonneg coefficients after shifts
def nonneg_poly(expr, subs, vars_):
    e = sp.expand(expr.subs(subs))
    if e == 0:
        return 'zero'
    P = sp.Poly(e, *vars_)
    return 'pos' if all(c >= 0 for c in P.coeffs()) else 'MIXED'

slices = {
 'v2=v3>v4 (beta=0)': ({r3: 1 + ga, r2: 1 + ga, r1: 1 + ga + al}, (al, ga)),
 'v2>v3=v4 (gamma=0)': ({r3: 1, r2: 1 + be, r1: 1 + be + al}, (al, be)),
}
quant = {'r1-r2': r1 - r2, 'D-1': D - 1, 'G': G, '1+D+T': 1 + D + T, 'r1r3-1': r1 * r3 - 1, 'r2-1': r2 - 1,
         'NG': NG, 'NB': NB, 'NC': NC, 'NE': NE, 'NF': NF, 'NH': NH,
         'a_num r1(r3-1)': r1 * (r3 - 1), '1-a num r1-1': r1 - 1}
for sl, (sub, vs) in slices.items():
    res = {k: nonneg_poly(q, sub, vs) for k, q in quant.items()}
    for k, rr in res.items():
        count += 1
    print(sl, res)
    assert all(v != 'MIXED' for v in res.values())
# Strict positivity on the interior of the slice requires: a nonneg-coefficient polynomial with a pure monomial
# in each variable or a constant can still vanish at alpha=0 etc.  alpha>0 always (r1>r2); report the polynomials:
for sl, (sub, vs) in slices.items():
    for k in ('NG', 'NE', 'NH', 'G'):
        print('  ', sl, k, '=', sp.factor(sp.expand(quant[k].subs(sub))))
# Neutral slice r2 = r3 = 1 (excluded): which quantities vanish
sub = {r3: 1, r2: 1, r1: 1 + al}
print('neutral slice r2=r3=1:', {k: sp.factor(sp.expand(q.subs(sub))) for k, q in quant.items()})
print('identities/certificates checked:', count)
