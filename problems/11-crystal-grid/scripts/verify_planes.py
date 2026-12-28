"""Proof calculations for PLANES.md. Requires python-flint 0.9 and assertions."""
import json
import sys
from functools import cache
from itertools import combinations_with_replacement, permutations, product
from math import comb
from flint import arb, arb_mat
import verify_tubes as vt

if not __debug__:
    raise SystemExit("Enable assertions")
pi, K, h = vt.pi, vt.K, vt.h
N = 50
n = N - 1
L = 26
tail = arb("0 +/- 1e-65")
epsilon = arb("1e-7")
ZZ = [vt.Z[i]*vt.Z[j] for i, j in vt.pairs]


def weights(path):
    with open(path) as file:
        data = json.load(file, parse_float=arb)
    V = [[arb(v) for v in row] for row in data["weights"]]
    pivots = data["pivots"]
    assert len(V) == len(vt.classes) and len(pivots) == 33
    assert len({tuple(p) for p in pivots}) == 33
    assert all(0 <= i < len(V) and 0 <= j < 6 for i, j in pivots)
    A, rhs = vt.equations(V, pivots)
    delta = A.solve(rhs)
    for k, (i, j) in enumerate(pivots):
        assert abs(delta[k, 0]) < arb("1e-8")
        V[i][j] += delta[k, 0]
    print("33 primitive corrections < 1e-8")
    vt.check_weights(V, data["packing"], "0.173", "0.077", paired=True)
    return dict(zip(vt.classes, V, strict=True))


def direct(index, V):
    # The six bivariate cosine coefficient arrays of the real-space part.
    W = [arb_mat(L, L) for _ in ZZ]
    B = [arb(0) for _ in ZZ]
    real = [arb(0) for _ in ZZ]
    for d in combinations_with_replacement(range(L), 3):
        r = vt.sq(d)
        c = vt.direct(r) if r else -arb(".047")/pi.sqrt()
        a = [c*K*z/h*vt.size(d) for z in ZZ]
        if 1 <= r <= 105:
            for j in range(3):
                a[j] += vt.size(d)*vt.buck(r, j)
        if d in V:
            a = [x-y for x, y in zip(a, V[d], strict=True)]
        b = arb(d[1]+d[2]).exp()
        for j, x in enumerate(a):
            B[j] += abs(x)*b
            real[j] += abs(x)
        for i, k, l in permutations(d):
            factor = vt.cos[index*i % 8]/6
            for j, x in enumerate(a):
                W[j][k, l] += x*factor
    assert all(v < 10**7 for v in B)
    # Bound the real-space part at arbitrary real frequencies before
    # fixing any coordinate. Include the direct tail in each entry.
    for i in range(3):
        assert sum(x+arb("1e-60") for x, pair in zip(real, vt.pairs) if i in pair) < 925
    return W


nodes = [((pi*(2*i+1)/(2*N)).cos()+1)/2 for i in range(N)]


@cache
def cosine(k):
    return arb_mat([[(pi*(k+t)*i/6).cos() for i in range(L)] for t in nodes])


@cache
def recip(k):
    # Ordered by increasing distance from the real frequency.
    out = []
    for t in ([arb(0)] if k < 0 else nodes):
        x = pi*(-k-1)/2 if k < 0 else pi*(k+t)/6
        row = []
        for m in (0, -1, 1, -2, 2):
            s = (x+2*pi*m)**2
            row.append((s, (-s*100/121).exp()))
        out.append(row)
    return out


def values(fixed, a, b, W):
    direct_grid = [cosine(a)*A*cosine(b).transpose() for A in W]
    out = [arb_mat(N, N) for _ in range(3)]
    transverse = recip(-1-fixed)[0]
    for i, xs in enumerate(recip(a)):
        for j, ys in enumerate(recip(b)):
            r = transverse[0][0]+xs[0][0]+ys[0][0]
            s = arb(0)
            for u, f in transverse:
                for v, g in xs:
                    if u+v > 210:
                        break
                    for w, t in ys:
                        d = u+v+w
                        if d > 210:
                            break
                        s += f*g*t/d
            C = 4*pi*K/h*s+tail
            x, y, z, u, v, w = [D[i, j]+Z*C for D, Z in zip(direct_grid, ZZ)]
            det = x*u-y*y
            out[0][i, j] = r*x
            out[1][i, j] = r*det
            out[2][i, j] = r*(det*w+2*y*z*v-x*v*v-u*z*z)
    return out


def outside(V):
    # Evaluate a Ti-Ti diagonal at a mode off the three planes.
    W = direct(1, V)[5]
    x, y = [arb_mat([[vt.cos[i*k % 8] for k in range(L)]]) for i in (1, 3)]
    r = sum(vt.reciprocal(vt.sq((1+8*i, 1+8*j, 3+8*k)))
            for i, j, k in product(range(-2, 3), repeat=3))
    value = (x*W*y.transpose())[0, 0]+16*(K/h*r+tail)
    assert arb("-.154") < value < arb("-.153")
    print("Outside planes at (pi/4, pi/4, 3pi/4), -0.154 < Ti-Ti < -0.153 eV")


def bounds():
    # First omitted shells and omitted in-cube reciprocal terms.
    m = L
    rho = pi*5
    direct_tail = 2*(24*m*m+2)*15*(-arb(".3025")*m*m).exp()/m
    recip_tail = 2*(24*9+2)*200*(-rho**2/arb("1.21")).exp()/rho**2
    in_cube = 125*200*(-arb(210)/arb("1.21")).exp()/210
    assert direct_tail+recip_tail+in_cube < arb("1e-65")
    assert 16*direct_tail*arb(2*m).exp() < 1
    assert pi*25/84 < 1
    assert (pi-1)**2-2 > 2
    assert pi**2+2*((pi+1)**2+1) < 50
    assert 4*pi*K/h < 200 and K/h < 15
    assert 200*(2/arb("1.21")).exp() < 1200
    u = (3*pi-1)**2-2
    assert 2*(24*4+2)*16*200*(-u/arb("1.21")).exp()/u < 1
    assert 10**7+1+26*200*16//2+1 < 11*10**6
    assert 6*50*(11*10**6)**3+18*1200*16*(11*10**6)**2 < 10**25
    assert (1-(arb(4)/N).exp()/7)**(-2) < 2
    assert 128*10**25*N**4 < epsilon*7**N
    print("Tail bounds and Chebyshev value and derivative errors verified")


def transforms():
    A = arb_mat([[comb(n, j)*x**j*(1-x)**(n-j) for j in range(N)] for x in nodes])
    B = A.inv()
    left = arb_mat([[arb(comb(i, j))/2**i for j in range(N)] for i in range(N)])
    right = arb_mat([[left[n-i, n-j] for j in range(N)] for i in range(N)])
    return B, left, right


def positive(P, corner=False, depth=0):
    if corner:
        # Entrywise Bernstein bounds for the Hessian. All derivatives are
        # in local box coordinates and are divided by n to save work.
        def curvature(A):
            return min(((n-1)*(A[i+2,j]-2*A[i+1,j]+A[i,j])).lower()
                       for i in range(n-1) for j in range(N))
        xx, yy = curvature(P), curvature(P.transpose())
        xy = max((n*abs(P[i+1,j+1]-P[i+1,j]-P[i,j+1]+P[i,j])).upper()
                 for i in range(n) for j in range(n))
        if xx > 0 and yy > 0 and xx*yy > xy*xy:
            return 1
    elif all(x > 0 for x in P.entries()):
        return 1
    assert depth < 10, (depth, P[0,0], P[1,1], P[2,0], P[0,2])
    return sum(positive(U*P*V.transpose(), corner and i == j == 0, depth+1)
               for i, U in enumerate(split) for j, V in enumerate(split))


def check(fixed, a, b, W):
    rows = []
    for k, Y in enumerate(values(fixed, a, b, W)):
        P = B*Y*B.transpose()
        ha = a % 3 == 2
        hb = b % 3 == 2
        # The optional half-integral indices in SLABS.md have no primitive corner.
        anchor = (fixed == int(fixed) and k == 2 and a % 3 != 1 and b % 3 != 1
                  and fixed+a+b != 0)
        if anchor:
            P = arb_mat([[P[n-i if ha else i, n-j if hb else j]
                          for j in range(N)] for i in range(N)])
            # Replace the value and both first derivatives by exact zeros.
            c, dx, dy = P[0,0], P[1,0]-P[0,0], P[0,1]-P[0,0]
            assert all(abs(x) < epsilon for x in (c, dx, dy))
            for i in range(N):
                for j in range(N):
                    P[i,j] -= c+i*dx+j*dy+epsilon*(i*(i-1)+j*(j-1))/(n*(n-1))
        else:
            for i in range(N):
                for j in range(N):
                    P[i,j] -= epsilon
        rows.append(positive(P, anchor))
    return rows


if __name__ == "__main__":
    V = weights(sys.argv[1])
    bounds()
    outside(V)
    print("All-frequency real-space absolute row sums below 925 eV")
    B, *split = transforms()
    total = 0
    print("fixed plane, x tile, y tile, positive subtiles for each minor")
    for fixed in range(3):
        W = direct(2*fixed, V)
        for a, b in combinations_with_replacement(range(6), 2):
            counts = check(fixed, a, b, W)
            print(fixed, a, b, *counts, flush=True)
            total += sum(counts)
    print("PASS", total, "Bernstein subtiles")
