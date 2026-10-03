#!/usr/bin/env python3
"""Red-team independent local identifiability test (written from the definition, without reading
work/A2_modp_local/local_id_modp.py).

Method (Sedoglavic-style generic rank test): unknowns z = (theta, x(0)). Pick random theta, x(0) and random input
Taylor coefficients in GF(p). Solve x' = f(x, theta, u) as a truncated power series in t over GF(p), carrying forward-mode
first derivatives w.r.t. every unknown (jets of shape (1+m, N)). The Jacobian J of the output Taylor coefficients
y_j^{(k)}(0), k < K, w.r.t. z is formed; theta_i is locally identifiable (generically) iff
rank(J) > rank(J with column i removed). All arithmetic is int64 with operands < p < 2^24 and series length <= 64,
so every intermediate sum is < 64 * 2^48 < 2^63 (checked by an assertion on p and N).

Usage: rt_localid.py <model-spec-python-module-function> ...  (see run_models.py)
"""
import random
import numpy as np
import sympy as sp


def inv_mod(a, p):
    return pow(int(a), p - 2, p)


class Ctx:
    def __init__(self, p, N, m):
        assert p < 2 ** 24 and N <= 64
        self.p, self.N, self.m = p, N, m

    def const(self, c):
        a = np.zeros((self.m + 1, self.N), dtype=np.int64)
        a[0, 0] = c % self.p
        return a

    def toeplitz(self, s):
        N = self.N
        T = np.zeros((N, N), dtype=np.int64)
        for i in range(N):
            T[i, i:] = s[: N - i]
        return T  # row-vector v @ T = convolution(v, s) truncated

    def mul(self, a, b):
        p = self.p
        Ta = self.toeplitz(a[0]); Tb = self.toeplitz(b[0])
        out = np.empty_like(a)
        out[0] = (a[0] @ Tb) % p
        out[1:] = ((a[1:] @ Tb) % p + (b[1:] @ Ta) % p) % p
        return out

    def inv(self, a):
        p, N = self.p, self.N
        a0 = a[0]
        assert a0[0] % p != 0, "division by a series with zero constant term (unlucky point)"
        c = np.zeros(N, dtype=np.int64)
        i0 = inv_mod(a0[0], p)
        c[0] = i0
        for k in range(1, N):
            s = int(np.dot(a0[1:k + 1] % p, c[k - 1::-1][:k] % p) % p)
            c[k] = (-s * i0) % p
        out = np.zeros_like(a)
        out[0] = c
        Tc = self.toeplitz(c)
        # d(1/a) = -da / a^2
        c2 = (c @ Tc) % p
        Tc2 = self.toeplitz(c2)
        out[1:] = (-(a[1:] @ Tc2)) % p
        return out


def evaluate(expr, env, ctx, cache):
    if expr in cache:
        return cache[expr]
    p = ctx.p
    if expr.is_Symbol:
        r = env[expr]
    elif expr.is_Integer:
        r = ctx.const(int(expr))
    elif expr.is_Rational:
        r = ctx.const(int(expr.p) * inv_mod(int(expr.q) % p, p))
    elif expr.is_Add:
        r = sum(evaluate(a, env, ctx, cache) for a in expr.args) % p
    elif expr.is_Mul:
        r = None
        for a in expr.args:
            v = evaluate(a, env, ctx, cache)
            r = v if r is None else ctx.mul(r, v)
    elif expr.is_Pow:
        b, e = expr.args
        assert e.is_Integer, f"non-integer exponent {e}"
        e = int(e)
        v = evaluate(b, env, ctx, cache)
        if e < 0:
            v = ctx.inv(v); e = -e
        r = ctx.const(1)
        for _ in range(e):
            r = ctx.mul(r, v)
    else:
        raise ValueError(f"unsupported {expr}")
    cache[expr] = r
    return r


def rank_mod(M, p):
    M = [list(map(int, row)) for row in M]
    rows, cols = len(M), len(M[0]) if M else 0
    r = 0
    for c in range(cols):
        piv = next((i for i in range(r, rows) if M[i][c] % p), None)
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        iv = pow(M[r][c], p - 2, p)
        M[r] = [(v * iv) % p for v in M[r]]
        for i in range(rows):
            if i != r and M[i][c] % p:
                f = M[i][c]
                M[i] = [(vi - f * vr) % p for vi, vr in zip(M[i], M[r])]
        r += 1
    return r


def local_id(states, params, inputs, f, h, p, N, seed, const_inputs=False):
    """states, params, inputs: lists of sympy Symbols; f: list of RHS; h: list of outputs."""
    rng = random.Random(seed)
    n, q = len(states), len(params)
    m = q + n
    ctx = Ctx(p, N, m)
    env = {}
    for i, th in enumerate(params):
        a = ctx.const(rng.randrange(1, p)); a[1 + i, 0] = 1
        env[th] = a
    for u in inputs:
        a = ctx.const(0); a[0, :] = [rng.randrange(0, p) for _ in range(N)]
        if const_inputs: a[0, 1:] = 0
        env[u] = a
    X = []
    for j, s in enumerate(states):
        a = ctx.const(rng.randrange(1, p)); a[1 + q + j, 0] = 1
        X.append(a)
    # fixed-point: after iteration k, coefficients 0..k of x are exact
    for k in range(N - 1):
        for j, s in enumerate(states):
            env[s] = X[j]
        cache = {}
        F = [evaluate(fi, env, ctx, cache) for fi in f]
        ik = inv_mod(k + 1, p)
        for j in range(n):
            X[j][:, k + 1] = (F[j][:, k] * ik) % p
    for j, s in enumerate(states):
        env[s] = X[j]
    cache = {}
    Y = [evaluate(hi, env, ctx, cache) for hi in h]
    # output Taylor coefficients up to order N-2 are exact (x exact to N-1; y_k uses x up to k)
    K = N - 1
    J = []
    for y in Y:
        for k in range(K):
            J.append(list(y[1:, k]))
    full = rank_mod(J, p)
    verdict = {}
    for i, th in enumerate(params):
        Jr = [row[:i] + row[i + 1:] for row in J]
        verdict[str(th)] = (rank_mod(Jr, p) < full)
    return full, m, verdict
