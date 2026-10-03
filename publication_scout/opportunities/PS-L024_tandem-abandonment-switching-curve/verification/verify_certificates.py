#!/usr/bin/env python3
"""Definition-level checker for PS-L024 certificates (independent of the search / solver code).

Uses only the Python standard library (fractions, json, gzip).  It shares no code with work/A1 or work/A2: the
transition structure is rebuilt here from the model definition (ZC&C 2023, Section 3 and operator T, N = 1), and
nothing is solved: the certificate's exact numbers are SUBSTITUTED into the optimality equations.

A certificate gives: rational parameters, box size L, boundary rule ("block"), criterion (average or discounted with
rate alpha), a stationary policy (one action per state), the exact relative values w (with g) or discounted values v,
and claimed strict violations of the conjecture.

Checks, for every state x of the truncated chain (all exact):
  (E) evaluation equation   average:    g = c(x) + sum_y q(y|x,pi(x)) (w(y) - w(x))
                            discounted: alpha v(x) = c(x) + sum_y q(y|x,pi(x)) (v(y) - v(x))
  (O) optimality            sum_y q(y|x,pi(x)) (f(y)-f(x)) <= sum_y q(y|x,a) (f(y)-f(x)) for both actions a
      (E)+(O) say that (g, w) [or v] solves the ACOE [DCOE] of the truncated MDP, so pi is optimal.
  (I) irreducibility        the action-independent events (arrivals, abandonments) connect every state to every
                            other state; hence every stationary policy is irreducible, every state has positive
                            stationary mass, and an action that is strictly worse in (O) at x is used by NO optimal
                            stationary policy (average: g' - g = sum_y pi'(y)[gap(y)] > 0; discounted: resolvent
                            positivity).
  (V) each claimed violation: x1-half: Delta(x) < 0 < Delta(x+e1); x2-half: Delta(x) > 0 > Delta(x+e2), where
      Delta = D1 - D2, Dc(x) = sum_y q(y|x,c) (f(y)-f(x)), and x, x+e lie in the interior (x1, x2 >= 1).
  (S) optional scan: the verifier recomputes the full list of strict violations in [1, M]^2 and compares it with the
      claims (so a certificate cannot hide or invent violations inside the scanned box).
The checker prints how many states / equations / claims it checked and exits non-zero on any failure.
"""
import sys, json, gzip
from fractions import Fraction as Q


def events(par, L, x1, x2):
    """List of (action or None, dx1, dx2, rate) from the model definition; None = happens under both actions.
    'block' boundary rule: an arrival that would leave the box does not happen; a station-1 completion routed to a
    full station 2 (x2 = L) leaves the system."""
    ev = []
    if x1 < L: ev.append((None, 1, 0, par["lam1"]))
    if x2 < L: ev.append((None, 0, 1, par["lam2"]))
    if x1 >= 1: ev.append((None, -1, 0, x1 * par["b1"]))
    if x2 >= 1: ev.append((None, 0, -1, x2 * par["b2"]))
    if x1 >= 1:
        route = par["p"] if x2 < L else Q(0)
        ev.append((1, -1, 1, par["mu1"] * route))
        ev.append((1, -1, 0, par["mu1"] * (1 - route)))
    if x2 >= 1:
        ev.append((2, 0, -1, par["mu2"]))
    return [e for e in ev if e[3] != 0]


def check(cert, scan_M=None, verbose=True):
    par = {k: Q(v) for k, v in cert["par"].items()}
    L = int(cert["L"])
    assert cert["rule"] == "block", "only the block rule is implemented in the checker"
    assert all(par[k] > 0 for k in ("lam1", "lam2", "b1", "b2")), "irreducibility argument needs lam, beta > 0"
    assert 0 <= par["p"] <= 1
    alpha = None if cert["alpha"] is None else Q(cert["alpha"])
    pol = cert["policy"]
    n = (L + 1) ** 2
    assert len(pol) == n and len(cert["f"]) == n, "certificate size mismatch"
    f = {}
    for k, s in enumerate(cert["f"]):
        f[(k // (L + 1), k % (L + 1))] = Q(s)
    g = None if cert["g"] is None else Q(cert["g"])
    if alpha is None:
        assert g is not None and f[(0, 0)] == 0

    def D(x, a):
        x1, x2 = x
        return sum(r * (f[(x1 + d1, x2 + d2)] - f[x]) for act, d1, d2, r in events(par, L, x1, x2)
                   if act is None or act == a)

    def Dserve(x, a):
        """Contribution of the service event only (the common part cancels in Delta)."""
        x1, x2 = x
        return sum(r * (f[(x1 + d1, x2 + d2)] - f[x]) for act, d1, d2, r in events(par, L, x1, x2) if act == a)

    n_eq = n_opt = 0
    for x1 in range(L + 1):
        for x2 in range(L + 1):
            x = (x1, x2)
            cost = (par["h1"] + par["b1"] * par["K1"]) * x1 + (par["h2"] + par["b2"] * par["K2"]) * x2
            a = int(pol[x1 * (L + 1) + x2])
            assert a in (1, 2)
            lhs = g if alpha is None else alpha * f[x]
            if lhs != cost + D(x, a):
                raise AssertionError(f"evaluation equation fails at {x}")
            n_eq += 1
            if D(x, a) > min(D(x, 1), D(x, 2)):
                raise AssertionError(f"optimality (no strict improvement) fails at {x}")
            n_opt += 1
    # irreducibility of the action-independent part
    adj = {}
    for x1 in range(L + 1):
        for x2 in range(L + 1):
            adj[(x1, x2)] = [(x1 + d1, x2 + d2) for act, d1, d2, r in events(par, L, x1, x2) if act is None]
    def reach(start, rev=False):
        G = adj
        if rev:
            G = {}
            for u, vs in adj.items():
                for v in vs: G.setdefault(v, []).append(u)
        seen = {start}; st = [start]
        while st:
            u = st.pop()
            for v in G.get(u, []):
                if v not in seen: seen.add(v); st.append(v)
        return seen
    assert len(reach((0, 0))) == n and len(reach((0, 0), rev=True)) == n, "not irreducible"

    def Delta(x):
        return Dserve(x, 1) - Dserve(x, 2)

    # (B) boundary: idling (serving an empty station) is strictly worse than the non-idling action
    n_bdry = 0
    for k in range(1, L + 1):
        if not (D((k, 0), 1) < D((k, 0), 2) and int(pol[k * (L + 1)]) == 1):
            raise AssertionError(f"boundary state {(k, 0)}: station 1 not the unique optimal action")
        if not (D((0, k), 2) < D((0, k), 1) and int(pol[k]) == 2):
            raise AssertionError(f"boundary state {(0, k)}: station 2 not the unique optimal action")
        n_bdry += 2

    n_claims = 0
    for half, a, b in cert["claims"]:
        assert a >= 1 and b >= 1
        if half == "x1":
            y = (a + 1, b); ok = Delta((a, b)) < 0 < Delta(y)
        elif half == "x2":
            y = (a, b + 1); ok = Delta((a, b)) > 0 > Delta(y)
        else:
            raise AssertionError("bad half")
        if not (ok and y[0] <= L and y[1] <= L):
            raise AssertionError(f"claimed violation {half}@({a},{b}) does not hold")
        n_claims += 1
    n_scan = 0
    if scan_M:
        found = []
        for a in range(1, scan_M + 1):
            for b in range(1, scan_M + 1):
                if Delta((a, b)) < 0 < Delta((a + 1, b)): found.append(["x1", a, b])
                if Delta((a, b)) > 0 > Delta((a, b + 1)): found.append(["x2", a, b])
                n_scan += 1
        if sorted(found) != sorted([list(c) for c in cert["claims"]]):
            raise AssertionError(f"scan of [1,{scan_M}]^2 finds {found}, certificate claims {cert['claims']}")
    if verbose:
        print(f"  OK {cert['case']}/{cert['crit']}: L={L}, states={n}, evaluation eqs={n_eq}, optimality checks={n_opt}, "
              f"irreducible, boundary states with unique non-idling action={n_bdry}, claims verified={n_claims}, scanned states={n_scan}")
    return n, n_claims


def load(path):
    with gzip.open(path, "rt") as fh:
        return json.load(fh)


if __name__ == "__main__":
    import glob, os
    here = os.path.dirname(os.path.abspath(__file__))
    paths = sys.argv[1:] or sorted(glob.glob(os.path.join(here, "..", "work", "A2_exact_certification", "certs", "*.json.gz")))
    tot_states = tot_claims = n_cert = 0
    for pth in paths:
        cert = load(pth)
        s, c = check(cert, scan_M=8)
        tot_states += s; tot_claims += c; n_cert += 1
    print(f"verified {n_cert} certificates, {tot_states} states, {tot_claims} claimed strict violations")
    assert n_cert > 0, "no certificates checked"
