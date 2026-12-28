"""Direct interval calculation at primitive modes. Angles in units of pi/2.
Differentiate in the third angle (radians). Invert the pivot matrix over Q.
Standalone mode compares with the older one-variable calculation.
"""
from collections import Counter
from functools import cache
from itertools import combinations_with_replacement as cwr, product
from pathlib import Path
import json
from flint import arb, arb_mat, ctx, fmpq, fmpq_mat

if not __debug__:
    raise RuntimeError("Enable assertions")
Z = (-2, 2, 4)
pairs = list(cwr(range(3), 2))
COS, SIN = (1, 0, -1, 0), (0, 1, 0, -1)


def norm(d):
    return sum(x*x for x in d)


def phase(q, x, diff):
    m = sum(a*b for a, b in zip(q, x)) % 4
    return -x[2]*SIN[m] if diff else COS[m]


@cache
def offsets(r):
    grouped = {}
    for x in product(range(-r, r+1), repeat=3):
        grouped.setdefault(tuple(sorted(map(abs, x))), []).append(x)
    return grouped


@cache
def kernel(s):
    a = arb(s).sqrt()
    return (a*11/20).erfc()/a


@cache
def short(s):
    r = arb(s).sqrt()*39/40
    result = []
    for row in (("1388.77", ".36262", "175"), ("1952.39", ".33685", "19.22"),
                ("4590.7279", ".261", "0")):
        a, rho, c = map(arb, row)
        result.append(a*(-r/rho).exp()-c/r**6)
    return result


@cache
def physical(q, diff):
    # Multiply separable sums of signed phases, collecting squared radii.
    pi = arb.pi()
    assert any(q) and (not diff or q[2] == 1)
    bins = {0: 1}
    for j in range(3):
        updated = Counter()
        for t in range(-25, 26):
            k = q[j]*t % 4
            v = -t*SIN[k] if diff and j == 2 else COS[k]
            if v:
                for s, weight in bins.items():
                    updated[s+t*t] += v*weight
        bins = updated
    C = sum(w*kernel(s) for s,w in bins.items() if s and w)
    if not diff:
        C -= arb(".047")/pi.sqrt()
    for m in product(range(-3, 4), repeat=3):
        a = [q[j]+4*m[j] for j in range(3)]
        u = norm(a)*(pi/2)**2
        term = 4*pi*(-100*u/121).exp()/u
        if diff:
            term *= -pi*a[2]*(arb(100)/121+1/u)
        C += term
    C *= arb("14.399645351950543")*40/39
    C += arb("0 +/- 1e-75")
    H = [C*Z[i]*Z[j] for i,j in pairs]
    for s, w in bins.items():
        if 1 <= s <= 105 and w:
            for j, x in enumerate(short(s)):
                H[j] += w*x
    return H


def bounds():
    # Value and derivative, including K/h and before the charge product.
    m = 26
    real = 2*15*(24*m*m+2)*(-arb(".3025")*m*m).exp()
    m = 4
    u = ((2*m-1)*arb.pi())**2
    rep = 2*200*(24*m*m+2)*(-100*u/121).exp()/u * (4*(2*m+1)*arb.pi())
    assert real+rep < arb("1e-75")


def solve(V, pivots):
    assert ctx.prec >= 300
    bounds()
    radius = {84:6, 120:7}[len(V)]
    assert len(pivots) == len({tuple(p) for p in pivots}) == 33
    sites = offsets(radius)
    keys = sorted(sites)
    assert len(keys) == len(V) and all(len(row) == 6 for row in V)
    mat, target = [], []
    for mode in list(cwr(range(3), 3))[1:]:
        for diff in range(1+(1 in mode)):
            q = list(mode)
            if diff:
                q.remove(1)
                q.append(1)
            q = tuple(q)
            amp = [sum(phase(q, x, False) for x in ((0,2,2),(2,0,2),(2,2,0))),
                   1, phase(q, (2,2,2), False)]
            means = [fmpq(sum(phase(q, x, diff) for x in sites[d]), len(sites[d]))
                     for d in keys]
            residual = [v-sum(r[j]*a for r,a in zip(V,means,strict=True))
                        for j,v in enumerate(physical(q, diff))]
            left = [amp] if diff else [(1,0,0),(0,1,0),(0,0,1)]
            for u in left:
                mult = [u[i]*amp[j]+(i != j)*u[j]*amp[i] for i,j in pairs]
                mat.append([means[i]*mult[j] for i,j in pivots])
                target.append([sum(x*y for x,y in zip(mult,residual,strict=True))])
    inverse = fmpq_mat(mat).inv()
    assert inverse*fmpq_mat(mat) == fmpq_mat([[int(i==j) for j in range(33)] for i in range(33)])
    return arb_mat(inverse)*arb_mat(target)


if __name__ == "__main__":
    import verify_tubes as old
    for name,r in (("planes",6),("global",7)):
        data = json.loads((Path("results")/(name+".json")).read_text(), parse_float=arb)
        V = [[arb(x) for x in row] for row in data["weights"]]
        p = data["pivots"]
        old.classes = list(cwr(range(r+1),3))
        A, b = old.equations(V, p)
        previous = A.solve(b)
        new = solve(V,p)
        for i in range(33):
            assert new[i,0].overlaps(previous[i,0])
            assert new[i,0].rad() < arb("1e-60")
        print(name, "33 exact pivots, all corrections overlap the axial calculation, radii < 1e-60")
