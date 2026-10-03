"""A3 exact evaluator: integer lattice-path counts + Fractions (no floats in any decision).

A design is a list of (R_k, N_k) cumulative pairs. For each surviving cumulative count x after
look k we keep c_k(x) = number of 0/1 response sequences of length N_k that are never stopped
up to look k and have x responses. Then P_p(continue after look k) = sum_x c_k(x) p^x (1-p)^(N_k-x)
exactly, with p a Fraction parsed from its decimal string.
"""
from fractions import Fraction
from math import comb


def parse_design(s):
    out = []
    for part in s.replace(' ', '').split(','):
        r, n = part.split('/')
        out.append((int(r), int(n)))
    return out


def fmt_design(d):
    return ','.join(f'{r}/{n}' for r, n in d)


def in_class_C(d):
    prevN, prevR = 0, 0
    for r, n in d:
        nk = n - prevN
        if nk < 1:
            return False
        if not (0 <= r - prevR <= nk):
            return False
        prevN, prevR = n, r
    return True


def path_counts(d):
    """list of dicts c_k (after truncation at each look)."""
    c = {0: 1}
    prevN = 0
    res = []
    for r, n in d:
        m = n - prevN
        binom = [comb(m, j) for j in range(m + 1)]
        new = {}
        for x, v in c.items():
            for j in range(m + 1):
                new[x + j] = new.get(x + j, 0) + v * binom[j]
        c = {x: v for x, v in new.items() if x > r}
        res.append((n, c))
        prevN = n
    return res


def prob_from_counts(N, c, p):
    num, den = p.numerator, p.denominator
    tot = 0
    for x, v in c.items():
        tot += v * num ** x * (den - num) ** (N - x)
    return Fraction(tot, den ** N)


def evaluate(d, p0, p1):
    """returns dict with exact alpha, power, EN0 (Fractions). p0, p1 are decimal strings."""
    P0, P1 = Fraction(p0), Fraction(p1)
    pc = path_counts(d)
    cont0 = [prob_from_counts(N, c, P0) for N, c in pc]
    alpha = cont0[-1]
    power = prob_from_counts(pc[-1][0], pc[-1][1], P1)
    EN = Fraction(d[0][1])
    for k in range(1, len(d)):
        EN += (d[k][1] - d[k - 1][1]) * cont0[k - 1]
    return {'alpha': alpha, 'power': power, 'EN': EN}


def feasible(ev, alpha, beta):
    return ev['alpha'] <= Fraction(alpha) and ev['power'] >= 1 - Fraction(beta)
