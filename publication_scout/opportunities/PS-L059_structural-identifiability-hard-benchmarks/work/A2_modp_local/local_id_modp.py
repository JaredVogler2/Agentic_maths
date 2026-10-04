#!/usr/bin/env python3
"""Independent local structural identifiability test (Sedoglavic-style generic-rank test), PS-L059.

Method: the output Taylor coefficients y_j^{(k)}(0), k < N, are computed as truncated power series in t over
Z/pZ with forward-mode first-order derivatives (dual numbers) w.r.t. all unknown parameters and all unknown
initial conditions, at a random point (parameters, initial conditions, input Taylor coefficients) mod p.
J = d(output coefficients)/d(theta, x0). Parameter theta_i is reported locally identifiable at the point iff
rank([J; e_i]) == rank(J) (e_i in the row space of J).  Exact modular arithmetic; no floating point.

Error model: rank mod p at a random point <= generic rank over Q, with equality except on a proper Zariski-closed
set (probability of a bad point is bounded by Schwartz-Zippel, not computed here). A wrong answer requires an
unlucky point/prime; we therefore run >= 2 independent (seed, prime) pairs and require agreement.

Input: a StructuralIdentifiability.jl @ODEmodel file (parsed with sympy; '(t)' stripped).  Inputs = symbols
starting with 'u'.  Usage: python3 local_id_modp.py MODEL.jl [--N 60] [--seeds 1 2] [--fix name=value ...]
"""
import re, sys, argparse, random, json, time
import numpy as np
import sympy as sp

PRIMES = [33554393, 33554383, 33554371]  # primes < 2^25 (checked with sympy.isprime at runtime)


def parse_model(path):
    s = open(path).read()
    m = re.search(r'@ODEmodel\((.*)\n\)', s, re.S)
    body = m.group(1)
    body = re.sub(r'#.*', '', body)
    eqs = [e.strip() for e in re.split(r',\s*\n', body) if e.strip()]
    states, rhs, outs, ofun = [], {}, [], {}
    for e in eqs:
        e = e.rstrip(',')
        lhs, r = e.split('=', 1)
        lhs = lhs.strip()
        r = r.replace('(t)', '')
        mm = re.match(r"(\w+)'\(t\)", lhs)
        if mm:
            states.append(mm.group(1)); rhs[mm.group(1)] = r
        else:
            name = re.match(r"(\w+)\(t\)", lhs).group(1)
            outs.append(name); ofun[name] = r
    return states, rhs, outs, ofun


class Jet:
    """truncated series in t (length N) with first-order dual part of dimension D, entries mod p"""
    __slots__ = ('v', 'g')
    N = D = P = None

    def __init__(self, v, g):
        self.v, self.g = v, g

    @classmethod
    def const(cls, c):
        v = np.zeros(cls.N, dtype=np.int64); v[0] = c % cls.P
        return cls(v, np.zeros((cls.N, cls.D), dtype=np.int64))

    @staticmethod
    def toep(a):
        N = len(a)
        T = np.zeros((N, N), dtype=np.int64)
        for k in range(N):
            T[k:, k] = a[:N - k]
        return T

    def __add__(self, o):
        o = _j(o); return Jet((self.v + o.v) % Jet.P, (self.g + o.g) % Jet.P)
    __radd__ = __add__

    def __neg__(self):
        return Jet((-self.v) % Jet.P, (-self.g) % Jet.P)

    def __sub__(self, o):
        return self + (-_j(o))

    def __rsub__(self, o):
        return _j(o) + (-self)

    def __mul__(self, o):
        o = _j(o); P = Jet.P
        v = np.convolve(self.v, o.v)[:Jet.N] % P
        g = (Jet.toep(self.v) @ o.g % P + Jet.toep(o.v) @ self.g % P) % P
        return Jet(v, g)
    __rmul__ = __mul__

    def inv(self):
        P, N = Jet.P, Jet.N
        a = self.v
        if a[0] % P == 0:
            raise ZeroDivisionError('series with zero constant term (unlucky point)')
        a0i = pow(int(a[0]), P - 2, P)
        b = [0] * N; b[0] = a0i
        al = [int(x) for x in a]
        for k in range(1, N):
            s = 0
            for j in range(1, k + 1):
                s += al[j] * b[k - j]
            b[k] = (-a0i * (s % P)) % P
        b = np.array(b, dtype=np.int64)
        b2 = np.convolve(b, b)[:N] % P
        g = (-(Jet.toep(b2) @ self.g % P)) % P
        return Jet(b, g)

    def __truediv__(self, o):
        return self * _j(o).inv()

    def __rtruediv__(self, o):
        return _j(o) * self.inv()

    def __pow__(self, e):
        assert isinstance(e, int) and e >= 0
        r = Jet.const(1)
        for _ in range(e):
            r = r * self
        return r


def _j(o):
    return o if isinstance(o, Jet) else Jet.const(o)


def ev(expr, env):
    """evaluate a sympy expression on Jets / ints mod P"""
    P = Jet.P
    if expr.is_Symbol:
        return env[expr.name]
    if expr.is_Integer:
        return int(expr) % P
    if expr.is_Rational:
        return int(expr.p) * pow(int(expr.q) % P, P - 2, P) % P
    if expr.is_Add:
        r = 0
        for a in expr.args:
            r = _add(r, ev(a, env))
        return r
    if expr.is_Mul:
        r = 1
        for a in expr.args:
            r = _mul(r, ev(a, env))
        return r
    if expr.is_Pow:
        b, e = expr.args
        assert e.is_Integer, expr
        e = int(e); bb = ev(b, env)
        if isinstance(bb, Jet):
            return bb ** e if e >= 0 else (bb ** (-e)).inv()
        return pow(bb, e, P) if e >= 0 else pow(pow(bb, -e, P), P - 2, P)
    raise ValueError('unsupported: %s' % expr)


def _add(a, b):
    if isinstance(a, Jet) or isinstance(b, Jet):
        return _j(a) + b
    return (a + b) % Jet.P


def _mul(a, b):
    if isinstance(a, Jet) or isinstance(b, Jet):
        return _j(a) * b
    return a * b % Jet.P


def rank_mod(M, P):
    M = M.copy() % P
    r = 0; rows, cols = M.shape
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if M[i, c] != 0:
                piv = i; break
        if piv is None:
            continue
        M[[r, piv]] = M[[piv, r]]
        inv = pow(int(M[r, c]), P - 2, P)
        M[r] = M[r] * inv % P
        nz = np.nonzero(M[:, c])[0]
        for i in nz:
            if i != r:
                M[i] = (M[i] - M[i, c] * M[r]) % P
        r += 1
        if r == rows:
            break
    return r


def run(path, N, seed, P, fix=None, extra_known=(), return_J=False):
    states, rhs, outs, ofun = parse_model(path)
    syms = set()
    rexp = {}
    loc = {}
    for k, r in list(rhs.items()) + list(ofun.items()):
        e = sp.sympify(r, locals=loc)
        rexp[k] = e
        syms |= {s.name for s in e.free_symbols}
    inputs = sorted([s for s in syms if re.match(r'^u\d*$', s)])
    params = sorted([s for s in syms if s not in states and s not in inputs])
    fix = fix or {}
    params = [q for q in params if q not in fix]
    unknowns = params + [x + '(0)' for x in states]
    if not N:
        N = len(states) + len(params) + 2  # derivative orders up to n + l suffice for the generic rank
    Jet.N, Jet.D, Jet.P = N, len(unknowns), P
    rng = random.Random(seed)
    env = {}
    for i, q in enumerate(params):
        j = Jet.const(rng.randrange(1, P)); j.g[0, i] = 1; env[q] = j
    for q, val in fix.items():
        env[q] = Jet.const(val)
    for u in inputs:
        v = np.array([rng.randrange(P) for _ in range(N)], dtype=np.int64)
        env[u] = Jet(v, np.zeros((N, Jet.D), dtype=np.int64))
    # state series: coefficient 0 = random IC with unit dual part
    X = {}
    for i, x in enumerate(states):
        v = np.zeros(N, dtype=np.int64); v[0] = rng.randrange(1, P)
        g = np.zeros((N, Jet.D), dtype=np.int64); g[0, len(params) + i] = 1
        X[x] = Jet(v, g)
    invk = [0] + [pow(k, P - 2, P) for k in range(1, N + 1)]
    for k in range(N - 1):
        env.update(X)
        F = {x: _j(ev(rexp[x], env)) for x in states}
        for x in states:
            X[x].v[k + 1] = F[x].v[k] * invk[k + 1] % P
            X[x].g[k + 1] = F[x].g[k] * invk[k + 1] % P
    env.update(X)
    rows = []
    for y in outs:
        Y = _j(ev(rexp[y], env))
        rows.append(Y.g)
    J = np.vstack(rows) % P
    rJ = rank_mod(J, P)
    verdict = {}
    for i, q in enumerate(unknowns):
        e = np.zeros((1, Jet.D), dtype=np.int64); e[0, i] = 1
        verdict[q] = (rank_mod(np.vstack([J, e]), P) == rJ)
    if return_J:
        return J, unknowns, env, X
    return dict(model=path, N=N, seed=seed, prime=P, n_params=len(params), n_states=len(states),
                n_outputs=len(outs), inputs=inputs, rank=rJ, n_unknowns=Jet.D, verdict=verdict,
                params=params)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('model'); ap.add_argument('--N', type=int, default=0)
    ap.add_argument('--seeds', type=int, nargs='+', default=[1, 2])
    ap.add_argument('--fix', nargs='*', default=[])
    ap.add_argument('--json', default='')
    a = ap.parse_args()
    for P in PRIMES:
        assert sp.isprime(P)
    fix = {}
    for f in a.fix:
        k, v = f.split('='); fix[k] = int(sp.Rational(v).p * pow(int(sp.Rational(v).q), PRIMES[0] - 2, PRIMES[0]))
    results = []
    for s, P in zip(a.seeds, PRIMES):
        st, rh, ou, of = parse_model(a.model)
        N = a.N
        t0 = time.time()
        r = run(a.model, N, s, P, fix)
        r['seconds'] = round(time.time() - t0, 1)
        results.append(r)
        nonid = [q for q, v in r['verdict'].items() if not v and not q.endswith('(0)')]
        print(f"[{a.model}] seed={s} p={P} N={r['N']} unknowns={r['n_unknowns']} rank={r['rank']} "
              f"params={r['n_params']} -> locally NON-identifiable params: {nonid}  ({r['seconds']} s)")
    agree = all(r['verdict'] == results[0]['verdict'] for r in results)
    print('objects checked: %d unknowns x %d runs; runs agree: %s' % (results[0]['n_unknowns'], len(results), agree))
    if a.json:
        json.dump(results, open(a.json, 'w'), indent=1)
