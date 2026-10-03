#!/usr/bin/env python3
"""Independent float cross-check (different parametrisation, no shared code with energy_check.py):
mpmath 40-digit central-difference Hessian of the Coulomb energy of the PBP in spherical coordinates of all 7
points, after a fixed generic rotation (so no point sits at a coordinate pole). Expect 3 eigenvalues ~ 0 (rotations)
and 11 positive. Also the cube (expect a negative eigenvalue). Not a proof; a sanity check of the arb verifier."""
import sys
import mpmath as mp
mp.mp.dps = 40

def rot():
    a, b, c = mp.mpf('0.3'), mp.mpf('0.7'), mp.mpf('1.1')
    Rz = lambda t: mp.matrix([[mp.cos(t), -mp.sin(t), 0], [mp.sin(t), mp.cos(t), 0], [0, 0, 1]])
    Rx = lambda t: mp.matrix([[1, 0, 0], [0, mp.cos(t), -mp.sin(t)], [0, mp.sin(t), mp.cos(t)]])
    return Rz(a) * Rx(b) * Rz(c)

def angles(P):
    Q = rot(); out = []
    for p in P:
        v = Q * mp.matrix(p)
        out += [mp.acos(v[2]), mp.atan2(v[1], v[0])]
    return out

def energy(u, s=1):
    X = [(mp.sin(u[2*i])*mp.cos(u[2*i+1]), mp.sin(u[2*i])*mp.sin(u[2*i+1]), mp.cos(u[2*i])) for i in range(len(u)//2)]
    E = 0
    for i in range(len(X)):
        for j in range(i+1, len(X)):
            r = mp.sqrt(sum((X[i][k]-X[j][k])**2 for k in range(3)))
            E += r**(-s)
    return E

def hessian(u, s=1, h=mp.mpf('1e-12')):
    n = len(u); H = mp.matrix(n, n)
    for i in range(n):
        for j in range(i, n):
            def f(di, dj):
                v = list(u); v[i] += di; v[j] += dj; return energy(v, s)
            H[i, j] = H[j, i] = (f(h, h) - f(h, -h) - f(-h, h) + f(-h, -h)) / (4*h*h)
    return H

def riemannian_eigs(P, s=1):
    # spherical-coordinate Hessian at a critical point; rescale phi-coordinates by sin(theta) so the metric is Euclidean
    u = angles(P); H = hessian(u, s); n = len(u)
    D = mp.diag([1 if k % 2 == 0 else 1/mp.sin(u[k-1]) for k in range(n)])
    return sorted(mp.eigsy(D*H*D)[0])

pbp = [(0, 0, 1), (0, 0, -1)] + [(mp.cos(2*mp.pi*k/5), mp.sin(2*mp.pi*k/5), 0) for k in range(5)]
c = 1/mp.sqrt(3); cube = [(a*c, b*c, d*c) for a in (1, -1) for b in (1, -1) for d in (1, -1)]
def main():
    checks = fails = 0
    e = riemannian_eigs(pbp)
    print("PBP eigenvalues:", [mp.nstr(x, 8) for x in e])
    ok = all(abs(x) < 1e-8 for x in e[:3]) and e[3] > 1e-3; checks += 1; fails += not ok
    print(("PASS" if ok else "FAIL"), "PBP: 3 zero modes, smallest nonzero", mp.nstr(e[3], 10))
    print("PBP energy", mp.nstr(energy(angles(pbp)), 20))
    e = riemannian_eigs(cube)
    ok = e[0] < -1e-3; checks += 1; fails += not ok
    print(("PASS" if ok else "FAIL"), "cube: negative eigenvalue", mp.nstr(e[0], 10))
    for s in (mp.mpf(0.5), mp.mpf(3)):
        e = riemannian_eigs(pbp, s)
        print(f"PBP s={s}: eigenvalues 0..4", [mp.nstr(x, 6) for x in e[:5]])
    print(f"SUMMARY {checks - fails}/{checks} passed")
    sys.exit(1 if fails or checks == 0 else 0)


if __name__ == '__main__':
    main()
