#!/usr/bin/env python3
"""Interior of Conjecture 1(ii) for gamma1 = gamma2 (normalised to 1): exact SP1 one-step-deviation coefficients.

V = value of SP1 (policy evaluation, not optimisation).  W_u(m) = value just after a type-u job entered service
with m waiting, then SP1.  One-step deviation gain at m (m1, m2 >= 1):
    G(m) = [w1 + W1(m - e1)] - [w2 + W2(m - e2)].
Everything is linear in (w1, w2):  G(m) = w1 A(m) - w2 B(m).
Lemma 0 (induction): if G >= 0 at every m then SP1 is optimal from every initial state (R = V by induction on
m1 + m2, since the DP's Delta equals G whenever R = V on all smaller states).
So under gamma1 = gamma2 the interior question is: is T(m) = B(m)/A(m) <= max(c0, c1) for all m,
c0 = b/a, c1 = (b+1)/(a+1), a = mu1, b = mu2 (gamma = 1)?

Computed with gmpy2 rationals by running the SP1 evaluation twice, with (w1,w2) = (1,0) and (0,1).
"""
from gmpy2 import mpq


def sp1_eval(a, b, w1, w2, N1, N2):
    """SP1 policy evaluation on [0..N1]x[0..N2], gamma1 = gamma2 = 1. Returns G dict (m1,m2>=1)."""
    V = [[mpq(0)] * (N2 + 1) for _ in range(N1 + 1)]
    W1 = [[mpq(0)] * (N2 + 1) for _ in range(N1 + 1)]
    W2 = [[mpq(0)] * (N2 + 1) for _ in range(N1 + 1)]
    G = {}
    for s in range(1, N1 + N2 + 1):
        lo, hi = max(0, s - N2), min(N1, s)
        for m1 in range(lo, hi + 1):
            m2 = s - m1
            o1 = w1 + W1[m1 - 1][m2] if m1 > 0 else None
            o2 = w2 + W2[m1][m2 - 1] if m2 > 0 else None
            if o1 is None:
                V[m1][m2] = o2
            else:
                V[m1][m2] = o1
                if o2 is not None:
                    G[(m1, m2)] = o1 - o2
        for m1 in range(lo, hi + 1):
            m2 = s - m1
            v = V[m1][m2]
            for (W, mu) in ((W1, a), (W2, b)):
                num = mu * v
                if m1 > 0:
                    num += m1 * W[m1 - 1][m2]
                if m2 > 0:
                    num += m2 * W[m1][m2 - 1]
                W[m1][m2] = num / (mu + m1 + m2)
    return G


def coeffs(a, b, N1, N2):
    """A(m), B(m) with G = w1 A - w2 B."""
    GA = sp1_eval(a, b, mpq(1), mpq(0), N1, N2)
    GB = sp1_eval(a, b, mpq(0), mpq(1), N1, N2)
    return {m: (GA[m], -GB[m]) for m in GA}


def Lseq(a, b, N):
    """L(n; a, b) = n (L(n-1) + a/(a+n-1)) / (n+b), L(0) = 0  (F07 notation, alpha = b)."""
    L = [mpq(0)]
    for n in range(1, N + 1):
        L.append(n * (L[-1] + a / (a + n - 1)) / (n + b))
    return L
