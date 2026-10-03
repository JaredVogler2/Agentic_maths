"""Part 2a: closed form of the gap on the two-valued N=7 family p = (a,a,a,a,b,b,b), a < b.
(1) E[cert tree](a,b): exact polynomial from the certificate tree verification/cert_N7_A.json (units 0-3 have p=a,
    units 4-6 have p=b), walking all 128 defect vectors with legality asserts.
(2) E[GPTA, order](a,b) for all 35 distinct value-orders (front reading), via t = 2 - qa qb + pa t(b+rest) + qa t(rest).
(3) Compare with the exact gscan values on the M=2000 grid (out/N7_pattern_4L3H_M2000.txt): does OPT equal the tree
    polynomial everywhere, and which GPTA orders attain GPTA*?"""
import json, sympy as sp
from itertools import permutations, product
from functools import lru_cache
a, b = sp.symbols('a b')
cert = json.load(open('../../verification/cert_N7_A.json'))
assert cert['p'] == ['3/10'] * 4 + ['3/8'] * 3
sym = [a] * 4 + [b] * 3

def run_tree(x):
    B, D, C = set(range(7)), set(), {}
    node, n = cert['tree'], 0
    while node is not None:
        T = set(node['test']); assert T and not (T & set(C))
        if D: assert T < D
        else: assert T <= B
        n += 1; pos = any(x[i] for i in T)
        if D:
            if pos: B |= D - T; D = set(T)
            else:
                for i in T: C[i] = 0
                D -= T
        else:
            B -= T
            if pos: D = set(T)
            else:
                for i in T: C[i] = 0
        if len(D) == 1: (i,) = D; C[i] = 1; D = set()
        node = node['pos'] if pos else node['neg']
    assert not B and not D and all(C[i] == x[i] for i in range(7))
    return n

Etree = 0
for x in product((0, 1), repeat=7):
    pr = 1
    for xi, s in zip(x, sym): pr *= s if xi else (1 - s)
    Etree += run_tree(x) * pr
Etree = sp.expand(Etree)
assert Etree.subs({a: sp.Rational(3, 10), b: sp.Rational(3, 8)}) == sp.Rational(33126821, 5120000)

@lru_cache(maxsize=None)
def t(seq):
    if len(seq) == 0: return sp.Integer(0)
    if len(seq) == 1: return sp.Integer(1)
    x, y, rest = seq[0], seq[1], seq[2:]
    # larger q tested: a < b so the 'a' unit is tested; ties: first
    if x == y or x == a: tu, ou = x, y
    else: tu, ou = y, x
    return sp.expand(2 - (1 - tu) * (1 - ou) + tu * t((ou,) + rest) + (1 - tu) * t(rest))
orders = sorted(set(permutations((a,) * 4 + (b,) * 3)), key=str)
assert len(orders) == 35
G = {o: t(o) for o in orders}
name = lambda o: ''.join('L' if s == a else 'H' for s in o)
gap_best = sp.factor(G[(a, b, a, b, a, a, b)] - Etree)
print("E[cert tree](a,b) =", Etree)
print("E[GPTA LHLHLLH](a,b) - E[tree](a,b) =", gap_best)

# compare with grid
def ev(poly, M):
    P = sp.Poly(poly, a, b); terms = [(i, j, int(c * 1)) if c.q == 1 else None for (i, j), c in zip(P.monoms(), P.coeffs())]
    assert all(terms)
    return lambda ka, kb: sum(c * ka**i * kb**j * M**(7 - i - j) for i, j, c in terms)
M = 2000
ft = ev(Etree, M); fg = {o: ev(G[o], M) for o in orders}
n = n_tree = 0; argcount = {}
import gzip
for ln in gzip.open('out/N7_pattern_4L3H_M2000.txt.gz', 'rt'):
    tk = ln.split(); ks = list(map(int, tk[2:9]))
    if ks.count(ks[0]) != 4: continue
    ka, kb = ks[0], ks[-1]; assert ka < kb
    o_, g_, ad_, gap_ = (int(z) for z in tk[9:13]); n += 1
    if ft(ka, kb) == o_: n_tree += 1
    vals = {o: fg[o](ka, kb) for o in orders}
    assert min(vals.values()) == g_
    for o in orders:
        if vals[o] == g_: argcount[name(o)] = argcount.get(name(o), 0) + 1
print(f"grid points (a<b, 4 low + 3 high, M=2000) checked: {n}; OPT == E[cert tree] polynomial at {n_tree} of them")
print("GPTA orders attaining GPTA* (count of grid points):", argcount)
