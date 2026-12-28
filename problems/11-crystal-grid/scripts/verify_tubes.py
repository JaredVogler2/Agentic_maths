"""Infinite axial period certificate. See TUBES.md. Requires python-flint 0.9."""
from collections import Counter
from functools import cache
from itertools import combinations_with_replacement as cwr, permutations, product
from math import comb
import json
import sys

from flint import arb, arb_mat, arb_poly, ctx

if not __debug__:
    raise SystemExit("Enable assertions")
ctx.prec = 320
pi = arb.pi()
h = arb(39) / 40
K = arb("14.399645351950543")
Z = [-2, 2, 4]
pairs = list(cwr(range(3), 2))
classes = list(cwr(range(7), 3))
err = arb("0 +/- 1e-65")
t = arb_poly([0, 1])
T = [arb_poly([1]), t]
for _ in range(9):
    T.append(2*t*T[-1]-T[-2])
cos = [arb(1), (arb(2).sqrt()/2), arb(0), -arb(2).sqrt()/2, arb(-1),
       -arb(2).sqrt()/2, arb(0), arb(2).sqrt()/2]


def sq(d):
    return sum(i*i for i in d)


@cache
def size(d):
    return len(set(permutations(d)))*2**sum(i > 0 for i in d)


@cache
def orbit(i, j, d):
    return sum(cos[i*x % 8]*cos[j*y % 8]*T[z] for x, y, z in permutations(d)) * (arb(1)/6)


@cache
def direct(n):
    r = arb(n).sqrt()
    return (r*11/20).erfc()/r


@cache
def reciprocal(n):
    r2 = n*(pi/4)**2
    return 4*pi*(-r2*100/121).exp()/r2


def base(i, j):
    # Axial angle pi/2. A constant self correction is immaterial.
    sums = {0: arb(1)}
    for k in (i, j, 2):
        new = Counter()
        for n, y in sums.items():
            new[n] += y
            for m in range(1, 26):
                new[n+m*m] += 2*y*cos[k*m % 8]
        sums = new
    a = sum(y*direct(n) for n, y in sums.items() if n)
    b = sum(reciprocal(sq((i+8*u, j+8*v, 2+8*w)))
            for u, v, w in product(range(-4, 5), repeat=3))
    return (a+b-arb(".047")/pi.sqrt())*K/h + err


def coulomb(i, j):
    # Polynomial minorant of the regular part. The axial pole is kept separately.
    L = 26
    c = [base(i, j)] + [err for _ in range(L+3)]
    freq = Counter((i+8*u)**2+(j+8*v)**2 for u, v in product(range(-30, 31), repeat=2))
    freq.pop(0, None)
    for n, count in freq.items():
        r = (pi/4)*arb(n).sqrt()
        x = r.sech()
        y = (count*2*pi*K/h)*r.tanh()/r
        for k in range(1, L):
            y *= x
            c[k] += y
        f = y*x/(1-x*x)**2
        for k, z in enumerate((1-2*x*x, x-2*x**3, x*x, x**3)):
            c[L+k] += f*z
    return arb_poly(c)


@cache
def buck(n, col):
    a, rho, b = map(arb, [("1388.77", ".36262", "175"), ("1952.39", ".33685", "19.22"),
                          ("4590.7279", ".261", "0")][col])
    r = h*arb(n).sqrt()
    return a*(-r/rho).exp()-b/r**6


@cache
def field(i, j):
    C = coulomb(i, j)
    out = [C*Z[u]*Z[v] for u, v in pairs]
    for d in cwr(range(11), 3):
        if not 0 < sq(d) <= 105:
            continue
        f = orbit(i, j, d)*size(d)
        for col in range(3):
            out[col] += f*buck(sq(d), col)
    return out


def pole(i, j):
    return 2*pi*K/h if i == j == 0 else arb(0)


def residual(i, j, V):
    return [f-sum(orbit(i, j, d)*row[k] for d, row in zip(classes, V, strict=True))
            for k, f in enumerate(field(i, j))]


def equations(V, pivots):
    rows, rhs = [], []
    for w in cwr((0, 2, 4), 3):
        if w == (0, 0, 0):
            continue
        s = [1 if x != 2 else -1 for x in w]
        f = s[0]*s[1]*s[2]
        A = [sum(s)*f, 1, f]
        for derivative in ([False, True] if 2 in w else [False]):
            a = list(w)
            z = a.pop(a.index(2) if derivative else -1)
            i, j = a
            b = cos[z]
            # Neither a value nor a derivative is taken at the pole.
            def evaluate(poly):
                return poly[1] if derivative else poly(b)
            p = pole(i, j) * (1 if derivative else b/(1-b) if i == j == 0 else 0)
            R = [evaluate(x)+p*Z[u]*Z[v] for x, (u, v) in zip(residual(i, j, V), pairs)]
            W = [evaluate(orbit(i, j, classes[d])) for d, k in pivots]
            for l in ([A] if derivative else [[int(i == j) for i in range(3)] for j in range(3)]):
                q = [l[u]*A[v]+int(u != v)*l[v]*A[u] for u, v in pairs]
                rhs.append(sum(a*b for a, b in zip(q, R)))
                rows.append([x*q[k] for x, (_, k) in zip(W, pivots)])
    return arb_mat(rows), arb_mat([[x] for x in rhs])


def check_weights(V, packing, margin="0.043", folded_min="0.05", paired=False, zero_shell=None):
    assert packing >= 0
    folded = Counter()
    for d, row in zip(classes, V, strict=True):
        n = sq(d)
        assert len(row) == 6
        # Half the packing energy matrix, before multiplying by the orbit size.
        corrections = [-arb(1)/4 if n in (5, 6) else 0, 0,
                       {3: arb(3)/4, 4: arb(1)/2, 5: arb(1)/2}.get(n, 0),
                       0, 0, {2: -arb(5)/8, 6: -arb(1)/2}.get(n, 0)]
        r = sum(x % 4 != 0 for x in d) if all(x % 2 == 0 for x in d) else -1
        for k, y in enumerate(row):
            if n < [5, 4, 2, 1, 1, 1][k]:
                continue
            u = y + packing*size(d)*corrections[k]
            if k in (1, 4):
                rep = tuple(sorted(min(x % 4, -x % 4) for x in d))
                folded[k, rep] += u
            if k == 0 and r == 2:
                assert u.is_zero()
            elif r == [0, 2, 1, 0, 3, 0][k]:
                assert u < (-arb(margin) if d == (0, 0, 4) else 0)
            else:
                assert u > 0 or (d[-1] == zero_shell and u.is_zero())
    print("All signs verified with four-step coefficient >", margin)
    for k, occupied, minimum in [(1, (0, 2, 2), 4), (4, (2, 2, 2), 1)]:
        for rep in cwr(range(3), 3):
            if rep == occupied or sq(rep) < minimum:
                continue
            if paired and k == 1 and rep == (1, 2, 2):
                # A Ti at 222 excludes this oxygen when Sr is at 000.
                continue
            count = len(set(permutations(rep)))*2**rep.count(1)
            assert folded[k, rep] > arb(folded_min)*count
    if paired:
        print("Folded Sr-Ti and compatible Sr-O coefficients >", folded_min)
    else:
        print("Folded off-support Sr-O and Sr-Ti coefficients >", folded_min)


def divide(poly, factor):
    q, r = divmod(poly, factor)
    assert all(x.contains(0) for x in r)
    return q


def positive(poly, lo=-1, hi=1, depth=0):
    assert depth < 20, (lo, hi, poly(lo))
    a = poly(arb_poly([lo, hi-lo]))
    n = a.degree()
    # Bernstein coefficients, power basis transformed to [0, 1].
    if all(sum(a[k]*comb(j, k)/comb(n, k) for k in range(j+1)) > 0 for j in range(n+1)):
        return 1
    mid = (arb(lo)+hi)/2
    return positive(poly, lo, mid, depth+1)+positive(poly, mid, hi, depth+1)


def check_line(i, j, V):
    M = residual(i, j, V)
    singular = i == j == 0
    if singular:
        M = [(1-t)*x+t*pole(i, j)*Z[u]*Z[v] for x, (u, v) in zip(M, pairs)]
    a, b, c, d, e, f = M
    r = a*d-b*b
    s = r*f+2*b*c*e-a*e*e-d*c*c
    if singular:
        r = divide(r, 1-t)
        s = divide(s, (1-t)**2)
    if i % 2 == j % 2 == 0:
        s = divide(s, t*t*(1+t))
        if not singular:
            s = divide(s, 1-t)
    return [positive(f) for f in (a, r, s)]


def main(path):
    with open(path) as file:
        data = json.load(file, parse_float=arb)
    V = [[arb(v) for v in row] for row in data["weights"]]
    pivots = data["pivots"]
    assert len(V) == len(classes) and len(pivots) == 33
    assert len({tuple(p) for p in pivots}) == 33
    assert all(0 <= i < len(V) and 0 <= j < 6 for i, j in pivots)
    A, rhs = equations(V, pivots)
    delta = A.solve(rhs)
    for n, (i, j) in enumerate(pivots):
        assert abs(delta[n, 0]) < arb("1e-5")
        V[i][j] += delta[n, 0]
    print("33 primitive value and derivative equations solved")
    check_weights(V, data["packing"])
    print("transverse indices and Bernstein subinterval counts for the three minors")
    total = 0
    for i, j in cwr(range(5), 2):
        counts = check_line(i, j, V)
        total += sum(counts)
        print(i, j, *counts)
    print("PASS", total, "positive Bernstein intervals")


if __name__ == "__main__":
    main(sys.argv[1])
