#!/usr/bin/env python3
"""Red-team exact check of the claimed scaling symmetries (own parser in run_models.py, not the discovery code).
A diagonal map x_i -> s_i x_i, theta_j -> r_j theta_j (s, r powers of a free symbol L) maps solutions to solutions with
the same output iff f_i(s x, r theta, u) == s_i f_i(x, theta, u) and h_k(s x, r theta, u) == h_k(x, theta, u) identically.
Then every theta_j with r_j != 1 is not locally identifiable (generic unknown initial conditions, any inputs).
Includes negative controls (deliberately wrong maps must fail). Usage: rt_symmetries.py <Benchmarking_files clone>
"""
import sys
import sympy as sp
from run_models import parse_jl, parse_m
root = sys.argv[1]
L = sp.Symbol('L', positive=True)
S = sp.Symbol

def check(name, model, xs, ps, expect=True):
    states, params, inputs, f, h = model
    sub = {}
    for k, e in xs.items(): sub[S(k)] = L**e * S(k)
    for k, e in ps.items(): sub[S(k)] = L**e * S(k)
    assert all(S(k) in states for k in xs) and all(S(k) in params for k in ps), "name not in model"
    ok = True; n = 0
    for xi, fi in zip(states, f):
        si = L**xs.get(str(xi), 0)
        n += 1
        if sp.simplify(sp.together(fi.xreplace(sub) - si * fi)) != 0: ok = False
    for hk in h:
        n += 1
        if sp.simplify(sp.together(hk.xreplace(sub) - hk)) != 0: ok = False
    status = "PASS" if ok == expect else "UNEXPECTED"
    print(f"{status}: {name}: symmetry holds={ok} (expected {expect}); equations checked {n}; moved params {sorted(ps)}")
    return ok == expect

ref = parse_m(f"{root}/StrikeGoldd/z_create_JAKSTAT2.m", {'nuc': '11/40', 'cyt': '2/5'})
sij = parse_jl(f"{root}/StructuralIdentifiability/JAKSTAT2.jl")
nfk = parse_jl(f"{root}/StructuralIdentifiability/NFKB1.jl")
r = []
r.append(check("JAKSTAT2 ref t8 (EpoRCISInh)", ref, {'EpoRJAK2_CIS': 1}, {'EpoRCISInh': -1}))
five = ['EpoRJAK2', 'EpoRpJAK2', 'p1EpoRpJAK2', 'p2EpoRpJAK2', 'p12EpoRpJAK2']
r.append(check("JAKSTAT2 ref t25 (init_EpoRJAK2)", ref, {k: 1 for k in five}, {'init_EpoRJAK2': 1}))
r.append(check("JAKSTAT2 SIjl t8", sij, {'x6': 1}, {'t8': -1}))
r.append(check("JAKSTAT2 SIjl t25,t9,t12,t22,t21", sij, {f'x{i}': -1 for i in range(1, 6)},
               {'t25': 1, 't9': 2, 't12': 2, 't22': 2, 't21': 4}))
r.append(check("NFKB1 c4,k2", nfk, {'x8': 1}, {'c4': 1, 'k2': -1}))
r.append(check("NFKB1 c_1c,c_2c,c_3c (scale x15 and c_1c,c_2c)", nfk, {'x15': 1}, {'c_1c': 1, 'c_2c': 1}))
# c_3c: x15 is unobserved and appears in no other equation or output, so c_3c can be changed freely; check that claim
st, pa, ip, f, h = nfk
x15 = S('x15')
others = [fi for xi, fi in zip(st, f) if xi != x15]
print("NFKB1: x15 appears in other RHS/outputs:", any(x15 in e.free_symbols for e in others + h),
      "; c_1c,c_2c,c_3c appear outside x15':", any(S(c) in e.free_symbols for e in others + h for c in ('c_1c', 'c_2c', 'c_3c')))
# negative controls
r.append(check("NEG ctrl: ref t25 symmetry applied to SIjl text (must fail)", sij, {f'x{i}': 1 for i in range(1, 6)}, {'t25': 1}, expect=False))
r.append(check("NEG ctrl: ref, move t7 with x6 (must fail)", ref, {'EpoRJAK2_CIS': 1}, {'EpoRActJAK2': -1}, expect=False))
r.append(check("NEG ctrl: NFKB1 c4 alone (must fail)", nfk, {'x8': 1}, {'c4': 1}, expect=False))
print(f"checks: {len(r)}, all as expected: {all(r)}")
