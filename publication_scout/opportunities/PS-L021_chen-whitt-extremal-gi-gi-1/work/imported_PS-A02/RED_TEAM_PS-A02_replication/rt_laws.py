"""Red-team replication for PS-A02 (Chen-Whitt display (1)) -- exact laws and class checks.

Written from the model statement only (before reading any project code).

Model: W_0 = 0, W_n = (W_{n-1} + V_{n-1} - U_{n-1})^+,
U ~ F in P(1, ca2, [0, Ma]), V ~ G in P(rho, cs2, [0, rho*Ms]).
A law is a dict {atom: probability} with Fraction atoms and probabilities.
"""
from fractions import Fraction as Q


def law(d):
    """Normalise a dict {atom: prob} to Fractions; merge equal atoms; drop zero-probability atoms."""
    out = {}
    for x, p in d.items():
        x, p = Q(x), Q(p)
        out[x] = out.get(x, Q(0)) + p
    return {x: p for x, p in sorted(out.items()) if p != 0}


def moment(L, j):
    return sum(p * x ** j for x, p in L.items())


def check_class(L, mean, scv, lo, hi, name=""):
    """Exact membership test of L in P(mean, scv, [lo, hi]).  Returns (ok, list of messages)."""
    msgs = []
    ok = True
    if any(p <= 0 for p in L.values()):
        ok = False; msgs.append("non-positive probability")
    if sum(L.values()) != 1:
        ok = False; msgs.append("probabilities sum to %s != 1" % sum(L.values()))
    m1, m2 = moment(L, 1), moment(L, 2)
    if m1 != mean:
        ok = False; msgs.append("mean %s != %s" % (m1, mean))
    if m2 != mean ** 2 * (1 + scv):
        ok = False; msgs.append("E[X^2] = %s != mean^2(1+scv) = %s" % (m2, mean ** 2 * (1 + scv)))
    if min(L) < lo or max(L) > hi:
        ok = False; msgs.append("support [%s,%s] not in [%s,%s]" % (min(L), max(L), lo, hi))
    return ok, msgs


def two_point_zero(c2, scale=Q(1)):
    """F_0 = {0: c2/(1+c2), 1+c2: 1/(1+c2)} scaled by `scale`."""
    c2 = Q(c2)
    return law({0: c2 / (1 + c2), scale * (1 + c2): 1 / (1 + c2)})


def two_point_upper(c2, M, scale=Q(1)):
    """F_u = {1 - c2/(M-1): (M-1)^2/(c2+(M-1)^2), M: c2/(c2+(M-1)^2)} scaled by `scale`."""
    c2, M = Q(c2), Q(M)
    a = M - 1
    return law({scale * (1 - c2 / a): a ** 2 / (c2 + a ** 2), scale * M: c2 / (c2 + a ** 2)})


def F0(ca2):
    return two_point_zero(ca2)


def Fu(ca2, Ma):
    return two_point_upper(ca2, Ma)


def G0(rho, cs2):
    return two_point_zero(cs2, Q(rho))


def Gu(rho, cs2, Ms):
    return two_point_upper(cs2, Ms, Q(rho))


def fmt(L):
    return "{" + ", ".join("%s: %s" % (x, p) for x, p in L.items()) + "}"
