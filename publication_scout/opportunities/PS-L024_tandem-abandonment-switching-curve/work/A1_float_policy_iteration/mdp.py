"""A1: floating-point policy iteration for the single-server two-stage tandem queue with abandonments
(Zayas-Caban & Cochran, PEIS 2023, Section 3 / operator T of Section 4.1, N = 1 server).

State (x1, x2) on the truncated box {0..L}^2.  Actions: a = 1 (server at station 1), a = 2 (server at station 2).
Rates in state x under action a (preemption + abandonment during service, as in the paper):
  arrival to 1        lam1            -> x + e1
  arrival to 2        lam2            -> x + e2
  abandonment at 1    x1*b1           -> x - e1      (lump cost K1, folded into the cost rate b1*K1*x1)
  abandonment at 2    x2*b2           -> x - e2
  service at 1 (a=1, x1>=1) mu1:  w.p. p -> x - e1 + e2, w.p. 1-p -> x - e1
  service at 2 (a=2, x2>=1) mu2:  -> x - e2
Cost rate c(x) = (h1 + b1*K1) x1 + (h2 + b2*K2) x2   (exactly the first two terms of T f in the paper).

Truncation rules (only affect states on the box boundary):
  'block': arrivals that would leave the box are rejected; a station-1 completion routed to a full station 2
           (x2 = L) leaves the system instead.
  'srt'  : smoothed-rate truncation: lam1 -> lam1*(1 - x1/L), lam2 -> lam2*(1 - x2/L), p -> p*(1 - x2/L).

Criteria: long-run average cost (default) or alpha-discounted cost.
"""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla


def build(par, L, rule="block"):
    """Return (c, Q1, Q2): cost vector and generator matrices (sparse CSR, rows sum to 0) for actions 1 and 2."""
    lam1, lam2, mu1, mu2, b1, b2, h1, h2, K1, K2, p = [float(par[k]) for k in
        ("lam1", "lam2", "mu1", "mu2", "b1", "b2", "h1", "h2", "K1", "K2", "p")]
    n = (L + 1) ** 2
    idx = lambda a, b: a * (L + 1) + b
    c = np.zeros(n)
    rows = {1: ([], [], []), 2: ([], [], [])}

    def add(act, i, j, r):
        if r != 0.0:
            R, C, V = rows[act]
            R.append(i); C.append(j); V.append(r)
            R.append(i); C.append(i); V.append(-r)

    for x1 in range(L + 1):
        for x2 in range(L + 1):
            i = idx(x1, x2)
            c[i] = (h1 + b1 * K1) * x1 + (h2 + b2 * K2) * x2
            if rule == "block":
                l1 = lam1 if x1 < L else 0.0
                l2 = lam2 if x2 < L else 0.0
                pe = p if x2 < L else 0.0
            elif rule == "srt":
                l1 = lam1 * (1 - x1 / L)
                l2 = lam2 * (1 - x2 / L)
                pe = p * (1 - x2 / L)
            else:
                raise ValueError(rule)
            for act in (1, 2):
                if l1 > 0: add(act, i, idx(x1 + 1, x2), l1)
                if l2 > 0: add(act, i, idx(x1, x2 + 1), l2)
                if x1 > 0: add(act, i, idx(x1 - 1, x2), x1 * b1)
                if x2 > 0: add(act, i, idx(x1, x2 - 1), x2 * b2)
            if x1 > 0:
                if pe > 0: add(1, i, idx(x1 - 1, x2 + 1), mu1 * pe)
                if pe < 1: add(1, i, idx(x1 - 1, x2), mu1 * (1 - pe))
            if x2 > 0:
                add(2, i, idx(x1, x2 - 1), mu2)
    Q = {}
    for act in (1, 2):
        R, C, V = rows[act]
        Q[act] = sp.csr_matrix((V, (R, C)), shape=(n, n))
    return c, Q[1], Q[2]


def evaluate(c, Q1, Q2, pol, alpha=None):
    """pol: int array of actions (1/2).  Average cost: returns (g, w) with w[0] = 0.  Discounted: (None, v)."""
    n = len(c)
    sel = (pol == 1)
    Q = sp.diags(sel.astype(float)) @ Q1 + sp.diags((~sel).astype(float)) @ Q2
    if alpha is not None:
        A = alpha * sp.identity(n) - Q
        v = spla.spsolve(A.tocsc(), c)
        return None, v
    # unknowns: g (in slot 0) and w[1:], w[0] = 0.   Equation: Q w - g = -c
    A = Q.tolil()
    A[:, 0] = -np.ones((n, 1))
    sol = spla.spsolve(A.tocsc(), -c)
    g = sol[0]
    w = sol.copy(); w[0] = 0.0
    return g, w


def solve(par, L, rule="block", alpha=None, tol=1e-10, maxit=200, pol0=None):
    c, Q1, Q2 = build(par, L, rule)
    n = len(c)
    pol = np.full(n, 1, dtype=int) if pol0 is None else pol0.copy()
    for it in range(maxit):
        g, w = evaluate(c, Q1, Q2, pol, alpha)
        d1 = Q1 @ w; d2 = Q2 @ w
        scale = 1.0 + np.abs(w).max()
        cur = np.where(pol == 1, d1, d2)
        best = np.minimum(d1, d2)
        improve = cur - best > tol * scale
        if not improve.any():
            return dict(g=g, w=w, pol=pol, d1=d1, d2=d2, it=it, L=L)
        pol = np.where(improve, np.where(d1 < d2, 1, 2), pol)
    raise RuntimeError("policy iteration did not converge")


def delta_grid(res):
    """Delta(x) = D1(x) - D2(x) on the (L+1)x(L+1) grid. Delta < 0: serving station 1 strictly better."""
    L = res["L"]
    return (res["d1"] - res["d2"]).reshape(L + 1, L + 1)


def violations(Dg, M, rel_tol):
    """Strict violations of the conjecture on the inner box 1 <= x1, x2 <= M (and neighbours inside M+1).
    x1-violation at x: serve 1 strictly optimal at x, serve 2 strictly optimal at x + e1.
    x2-violation at x: serve 2 strictly optimal at x, serve 1 strictly optimal at x + e2."""
    v1, v2 = [], []
    for a in range(1, M + 1):
        for b in range(1, M + 1):
            if Dg[a, b] < -rel_tol and Dg[a + 1, b] > rel_tol:
                v1.append((a, b))
            if Dg[a, b] > rel_tol and Dg[a, b + 1] < -rel_tol:
                v2.append((a, b))
    return v1, v2


def policy_picture(res, M):
    """ASCII picture of the optimal action, rows x2 = M..0, columns x1 = 0..M."""
    L = res["L"]
    P = res["pol"].reshape(L + 1, L + 1)
    Dg = delta_grid(res)
    out = []
    for b in range(M, -1, -1):
        row = ""
        for a in range(0, M + 1):
            if a == 0 and b == 0: ch = "."
            elif a == 0: ch = "2"
            elif b == 0: ch = "1"
            else: ch = "1" if Dg[a, b] < 0 else ("2" if Dg[a, b] > 0 else "=")
            row += ch
        out.append(f"x2={b:3d} " + row)
    out.append("        " + "".join(str(a % 10) for a in range(M + 1)) + "  (x1 ->)")
    return "\n".join(out)
