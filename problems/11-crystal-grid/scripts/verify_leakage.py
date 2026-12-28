"""Uniform three-dimensional lower bounds in SLABS.md. Requires python-flint."""
from functools import cache
from itertools import combinations_with_replacement, permutations, product
from math import comb
import sys
from flint import arb, arb_mat
import verify_slabs
import verify_planes
import verify_tubes as vt

pi, K, h, ZZ = vt.pi, vt.K, vt.h, verify_planes.ZZ
N, D, L = 13, 11, 8
n = N-1
err = arb(".001")
nodes = [((pi*(2*i+1)/(2*N)).cos()+1)/2 for i in range(N)]
B = arb_mat([[comb(n, j)*x**j*(1-x)**(n-j) for j in range(N)] for x in nodes]).inv()
left = arb_mat([[arb(comb(i, j))/2**i for j in range(N)] for i in range(N)])
right = arb_mat([[left[n-i, n-j] for j in range(N)] for i in range(N)])


def bounds():
    assert pi*(10+arb(1)/10)/(4*L) < 1
    assert (pi+1)**2+2*pi**2 < 50
    assert K/h < 15 and 4*pi*K/h < 200
    assert 200*(1/arb("1.21")).exp() < 1200
    assert 50*7000+1200*16 < 400000
    tail = 2*(24*D*D+2)*15*16*(-arb(".3025")*D*D).exp()/D
    assert tail < arb("1e-9")
    error = 4*arb(400000)*(1+2*N+(2*N)**2)/(arb(".9")*10**N)
    assert error+50*tail < err
    print("Three-dimensional interpolation and direct tail error < 0.001 per entry")


def direct(V, margin):
    # One D x D^2 array per species pair. Columns encode the last two indices.
    W = [arb_mat(D, D*D) for _ in ZZ]
    budget = [arb(0) for _ in ZZ]
    for d in combinations_with_replacement(range(D), 3):
        r = vt.sq(d)
        c = vt.direct(r) if r else -arb(".047")/pi.sqrt()
        a = [c*K*z/h*vt.size(d) for z in ZZ]
        if 1 <= r <= 105:
            for j in range(3):
                a[j] += vt.size(d)*vt.buck(r, j)
        if d in V:
            a = [x-y for x, y in zip(a, V[d], strict=True)]
        if not r:
            for j in (0, 3, 5):
                a[j] += margin
        for j, x in enumerate(a):
            budget[j] += abs(x)*arb(max(d)).exp()
        for i, k, l in permutations(d):
            for j, x in enumerate(a):
                W[j][i, k*D+l] += x/6
    assert all(x < 7000 for x in budget)
    return W


@cache
def transforms(i):
    # Nodal evaluation followed by one-dimensional Bernstein conversion.
    x = [pi*(i+t)/L for t in nodes]
    a = arb_mat([[(s*k).cos() for k in range(D)] for s in x])
    b = arb_mat([[a[j, k]*x[j]**2 for k in range(D)] for j in range(N)])
    g = arb_mat([[(-s**2*100/121).exp()] for s in x])
    return B*a, B*b, B*g


def coefficients(i, j, k, W):
    a, A, g = transforms(i)
    b, H, t = transforms(j)
    c, J, f = transforms(k)
    c, J = c.transpose(), J.transpose()
    rmax = 3*(pi/L)**2
    e = t*f.transpose()*(4*pi*K/h)
    for U, z in zip(W, ZZ, strict=True):
        m, y = (a*U).entries(), (A*U).entries()
        v = []
        for x in range(N):
            p = arb_mat(D, D, m[x*D*D:(x+1)*D*D])
            s = arb_mat(D, D, y[x*D*D:(x+1)*D*D])
            if i+j+k == 0:
                block = b*p*c*rmax
            else:
                # Multiply by x^2+y^2+z^2 before interpolation.
                block = (b*s+H*p)*c+b*p*J
            v.append(block+e*(z*g[x, 0]))
        yield v


def positive(rect, depth=0):
    for edge in zip(*rect, strict=True):
        for x, y, z, u, v, w in zip(*(m.entries() for m in edge), strict=True):
            x -= err*3
            u -= err*3
            w -= err*3
            det = x*u-y*y
            if x > 0 and det > 0 and det*w+2*y*z*v-x*v*v-u*z*z > 0:
                continue
            assert depth < 5, (x, y, z, u, v, w)
            result = 0
            for a in [left, right]:
                sub = []
                for r in rect:
                    flat = arb_mat(N, N*N, [t for m in r for t in m.entries()])
                    Y = (a*flat).entries()
                    sub.append([arb_mat(N, N, Y[i*N*N:(i+1)*N*N]) for i in range(N)])
                for b, c in product([left, right], repeat=2):
                    child = [[b*m*c.transpose() for m in r] for r in sub]
                    result += positive(child, depth+1)
            return result
    return 1


def outside(W):
    # For the slab weights W includes +I. Test the unshifted Rayleigh quotient.
    q = 2*pi/5
    x = [(q*j).cos() for j in range(D)]
    R = arb_mat([x])
    S = arb_mat([[a*b] for a in x for b in x])
    terms = [(R*A*S)[0, 0] for A in W]
    r = arb(0)
    for m in product(range(-2, 3), repeat=3):
        u = sum((q+2*pi*k)**2 for k in m)
        r += (-u*100/121).exp()/u
    # v=(-1,2,1), v dot Z = 10 and v dot v = 6.
    y = sum(v*a for v, a in zip([1, -4, -2, 4, 4, 1], terms, strict=True))
    val = (y+100*4*pi*K/h*r)/6-1+arb("0 +/- 1e-8")
    assert arb("-.92") < val < arb("-.90")
    print("Slab Rayleigh quotient at (2pi/5,2pi/5,2pi/5) between -0.92 and -0.90 eV")


if __name__ == "__main__":
    bounds()
    for load, path, margin in [(verify_slabs.weights, sys.argv[1], 1),
                               (verify_planes.weights, sys.argv[2], 10)]:
        W = direct(load(path), margin)
        if margin == 1:
            outside(W)
        total = 0
        for i, j, k in combinations_with_replacement(range(L), 3):
            count = positive(list(coefficients(i, j, k, W)))
            if count > 1:
                print("Subdivided tile", i, j, k, "into", count)
            total += count
        print("PASS lower bound", -margin, "eV on", total, "terminal tiles")
