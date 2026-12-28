"""Interval interpolation for the three-period theorem. See GLOBAL.md."""
from functools import cache
from itertools import combinations_with_replacement as cwr, permutations
import json
from math import comb
from multiprocessing import get_context
from pathlib import Path
import subprocess
import sys
from flint import arb, arb_mat
import verify_tubes as vt

if not __debug__:
    raise SystemExit("Enable assertions")

pi, K, h = vt.pi, vt.K, vt.h
ZZ = [vt.Z[i]*vt.Z[j] for i, j in vt.pairs]
L, N = 26, 48
n = N-1
tail = arb("0 +/- 1e-65")
epsilon = arb("1e-7")


def weights(path):
    vt.classes = list(cwr(range(8), 3))
    with open(path) as file:
        data = json.load(file, parse_float=arb)
    V = [[arb(x) for x in row] for row in data["weights"]]
    pivots = data["pivots"]
    assert len(V) == len(vt.classes) and len(pivots) == 33
    assert len({tuple(p) for p in pivots}) == 33
    assert all(0 <= i < len(V) and 0 <= j < 6 for i, j in pivots)
    A, b = vt.equations(V, pivots)
    delta = A.solve(b)
    for k, (i, j) in enumerate(pivots):
        assert abs(delta[k, 0]) < arb("4e-9")
        V[i][j] += delta[k, 0]
    print("33 primitive corrections < 4e-9")
    c, w = data["corner"], data["cluster"]
    assert c >= 0 and w >= 0
    W = [row[:] for row in V]
    for d, j, x in [((0,0,2),2,3), ((2,2,2),2,arb(1)/2), ((0,0,4),5,-3),
                    ((0,2,2),5,-15), ((2,2,4),5,-3)]:
        W[vt.classes.index(d)][j] += x*c
    for d, j, x in [((0,0,2),2,-42), ((0,0,4),2,-18), ((0,2,2),2,24),
                    ((0,2,2),5,24), ((1,1,1),2,-68), ((1,1,1),5,96),
                    ((1,1,3),0,60), ((1,1,3),2,60), ((1,1,3),5,-48),
                    ((0,0,2),5,24), ((2,2,2),5,-12)]:
        W[vt.classes.index(d)][j] -= w*x/(12 if j == 2 else 6)
    vt.check_weights(W, data["packing"], "0.00495", "0.01", paired=True, zero_shell=7)
    return dict(zip(vt.classes, V, strict=True))


def direct(V):
    W = [arb_mat(L, L*L) for _ in ZZ]
    budget = [arb(0) for _ in ZZ]
    for d in cwr(range(L), 3):
        r = vt.sq(d)
        c = vt.direct(r) if r else -arb(".047")/pi.sqrt()
        a = [c*K*z/h*vt.size(d) for z in ZZ]
        if 1 <= r <= 105:
            for j in range(3):
                a[j] += vt.size(d)*vt.buck(r, j)
        if d in V:
            a = [x-y for x,y in zip(a, V[d], strict=True)]
        b = (arb("1.35")*d[2]+arb(".30")*(d[0]+d[1])).exp()
        for j, x in enumerate(a):
            budget[j] += abs(x)*b
        for i, k, l in permutations(d):
            for j, x in enumerate(a):
                W[j][i, k*L+l] += x/6
    assert all(v < 900000 for v in budget), budget
    return W


def bounds():
    m = L
    a = 2*(24*m*m+2)*15*(-arb(".3025")*m*m).exp()/m
    u = (pi*5)**2
    b = 2*(24*9+2)*200*(-u/arb("1.21")).exp()/u
    c = 125*200*(-arb(210)/arb("1.21")).exp()/210
    assert a+b+c < arb("1e-65")
    assert 16*a*arb(2*m).exp() < 1
    assert pi*(7-arb(1)/7)/16 < arb("1.35")
    assert pi*(7+arb(1)/7-2)/16 < arb("1.02")
    assert pi*(2-arb(1)/2)/16 < arb(".30")
    assert pi*(2+arb(1)/2-2)/16 < arb(".10")
    assert (pi-arb("1.02"))**2-arb("1.35")**2-2*arb(".30")**2 > 2
    assert (pi+arb("1.02"))**2+2*(pi+arb(".10"))**2+arb("2.01") < 50
    assert 4*pi*K/h < 200 and K/h < 15
    assert 200*(arb("2.01")/arb("1.21")).exp() < 1200
    u = (3*pi-arb("1.02"))**2-arb("2.01")
    assert 2*(24*4+2)*16*200*(-u/arb("1.21")).exp()/u < 1
    assert 900000+1+26*200*16//2+1 < 10**6
    assert 6*50*10**18+18*1200*16*10**12 < 10**21
    a = (arb(4)/N).exp()
    assert 1/(1-a/7)/(1-a/2)**2 < 6
    assert 3*8*8*6*10**21*N**4 < epsilon*7**N
    print("Tail, analytic and second derivative bounds passed")


nodes = [((pi*(2*i+1)/(2*N)).cos()+1)/2 for i in range(N)]
B = arb_mat([[comb(n, j)*x**j*(1-x)**(n-j) for j in range(N)] for x in nodes]).inv()


@cache
def axis(i):
    # Point nearest the primitive corner first in Bernstein coordinates.
    q = [pi*(i+(1-t if i%2 else t))/4 for t in nodes]
    cosine = arb_mat([[(x*j).cos() for j in range(L)] for x in q])
    reciprocal = []
    for x in q:
        row = []
        for k in (0, -1, 1, -2, 2):
            s = (x+2*pi*k)**2
            row.append((s, (-s*100/121).exp()))
        reciprocal.append(row)
    return cosine, reciprocal


def values(i, j, k):
    A, X = axis(i)
    C, Y = axis(j)
    D, Z = axis(k)
    D = D.transpose()
    field = []
    for P in W:
        t = (A*P).entries()
        field.append([u for a in range(N) for u in
                      (C*arb_mat(L, L, t[a*L*L:(a+1)*L*L])*D).entries()])
    out = []
    factor = 4*pi*K/h
    for xs in X:
        for ys in Y:
            xy = [(u+v, f*g) for u,f in xs for v,g in ys if not u+v > 210]
            for zs in Z:
                r = xy[0][0]+zs[0][0]
                s = arb(0)
                for d, t in xy:
                    for w, z in zs:
                        u = d+w
                        if u > 210:
                            break
                        s += t*z/u
                val = factor*s+tail
                x, y, z, u, v, w = [row[len(out)]+a*val for row,a in zip(field, ZZ)]
                det = x*u-y*y
                result = r*(det*w+2*y*z*v-x*v*v-u*z*z)
                if not out:
                    assert x > 0 and det > 0 and result > 0
                out.append(result)
    return out


def interpolate(i, j, k):
    t = (B*arb_mat(N, N*N, values(i, j, k))).entries()
    BT = B.transpose()
    return [u for a in range(N) for u in
            (B*arb_mat(N, N, t[a*N*N:(a+1)*N*N])*BT).entries()]


def tile(args):
    i, j, k = args
    p = interpolate(i, j, k)
    anchor = i+j+k != 0
    if anchor:
        c = p[0]
        dx, dy, dz = [p[t]-c for t in (N*N,N,1)]
        assert abs(c) < epsilon and all(n*abs(d) < epsilon for d in (dx,dy,dz))
        def adjust(d):
            return [c/3+d*t+epsilon*2*t*(t-1)/(n*(n-1)) for t in range(N)]
        adj = [a+b+d for a in adjust(dx) for b in adjust(dy) for d in adjust(dz)]
        p = [x-y for x,y in zip(p,adj,strict=True)]
        for t in (0,1,N,N*N):
            p[t] = arb(0)
    else:
        p = [x-epsilon for x in p]
    scale = 10**9
    lo = [int((x*scale).lower().floor().unique_fmpz()) for x in p]
    payload = f"{N} {int(anchor)}\n"+" ".join(map(str, lo))+"\n"
    report = subprocess.run([str(Path(sys.argv[2]).resolve())], input=payload, text=True,
                            stdout=subprocess.PIPE, check=True)
    leaves, depth = map(int, report.stdout.split())
    return args, leaves, depth


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        raise SystemExit("Usage: verify_global.py WEIGHTS BOX_CHECKER [JOBS]")
    bounds()
    W = direct(weights(sys.argv[1]))
    jobs = int(sys.argv[3]) if len(sys.argv) == 4 else 1
    tiles = list(cwr(range(4), 3))
    total = 0
    print("tile indices, terminal subtiles, maximum binary depth")
    if jobs == 1:
        reports = list(map(tile, tiles))
    else:
        # Fork after computing W, sharing the read-only real-space data.
        with get_context("fork").Pool(jobs) as pool:
            reports = pool.map(tile, tiles, chunksize=1)
    for indices, leaves, depth in reports:
        print(*indices, leaves, depth)
        total += leaves
    print("PASS", len(tiles), "tiles and", total, "terminal subtiles")
