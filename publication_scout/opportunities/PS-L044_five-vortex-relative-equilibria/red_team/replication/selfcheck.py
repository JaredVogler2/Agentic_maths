"""Cross-checks for the red-team replication (run after search.py 5 and certify.py 5).
 1. symbolic: the angular-momentum identity used to drop one equation in certify.py;
 2. exact closed forms (pentagon, centred square, Hermite collinear) lie in the certified Delta enclosures,
    and the discovery agent's quoted decimals for E-, E+ agree with ours;
 3. symmetry groups: which elements are reflections (decides whether mirror images are separate classes);
 4. Morse/Euler-characteristic count on the shape space M_{0,6}: sum over labelled critical points of
    (-1)^index must equal chi(M_{0,N+1}) = (-1)^(N-2) (N-2)!  (= -6 for N = 5).
"""
import json, itertools
import numpy as np
import sympy as sp
from mpmath import iv, mpf
import mpmath
from core import *

N = 5
# ---- 1. identity sum_i (x_i R_iy - y_i R_ix) == 0 -------------------------------------------
xs = sp.symbols('x0:%d' % N); ys = sp.symbols('y0:%d' % N)
R = []
for i in range(N):
    rx = -2 * xs[i]; ry = -2 * ys[i]
    for j in range(N):
        if j != i:
            dx = xs[i] - xs[j]; dy = ys[i] - ys[j]; r2 = dx**2 + dy**2
            rx += dx / r2; ry += dy / r2
    R.append((rx, ry))
# the sum splits into self terms and one term per unordered pair {i,j}; each simplifies to 0
self_terms = [sp.expand(xs[i] * (-2 * ys[i]) - ys[i] * (-2 * xs[i])) for i in range(N)]
pair_terms = []
for i in range(N):
    for j in range(i + 1, N):
        dx = xs[i] - xs[j]; dy = ys[i] - ys[j]; r2 = dx**2 + dy**2
        t = (xs[i] * dy / r2 - ys[i] * dx / r2) + (xs[j] * (-dy) / r2 - ys[j] * (-dx) / r2)
        pair_terms.append(sp.cancel(sp.together(t)))
# exhaustiveness of the grouping: exact evaluation of the full sum at random rational points (Fractions)
from fractions import Fraction
import random
random.seed(1)
def Rfrac(xv, yv):
    out = []
    for i in range(N):
        rx = -2 * xv[i]; ry = -2 * yv[i]
        for j in range(N):
            if j != i:
                dx = xv[i] - xv[j]; dy = yv[i] - yv[j]; r2 = dx * dx + dy * dy
                rx += dx / r2; ry += dy / r2
        out.append((rx, ry))
    return out
for _ in range(200):
    xv = [Fraction(random.randint(-50, 50), random.randint(1, 20)) for _ in range(N)]
    yv = [Fraction(random.randint(-50, 50), random.randint(1, 20)) for _ in range(N)]
    try:
        Rv = Rfrac(xv, yv)
    except ZeroDivisionError:
        continue
    assert sum(xv[i] * Rv[i][1] - yv[i] * Rv[i][0] for i in range(N)) == 0
    assert sum(Rv[i][0] for i in range(N)) + 2 * sum(xv) == 0
print("1. angular-momentum identity: self terms", set(self_terms), " pair terms", set(pair_terms),
      "; exact Fraction evaluation at 200 random rational points: 0")
assert set(self_terms) == {0} and set(pair_terms) == {0}
tr = sp.cancel(sp.together(sum(R[i][0] for i in range(N)) + 2 * sum(xs)))
print("   sum_i R_ix + 2 sum x_i simplifies to:", tr); assert tr == 0

# ---- 2. exact values vs certified enclosures ---------------------------------------------------
cert = json.load(open("certify_N5.json"))
def parse(s):
    m, r = s.split("+-"); return mpf(m), mpf(r)
exact = {"pentagon": mpf(5)**5, "centred square": mpf(5)**10 / mpf(2)**12, "collinear": mpf(84375) / 1024}
quoted = {"E-": "2347.838167527", "E+": "801.559584831"}
names = {}
nchk = 0
for r in cert:
    m, rad = parse(r["Delta_iv"])
    hit = [k for k, v in exact.items() if abs(v - m) <= rad * 1.0000001]
    if hit:
        names[hit[0]] = r; print("2. %-15s exact Delta %s inside enclosure %s" % (hit[0], mpmath.nstr(exact[hit[0]], 20), r["Delta_iv"])); nchk += 1
    else:
        for k, q in quoted.items():
            if mpmath.nstr(m, 25).startswith(q):
                names[k] = r; print("2. %-15s quoted %s... agrees with enclosure %s" % (k, q, r["Delta_iv"])); nchk += 1
assert nchk == 5 and len(names) == 5
# Hermite: collinear normalised RE = zeros of H_5 / sqrt(2)
y = sp.symbols('y'); H5 = sp.hermite(5, y)
roots = sorted([float(t) / np.sqrt(2) for t in sp.Poly(H5, y).nroots(n=30)])
xc = names["collinear"]["x_gauged"]; xcol = sorted(xc[0::2]) if max(abs(np.array(xc[1::2]))) < 1e-12 else None
print("   collinear x-coords:", np.round(xcol, 12).tolist(), " zeros of H5/sqrt2:", np.round(roots, 12).tolist())
assert xcol is not None and np.allclose(xcol, roots, atol=1e-12)

# ---- 3. symmetry elements -------------------------------------------------------------------
def sym_elements(A, tol=1e-9):
    a = A[:, 0] + 1j * A[:, 1]
    rots = refl = 0
    for flag, b in ((0, a), (1, np.conj(a))):
        for perm in itertools.permutations(range(N)):
            bp = b[list(perm)]
            t = np.vdot(bp, a); u = t / abs(t)
            if np.linalg.norm(a - u * bp) < tol:
                if flag: refl += 1
                else: rots += 1
    return rots, refl
chi = 0
print("3. symmetry groups (rotations, reflections) and mirror test:")
table = {}
for k, r in names.items():
    A = np.array(r["x_gauged"]).reshape(N, 2)
    rots, refl = sym_elements(A)
    mirror_same = procrustes_match(A, A * np.array([1, -1]), allow_reflection=False) < 1e-9
    npts = 240 // (rots + refl)          # labelled critical points in M_{0,6} (= C*-and-translation quotient)
    idx = r["morse_index_certified"]
    chi += (-1) ** idx * npts
    table[k] = (rots, refl, mirror_same, npts, idx)
    print("   %-15s rotations=%d reflections=%d  mirror image equivalent under rotation+relabel: %s  labelled pts=%d index=%d"
          % (k, rots, refl, mirror_same, npts, idx))
    assert refl >= 1 and mirror_same
print("4. sum (-1)^index * #labelled = %d ; chi(M_{0,6}) = (-1)^3 * 3! = -6" % chi)
assert chi == -6
# weak Morse inequalities with Betti numbers of M_{0,6}: P(t) = (1+2t)(1+3t)(1+4t) = 1 + 9t + 26t^2 + 24t^3
c = [0] * 7
for v in table.values(): c[v[4]] += v[3]
b = [1, 9, 26, 24, 0, 0, 0]
print("   critical counts by index:", c[:4], " Betti:", b[:4])
assert all(c[i] >= b[i] for i in range(7))
for k in range(7):  # strong Morse inequalities
    assert sum((-1) ** (k - i) * c[i] for i in range(k + 1)) >= sum((-1) ** (k - i) * b[i] for i in range(k + 1))
print("   weak and strong Morse inequalities hold")
print("CHECKED: 1 identity + 1 translation identity, 5 Delta values, 5 symmetry groups, 1 Euler count")

# ---- 5. bonus: same Euler-characteristic count for N = 6 (float search + interval certification) ------
import math, os
if os.path.exists("certify_N6.json"):
    c6 = json.load(open("certify_N6.json"))
    tot = 0
    for r in c6:
        assert r["krawczyk_pass"]
        tot += (-1) ** r["morse_index_certified"] * (2 * math.factorial(6) // r["symmetry_order"])
    print("5. N=6: %d certified classes, sum (-1)^index * #labelled = %d ; chi(M_{0,7}) = 4! = 24" % (len(c6), tot))
    assert tot == 24
