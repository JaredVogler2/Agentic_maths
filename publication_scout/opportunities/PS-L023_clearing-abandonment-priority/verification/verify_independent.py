#!/usr/bin/env python3
"""Independent definition-level verifier for PS-L023 (shares no code with work/A1_exact_dp/clearing_dp.py).

Algorithm (different from the search code): policy evaluation of SP1 using the paper's own transition law
(Chen-Gayon-Lemaire, eq. (1)): after a type-u service started with n = (n1, n2) jobs waiting, the decision
state n' = (k1, k2) has probability
    P_{n n'}(u) = E[ Bin(n1, e^{-g1 X_u}) = k1 , Bin(n2, e^{-g2 X_u}) = k2 ],   X_u ~ Exp(mu_u),
because, given X_u = x, each waiting type-i job independently survives with probability e^{-g_i x}
(exponential lifetime, abandonment only while waiting).  Expanding (1 - e^{-g x})^j binomially and using
E[e^{-s X_u}] = mu_u/(mu_u + s) gives the exact rational formula
    P(k1,k2) = C(n1,k1) C(n2,k2) sum_{a=k1..n1} sum_{b=k2..n2} (-1)^{a-k1+b-k2}
               C(n1-k1, a-k1) C(n2-k2, b-k2) mu_u / (mu_u + a g1 + b g2).
Arithmetic: Python fractions.Fraction (exact).  Every transition row is checked to sum to exactly 1.

Certificates checked:
  * SP1 value V(n):  V(0,0)=0;  V(n) = w1 + sum P_{n-e1,.}(1) V  if n1>=1, else w2 + sum P_{n-e2,.}(2) V.
  * one-step deviation value Q2(n) = w2 + sum P_{n-e2,.}(2) V   (n1, n2 >= 1).
  * D(n) = V(n) - Q2(n).
    - D(n) < 0  =>  the policy "serve type 2 first, then SP1" beats SP1 from initial state n, so SP1 is
      strictly suboptimal from n (a complete, finite certificate).
    - D(n) >= 0 for every n in a downward-closed box B with n1, n2 >= 1  =>  V satisfies the optimality
      equations on B, so SP1 is optimal for every initial state in B (policy-improvement criterion; the
      process only moves to componentwise smaller states, so B is closed).
  * conditions (C):  w1 mu1 >= w2 mu2  and  w1 g1/(mu2+g1) >= w2 g2/(mu1+g2), evaluated exactly.

Usage:
  python3 verify_independent.py certificates.json        # verify every certificate in the file
  python3 verify_independent.py --selftest               # closed-form checks and negative controls
"""
import json
import sys
from fractions import Fraction as Q
from math import comb


def parse_q(s):
    if isinstance(s, int):
        return Q(s)
    s = str(s)
    if "/" in s:
        a, b = s.split("/")
        return Q(int(a), int(b))
    return Q(s)  # Fraction accepts exact decimal strings such as '0.7146'


class SP1Evaluator:
    def __init__(self, mu1, mu2, g1, g2, w1, w2):
        self.mu = {1: mu1, 2: mu2}
        self.g1, self.g2 = g1, g2
        self.w = {1: w1, 2: w2}
        self.V = {(0, 0): Q(0)}
        self._L = {}
        self.rows_checked = 0

    def L(self, u, a, b):
        key = (u, a, b)
        if key not in self._L:
            mu = self.mu[u]
            self._L[key] = mu / (mu + a * self.g1 + b * self.g2)
        return self._L[key]

    def transition(self, u, n1, n2):
        """Exact distribution of the next decision state after a type-u service with (n1, n2) waiting."""
        row = {}
        for k1 in range(n1 + 1):
            for k2 in range(n2 + 1):
                s = Q(0)
                for a in range(k1, n1 + 1):
                    ca = comb(n1 - k1, a - k1) * (-1) ** (a - k1)
                    for b in range(k2, n2 + 1):
                        cb = comb(n2 - k2, b - k2) * (-1) ** (b - k2)
                        s += ca * cb * self.L(u, a, b)
                row[(k1, k2)] = comb(n1, k1) * comb(n2, k2) * s
        tot = sum(row.values())
        assert tot == 1, "transition row does not sum to 1: %s" % tot
        assert all(p >= 0 for p in row.values()), "negative transition probability"
        self.rows_checked += 1
        return row

    def after_service(self, u, n1, n2):
        """E[V(next decision state)] when a type-u job starts service with (n1, n2) others waiting."""
        row = self.transition(u, n1, n2)
        return sum(p * self.value(k) for k, p in row.items())

    def value(self, n):
        if n in self.V:
            return self.V[n]
        n1, n2 = n
        if n1 >= 1:
            v = self.w[1] + self.after_service(1, n1 - 1, n2)
        else:
            v = self.w[2] + self.after_service(2, n1, n2 - 1)
        self.V[n] = v
        return v

    def D(self, n):
        n1, n2 = n
        assert n1 >= 1 and n2 >= 1
        q2 = self.w[2] + self.after_service(2, n1, n2 - 1)
        return self.value(n) - q2


def cond_C(mu1, mu2, g1, g2, w1, w2):
    return (w1 * mu1 - w2 * mu2, w1 * g1 / (mu2 + g1) - w2 * g2 / (mu1 + g2))


def check_certificate(c):
    """c: {'params': {mu1,...,w2: 'p/q'}, 'kind': 'violation'|'box_optimal', 'state': [n1,n2] | 'box': [N1,N2],
           'expect_C': [bool, bool] (optional)}.  Returns (ok, message, objects_checked)."""
    p = {k: parse_q(v) for k, v in c["params"].items()}
    args = [p[k] for k in ("mu1", "mu2", "g1", "g2", "w1", "w2")]
    m1, m2 = cond_C(*args)
    msgs = ["C1 margin=%s (%s) C2 margin=%s (%s)" % (m1, m1 >= 0, m2, m2 >= 0)]
    ok = True
    if "expect_C" in c:
        e1, e2 = c["expect_C"]
        if (m1 >= 0) != e1 or (m2 >= 0) != e2:
            ok = False
            msgs.append("(C) status differs from claim")
    ev = SP1Evaluator(*args)
    checked = 0
    if c["kind"] == "violation":
        n = tuple(c["state"])
        d = ev.D(n)
        checked = 1
        msgs.append("D%s = %s ~ %.6e" % (n, d, float(d)))
        if not d < 0:
            ok = False
            msgs.append("claimed violation NOT confirmed")
    elif c["kind"] == "box_optimal":
        N1, N2 = c["box"]
        worst = None
        for a in range(1, N1 + 1):
            for b in range(1, N2 + 1):
                d = ev.D((a, b))
                checked += 1
                if worst is None or d < worst[0]:
                    worst = (d, (a, b))
                if d < 0:
                    ok = False
        msgs.append("box %dx%d: min D = %.6e at %s" % (N1, N2, float(worst[0]), worst[1]))
    else:
        raise ValueError(c["kind"])
    msgs.append("transition rows checked (each sums to 1 exactly): %d" % ev.rows_checked)
    return ok, "; ".join(msgs), checked


def selftest():
    n_ok = 0
    # closed forms: V_SP1(1,1) = w1 + w2 mu1/(mu1+g2);  Q2(1,1) = w2 + w1 mu2/(mu2+g1)
    mu1, mu2, g1, g2, w1, w2 = Q(3, 7), Q(5, 4), Q(2, 3), Q(1, 9), Q(4, 5), Q(1)
    ev = SP1Evaluator(mu1, mu2, g1, g2, w1, w2)
    assert ev.value((1, 1)) == w1 + w2 * mu1 / (mu1 + g2)
    assert ev.D((1, 1)) == (w1 + w2 * mu1 / (mu1 + g2)) - (w2 + w1 * mu2 / (mu2 + g1))
    n_ok += 2
    # one type only: V(n,0) with n=2: w1 + w1 * mu1/(mu1+g1)
    assert ev.value((2, 0)) == w1 + w1 * mu1 / (mu1 + g1)
    n_ok += 1
    # D(1,1) >= 0 iff second condition of (C)
    for prm in [(Q(1), Q(2), Q(1), Q(3), Q(2), Q(1)), (Q(2), Q(1), Q(1, 2), Q(3), Q(1), Q(1))]:
        e = SP1Evaluator(*prm)
        assert (e.D((1, 1)) >= 0) == (cond_C(*prm)[1] >= 0)
        n_ok += 1
    # Negative control: a homogeneous-service instance satisfying Theorem 1's (S) must give no violation
    prm = (Q(1), Q(1), Q(2), Q(1, 2), Q(3, 2), Q(1))  # w1>=w2, w1 g1/(1+g1)=1 >= w2 g2/(1+g2)=1/3
    ok, msg, k = check_certificate({"params": dict(zip(("mu1", "mu2", "g1", "g2", "w1", "w2"),
                                                        map(str, prm))), "kind": "box_optimal", "box": [6, 6]})
    assert ok and k == 36, msg
    n_ok += 1
    # Negative control: a false violation claim must be rejected
    ok, msg, k = check_certificate({"params": dict(zip(("mu1", "mu2", "g1", "g2", "w1", "w2"),
                                                        map(str, prm))), "kind": "violation", "state": [3, 4]})
    assert not ok and k == 1, msg
    n_ok += 1
    print("selftest: %d checks passed" % n_ok)
    return n_ok


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest":
        selftest()
        sys.exit(0)
    certs = json.load(open(sys.argv[1]))
    n_cert = n_obj = n_fail = 0
    for c in certs:
        ok, msg, k = check_certificate(c)
        n_cert += 1
        n_obj += k
        if not ok:
            n_fail += 1
        print("[%s] %s: %s" % ("PASS" if ok else "FAIL", c.get("name", "?"), msg))
    print("certificates checked: %d; states checked: %d; failures: %d" % (n_cert, n_obj, n_fail))
    assert n_cert > 0, "no certificates checked"
    sys.exit(1 if n_fail else 0)
