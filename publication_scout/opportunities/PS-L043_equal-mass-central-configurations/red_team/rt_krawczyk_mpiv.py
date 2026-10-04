"""Red-team independent certifier for equal-mass planar central configurations (PS-L043).

Written from the definition; imports nothing from work/.  Uses mpmath.iv (outward-rounded interval
arithmetic), not arb, and a DIFFERENT handling of the rotational degeneracy than the discovery code:

  F_i(q) = q_i + sum_{j != i} (q_j - q_i)/|q_j - q_i|^3      (unit masses, lambda = 1), i = 1..n.
  Identity (exact): sum_i q_i x F_i(q) = 0  (2D cross product), for every non-collision q.
  Gauge: rotate so that body k* (largest |q|) lies on the positive x-axis; fix y_{k*} = 0 and DROP
  equation F_{k*,y}.  Reduced system G: R^{2n-1} -> R^{2n-1}.
  If G(q)=0 then x_{k*} F_{k*,y} = -sum_{i != k*} q_i x F_i + y_{k*}F_{k*,x} = 0, and x_{k*} > 0 on the box
  (checked in interval arithmetic), so F(q)=0: a genuine CC.  Krawczyk: if
  K = x0 - C G(x0) + (I - C G'(X))(X - x0) is contained in int(X), G has a unique zero in X.
Distinctness of classes: P = U * I^{1/2}, I = sum |q_i - c|^2, is invariant under similarity and
permutation; P is enclosed over each certified box; pairwise-disjoint P enclosures => distinct classes.

Usage: python3 rt_krawczyk_mpiv.py <json from multistart> [ref_json]
"""
import json, sys, itertools
import numpy as np
from mpmath import iv, mp

iv.prec = 106


def F_float(q):
    n = len(q)
    F = q.copy()
    for i in range(n):
        for j in range(n):
            if i != j:
                d = q[j] - q[i]
                F[i] += d / np.linalg.norm(d) ** 3
    return F


def J_float(q):
    n = len(q)
    J = np.zeros((2 * n, 2 * n))
    for i in range(n):
        J[2*i:2*i+2, 2*i:2*i+2] += np.eye(2)
        for j in range(n):
            if i == j:
                continue
            d = q[j] - q[i]
            r = np.linalg.norm(d)
            M = np.eye(2) / r**3 - 3 * np.outer(d, d) / r**5
            J[2*i:2*i+2, 2*j:2*j+2] += M
            J[2*i:2*i+2, 2*i:2*i+2] -= M
    return J


def normalise(q):
    """Center, rescale so lambda=1, rotate largest body onto +x axis, Newton-polish (float)."""
    q = np.array(q, float)
    q -= q.mean(0)
    n = len(q)
    A = F_float(q) - q  # accelerations
    lam = -np.sum(q * A) / np.sum(q * q)
    q = q * lam ** (1 / 3)
    k = int(np.argmax(np.linalg.norm(q, axis=1)))
    th = np.arctan2(q[k, 1], q[k, 0])
    R = np.array([[np.cos(th), np.sin(th)], [-np.sin(th), np.cos(th)]])
    q = q @ R.T
    q[k, 1] = 0.0
    keep = [c for c in range(2 * n) if c != 2 * k + 1]
    for _ in range(30):
        F = F_float(q).ravel()[keep]
        Jm = J_float(q)[np.ix_(keep, keep)]
        dx = np.linalg.solve(Jm, -F)
        v = q.ravel()[keep] + dx
        qq = q.ravel().copy(); qq[keep] = v; q = qq.reshape(n, 2)
        if np.max(np.abs(dx)) < 1e-15:
            break
    return q, k, keep


def iv_F_and_J(xs, n, k):
    """xs: list of 2n iv values (with y_k a fixed 0). Returns F (2n) and J (2n x 2n) in iv."""
    F = [xs[c] for c in range(2 * n)]
    J = [[iv.mpf(0) for _ in range(2 * n)] for _ in range(2 * n)]
    for i in range(2 * n):
        J[i][i] = iv.mpf(1)
    for i, j in itertools.permutations(range(n), 2):
        dx = xs[2*j] - xs[2*i]
        dy = xs[2*j+1] - xs[2*i+1]
        r2 = dx * dx + dy * dy
        r = iv.sqrt(r2)
        r3 = r2 * r
        r5 = r3 * r2
        F[2*i] += dx / r3
        F[2*i+1] += dy / r3
        mxx = 1 / r3 - 3 * dx * dx / r5
        myy = 1 / r3 - 3 * dy * dy / r5
        mxy = -3 * dx * dy / r5
        for (a, b, m) in ((0, 0, mxx), (0, 1, mxy), (1, 0, mxy), (1, 1, myy)):
            J[2*i+a][2*j+b] += m
            J[2*i+a][2*i+b] -= m
    return F, J


def certify(q, k, keep, rad):
    n = len(q)
    x0 = q.ravel()
    N = len(keep)
    # G(x0) in iv (point inputs; rounding of the formula enclosed)
    xs = [iv.mpf(float(v)) for v in x0]
    F0, _ = iv_F_and_J(xs, n, k)
    G0 = [F0[c] for c in keep]
    # box
    Xs = []
    for c in range(2 * n):
        if c == 2 * k + 1:
            Xs.append(iv.mpf(0))
        else:
            Xs.append(iv.mpf([float(x0[c]) - rad, float(x0[c]) + rad]))
    if not (Xs[2 * k].a > 0):
        return False, None, "x_k not positive"
    _, JX = iv_F_and_J(Xs, n, k)
    JG = [[JX[r][c] for c in keep] for r in keep]
    C = np.linalg.inv(J_float(q)[np.ix_(keep, keep)])
    Civ = [[iv.mpf(float(C[r, c])) for c in range(N)] for r in range(N)]
    D = [iv.mpf([-rad, rad])] * N  # X - x0 (x0 exactly representable)
    worst = 0.0
    for r in range(N):
        s = iv.mpf(float(x0[keep[r]]))
        for c in range(N):
            s -= Civ[r][c] * G0[c]
        for c in range(N):
            m = (1 if r == c else 0) - sum((Civ[r][t] * JG[t][c] for t in range(N)), iv.mpf(0))
            s += m * D[c]
        lo = float(s.a) - float(x0[keep[r]]); hi = float(s.b) - float(x0[keep[r]])
        worst = max(worst, abs(lo) / rad, abs(hi) / rad)
        if not (s.a > x0[keep[r]] - rad and s.b < x0[keep[r]] + rad):
            return False, worst, "K not in int(X)"
    return True, worst, "ok"


def P_enclosure(q, k, rad):
    n = len(q)
    Xs = [[iv.mpf([float(q[i, a]) - rad, float(q[i, a]) + rad]) if not (i == k and a == 1) else iv.mpf(0)
           for a in range(2)] for i in range(n)]
    U = iv.mpf(0)
    for i, j in itertools.combinations(range(n), 2):
        dx = Xs[i][0] - Xs[j][0]; dy = Xs[i][1] - Xs[j][1]
        U += 1 / iv.sqrt(dx * dx + dy * dy)
    # I about center of mass: (1/n) sum_{i<j} r_ij^2 (unit masses)
    I = iv.mpf(0)
    for i, j in itertools.combinations(range(n), 2):
        dx = Xs[i][0] - Xs[j][0]; dy = Xs[i][1] - Xs[j][1]
        I += dx * dx + dy * dy
    I = I / n
    return U * iv.sqrt(I)


def main():
    path = sys.argv[1]
    data = json.load(open(path))
    classes = data["classes"]
    rad = 1e-10
    print(f"file {path}: {len(classes)} input classes")
    encl = []
    nok = 0
    for idx, cl in enumerate(classes):
        q, k, keep = normalise(cl["q"])
        ok, worst, msg = certify(q, k, keep, rad)
        P = P_enclosure(q, k, rad)
        encl.append((P, ok))
        nok += ok
        print(f"  class {idx:2d}: certified={ok} K/rad={worst:.2e} ({msg}) P in [{float(P.a):.10f}, {float(P.b):.10f}]")
    # pairwise disjointness
    pairs = 0; overl = 0; mingap = None
    for (a, _), (b, _) in itertools.combinations(encl, 2):
        pairs += 1
        if a.b < b.a or b.b < a.a:
            g = float(max(b.a - a.b, a.a - b.b))
            mingap = g if mingap is None else min(mingap, g)
        else:
            overl += 1
    print(f"checked objects: {len(classes)} classes Krawczyk-tested, {nok} certified; {pairs} pairs of P enclosures, "
          f"{overl} overlapping; min certified gap {mingap}")
    if len(sys.argv) > 2:
        ref = json.load(open(sys.argv[2]))
        key = str(data["summary"]["n"])
        if key in ref:
            Ps = sorted(float(p.a) for p, _ in encl)
            R = sorted(ref[key])
            print("  ref match (rel |dP|/P < 1e-4 each, sorted; MZ state only 4-5 digits are correct):", len(Ps) == len(R) and all(abs(x - y) < 1e-4 * x for x, y in zip(Ps, R)),
                  "max rel dP", max(abs(x - y) / x for x, y in zip(Ps, R)) if len(Ps) == len(R) else "count differs")
        if "8_asymmetric" in ref and key == "8":
            for t in ref["8_asymmetric"]:
                print(f"  MZ asym P={t}: matched by class", [i for i, (p, _) in enumerate(encl) if abs(float(p.a) - t) < 1e-6])


if __name__ == "__main__":
    main()
