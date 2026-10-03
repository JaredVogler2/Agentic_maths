#!/usr/bin/env python3
"""Strip n1 (gamma1 = gamma2 = 1): B(n1, n) as an affine function of the edge-A sequence Lam_a(n-1) = L(n-1; b, a).

Laws on [0,1] are represented as signed mixtures {c: coef} of beta_c := Beta(c, 1) (density c s^(c-1)).
Facts used (each proved in PROOF_STRIP2.md):
  F1  E g(Bin(m, beta_c)) = g(m) - Lam_c(m),  Lam_c(m) := L(m; b, c),  Lam_c(m) = m/(m+c) (Lam_c(m-1) + b/(b+m-1)).
  F2  product of independent beta_c and beta_d (c != d) = (c beta_d - d beta_c)/(c - d).
  F3  Lam_{c+1}(m) = ((c+1-b) Lam_c(m) + b m/(c+1)) / (m+c+1).
  F4  Lam_b(m) = m/(m+b).
B(n1,n) = 1 + E g(Bin(n-1, p P_{K1})) - E g(Bin(n, P_{n1}))  (F10 Sec. A.3).
"""
import sympy as sp
a, b, n, X = sp.symbols('a b n X', positive=True)   # X stands for Lam_a(n-1)


def beta_ab(alpha, k):
    """Beta(alpha, k) as mixture of beta_{alpha+i}: density prop. to s^(alpha-1)(1-s)^(k-1)."""
    # density = C * sum_i binom(k-1,i)(-1)^i s^(alpha+i-1);  C = 1/B(alpha,k)
    C = sp.gamma(alpha + k) / (sp.gamma(alpha) * sp.gamma(k))
    C = sp.simplify(sp.gammasimp(C))
    return {alpha + i: sp.simplify(C * sp.binomial(k - 1, i) * (-1) ** i / (alpha + i)) for i in range(k)}


def prod(m1, m2):
    out = {}
    for c, x in m1.items():
        for d, y in m2.items():
            assert sp.simplify(c - d) != 0
            for e, z in ((d, c / (c - d)), (c, -d / (c - d))):
                out[e] = out.get(e, 0) + x * y * z
    return {k: sp.factor(v) for k, v in out.items() if sp.simplify(v) != 0}


def add(m1, m2, w=1):
    out = dict(m1)
    for k, v in m2.items():
        out[k] = out.get(k, 0) + w * v
    return {k: sp.factor(v) for k, v in out.items() if sp.simplify(v) != 0}


def Lam(c, m):
    """Lam_c(m) as expression in X := Lam_a(n-1) (m = n-1 or n) via F3/F4 and the base recursion."""
    # reduce c = a + i or b + k
    i = sp.simplify(c - a)
    if i.is_integer and i >= 0:
        if m == n - 1:
            val = X
        else:  # m == n
            val = n / (n + a) * (X + b / (b + n - 1))
        for t in range(int(i)):
            cc = a + t
            val = ((cc + 1 - b) * val + b * m / (cc + 1)) / (m + cc + 1)
        return val
    k = sp.simplify(c - b)
    assert k.is_integer and k >= 0, c
    val = m / (m + b)
    for t in range(int(k)):
        cc = b + t
        val = ((cc + 1 - b) * val + b * m / (cc + 1)) / (m + cc + 1)
    return val


def B_affine(n1):
    # law of S_dev = p * P_{K1}: p ~ beta_b, K1 | p ~ Bin(n1, p)
    Sdev = {}
    for k in range(n1 + 1):
        # measure binom(n1,k) p^k (1-p)^(n1-k) * b p^(b-1) as mixture of beta_{b+j}
        meas = {}
        for j in range(n1 - k + 1):
            coef = sp.binomial(n1, k) * sp.binomial(n1 - k, j) * (-1) ** j * b / (b + k + j)
            meas[b + k + j] = meas.get(b + k + j, 0) + coef
        part = meas if k == 0 else prod(meas, beta_ab(a, k))
        Sdev = add(Sdev, part)
    Pn1 = beta_ab(a, n1)
    assert sp.simplify(sum(Sdev.values()) - 1) == 0 and sp.simplify(sum(Pn1.values()) - 1) == 0
    expr = (n - 1) / (b + n - 1)
    for c, v in Sdev.items():
        expr -= v * Lam(c, n - 1)
    for c, v in Pn1.items():
        expr += v * Lam(c, n)
    expr = sp.together(expr)
    R = sp.factor(expr.subs(X, 0))
    S = sp.factor(sp.together(expr.diff(X)))
    return R, S, Sdev, Pn1


def Lseq(n1):
    """A = L(n1; a, b) (type-1 coefficient)."""
    L = 0
    for k in range(1, n1 + 1):
        L = k * (L + a / (a + k - 1)) / (k + b)
    return sp.factor(L)


if __name__ == '__main__':
    import sys
    for n1 in range(1, int(sys.argv[1]) + 1 if len(sys.argv) > 1 else 3):
        R, S, Sd, Pn = B_affine(n1)
        print('n1 =', n1)
        print('  S_dev mixture:', Sd)
        print('  B = R + S * Lam_a(n-1)')
        print('  R =', R)
        print('  S =', S)
        print('  A = L(n1) =', Lseq(n1))
