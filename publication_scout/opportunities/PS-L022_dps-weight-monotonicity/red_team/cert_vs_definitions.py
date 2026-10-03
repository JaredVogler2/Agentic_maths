#!/usr/bin/env python3
"""Red team 2026-10-03: do the committed flint certificate polynomials equal (positive factor) x C^w_{m,l} computed
from the DEFINITIONS (h^l = (aI+L)^{-1} 1_[1..l], q_ik = rho_k th_i/(th_i+th_k), C^w = sum_{i<=m<j} q_ij q_ji
(w_i+w_j)(h_i-h_j)) at random positive integer points?  Expected identity (derived in REDTEAM_PROOF_2026-10-03.md):
  P = C^w * Lm * det(D B_d) / s_l,  Lm = prod_{cross pairs} S_ij^2,  s_l = row scaling of row l.
The certificate's setup code (positivity_flint.py up to 'ok = True') is exec'd; C^w is computed here independently
with Fractions.  Usage: python3 cert_vs_definitions.py M n_points"""
import os, sys, random
from fractions import Fraction as F
M = int(sys.argv[1]); NPTS = int(sys.argv[2]) if len(sys.argv) > 2 else 4
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "work", "A4_symbolic", "positivity_flint.py")
sys.argv = ["positivity_flint.py", str(M)]
g = {"__name__": "setup"}
exec(compile(open(SRC).read().split("\nok = True\n")[0], SRC, "exec"), g)
B, det, cofactor_col, S, prod, rho, th, zero, srow = (g[k] for k in ("B", "det", "cofactor_col", "S", "prod", "rho", "th", "zero", "srow"))
rng = random.Random(7)


def solve(A, b):
    n = len(A); A = [r[:] + [b[i]] for i, r in enumerate(A)]
    for c in range(n):
        p = next(r for r in range(c, n) if A[r][c] != 0); A[c], A[p] = A[p], A[c]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c] / A[c][c]; A[r] = [A[r][k] - f * A[c][k] for k in range(n + 1)]
    return [A[i][n] / A[i][i] for i in range(n)]


def Cw_def(av, rv, uv, m, l, w):
    thv = [1 + sum(uv[k:]) for k in range(M)]
    q = [[F(rv[k]) * thv[i] / (thv[i] + thv[k]) if i != k else F(0) for k in range(M)] for i in range(M)]
    A = [[(av + sum(q[j]) if i == j else -q[j][i]) for i in range(M)] for j in range(M)]
    h = solve(A, [F(1) if k < l else F(0) for k in range(M)])
    return sum((q[i][j] * q[j][i] * (w[i] + w[j]) * (h[i] - h[j]) for i in range(m) for j in range(m, M)), F(0)), thv


dB = det(B)
tparts = [("s", [1] * M)] + [(f"v{k}", [1 if x >= k else 0 for x in range(M)]) for k in range(1, M)]
checked = bad = 0
detpos = True
for l in range(1, M):
    col = cofactor_col(B, l - 1)
    for m in range(1, M):
        cp = [(i, j) for i in range(m) for j in range(m, M)]
        for tname, w in tparts:
            P = zero
            for (i, j) in cp:
                if not (w[i] + w[j]):
                    continue
                others = prod(S(p, q) ** 2 for p, q in cp if (p, q) != (i, j))
                acc = zero
                for r in range(i, j):
                    acc = acc + col[r]
                P = P + rho[i] * rho[j] * th[i] * th[j] * others * acc * (w[i] + w[j])
            for _ in range(NPTS):
                av = rng.randint(1, 9); rv = [rng.randint(1, 9) for _ in range(M)]; uv = [rng.randint(0, 5) for _ in range(M - 1)]
                vals = [av] + rv + uv
                Pv = F(int(P(*vals))); dv = F(int(dB(*vals)))
                cw, thv = Cw_def(F(av), rv, uv, m, l, w)
                Lm = prod_ = 1
                for (i, j) in cp:
                    Lm *= (thv[i] + thv[j]) ** 2
                sl = 1
                for (p_, q_) in srow[l - 1]:
                    sl *= thv[p_] + thv[q_]
                checked += 1
                detpos = detpos and dv > 0
                if Pv != cw * Lm * dv / sl:
                    bad += 1; print("MISMATCH", m, l, tname, vals, Pv, cw * Lm * dv / sl)
print(f"M={M}: checked {checked} (polynomial, point) pairs over {(M-1)**2 * M} polynomials; mismatches {bad}; det>0 at all points: {detpos}")
