#!/usr/bin/env python3
"""PS-L059: exact check of explicit output-preserving symmetries that prove the NON-identifiability claims
(a) NFkB 1: x8 -> L*x8, c4 -> L*c4, k2 -> k2/L  (c4, k2 non-identifiable); x15 feeds nothing and is unobserved, so
    c_1c, c_2c, c_3c are non-identifiable (any change of them only changes x15).
(b) JAK-STAT 2 reference (STRIKE-GOLDD): x6 -> L*x6, t8 -> t8/L (t8 non-id); and x1..x5 -> L*x_i, t25 -> L*t25,
    with t9, t12, t21, t22 unchanged? -- checked below by substitution: a symmetry is valid iff the transformed vector
    field equals the pushed-forward one and outputs are unchanged.
A symmetry (x -> phi(x), theta -> theta') is verified by checking f(phi(x), theta') == J_phi f(x, theta) and
h(phi(x), theta') == h(x, theta) symbolically (exact)."""
import sys, sympy as sp
sys.path.insert(0, 'work/A2_modp_local'); from local_id_modp import parse_model
L = sp.Symbol('L', positive=True)

def check(path, xmap, pmap, label):
    st, rh, ou, of = parse_model(path)
    f = {k: sp.sympify(v) for k, v in rh.items()}; h = [sp.sympify(of[o]) for o in ou]
    sub = {sp.Symbol(k): v for k, v in {**xmap, **pmap}.items()}
    ok = True
    for x in st:
        X = sp.Symbol(x)
        phi = xmap.get(x, X)
        lhs = f[x].subs(sub, simultaneous=True)
        rhs = sp.diff(phi, X) * f[x]   # phi is diagonal (x_i -> c*x_i)
        if sp.simplify(lhs - rhs) != 0:
            ok = False; print('  RHS', x, 'NOT invariant')
    for i, e in enumerate(h):
        if sp.simplify(e.subs(sub, simultaneous=True) - e) != 0:
            ok = False; print('  output', i + 1, 'NOT invariant')
    print('%s: %d RHS + %d outputs checked; symmetry valid: %s' % (label, len(st), len(h), ok))
    return ok

S = sp.Symbol
r = []
r.append(check('work/models/NFKB1.jl', {'x8': L * S('x8')}, {'c4': L * S('c4'), 'k2': S('k2') / L}, 'NFkB1 scaling (x8, c4, k2)'))
r.append(check('work/models/NFKB1.jl', {'x15': L * S('x15')}, {'c_1c': L * S('c_1c'), 'c_2c': L * S('c_2c')}, 'NFkB1 x15 scaling (c_1c, c_2c)'))
st, rh, ou, of = parse_model('work/models/NFKB1.jl')
occ = [k for k, v in list(rh.items()) + list(of.items()) if k != 'x15' and ({'x15', 'c_1c', 'c_2c', 'c_3c'} & {q.name for q in sp.sympify(v).free_symbols})]
print('NFkB1: equations/outputs other than x15\' that involve x15, c_1c, c_2c or c_3c:', occ, '(empty => these 3 parameters cannot affect y)')
r.append(occ == [])
r.append(check('work/models/JAKSTAT2_reference_from_STRIKEGOLDD.jl', {'x6': L * S('x6')}, {'t8': S('t8') / L}, 'JAK-STAT2 ref (x6, t8)'))
r.append(check('work/models/JAKSTAT2_reference_from_STRIKEGOLDD.jl', {**{'x%d' % i: L * S('x%d' % i) for i in range(1, 6)}},
               {'t25': L * S('t25'), 't21': S('t21'), 't10': S('t10')}, 'JAK-STAT2 ref (x1..x5, t25)'))
r.append(check('work/models/JAKSTAT2.jl', {'x6': L * S('x6')}, {'t8': S('t8') / L}, 'JAK-STAT2 SI.jl text (x6, t8)'))
r.append(check('work/models/JAKSTAT2.jl', {**{'x%d' % i: S('x%d' % i) / L for i in range(1, 6)}},
               {'t25': L * S('t25'), 't9': L**2 * S('t9'), 't12': L**2 * S('t12'), 't22': L**2 * S('t22'), 't21': L**4 * S('t21')},
               'JAK-STAT2 SI.jl text (x1..x5 -> x/L, t25 -> L t25, t9,t12,t22 -> L^2, t21 -> L^4)'))
print('all symmetries valid:', all(r))

# (c) A. thaliana original model (symbolic exponent a, positive symbols): three scaling symmetries
pos = {n: sp.Symbol(n, positive=True) for n in 'x1 x2 x3 x4 x5 x6 x7 a g1 g2 k1 k2 k3 k4 k5 k6 k7 m1 m2 m3 m4 m5 m6 m7 n1 n2 p1 p2 p3 q1 q2 r1 r2 r3 r4 u1'.split()}
def check_pos(xmap, pmap, label):
    st, rh, ou, of = parse_model('work/models/Arabidopsis_original_for_sympy.jl')
    f = {k: sp.sympify(v, locals=pos) for k, v in rh.items()}; h = [sp.sympify(of[o], locals=pos) for o in ou]
    sub = {pos[k]: v for k, v in {**xmap, **pmap}.items()}
    ok = True
    for x in st:
        X = pos[x]; phi = xmap.get(x, X)
        d = sp.simplify(sp.powsimp(sp.expand_power_base(f[x].subs(sub, simultaneous=True) - sp.diff(phi, X) * f[x], force=True), force=True))
        if d != 0: ok = False; print('  RHS', x, 'NOT invariant:', d)
    for i, e in enumerate(h):
        if sp.simplify(e.subs(sub, simultaneous=True) - e) != 0: ok = False; print('  output', i + 1, 'NOT invariant')
    print('%s: %d RHS + %d outputs checked; symmetry valid: %s' % (label, len(st), len(h), ok)); return ok
Lp = sp.Symbol('L', positive=True); P_ = pos
ra = [check_pos({'x2': Lp * P_['x2'], 'x3': Lp * P_['x3']}, {k: Lp * P_[k] for k in ['g2', 'p1', 'm2', 'k2', 'm3', 'k3']}, 'A.thaliana scaling 1 (x2, x3; g2, p1, m2, k2, m3, k3)'),
      check_pos({'x5': Lp * P_['x5'], 'x6': Lp * P_['x6']}, {k: Lp * P_[k] for k in ['g1', 'p2', 'm5', 'k5', 'm6', 'k6']}, 'A.thaliana scaling 2 (x5, x6; g1, p2, m5, k5, m6, k6)'),
      check_pos({'x7': Lp * P_['x7']}, {'q1': P_['q1'] / Lp, 'p3': Lp * P_['p3'], 'm7': Lp * P_['m7'], 'k7': Lp * P_['k7']}, 'A.thaliana scaling 3 (x7; q1, p3, m7, k7)')]
print('all A. thaliana symmetries valid:', all(ra))
