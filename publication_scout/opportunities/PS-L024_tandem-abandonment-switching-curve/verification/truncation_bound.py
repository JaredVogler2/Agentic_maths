#!/usr/bin/env python3
"""Lift discounted-cost violations from the truncated chain to the INFINITE-state model by an exact truncation-error
bound (all arithmetic in exact rationals).

Lemma (coupling; see verification/SPEC.md, "Truncation bound").  Fix alpha > 0, L, and any (history-dependent)
policy pi used in both the infinite model and the block-truncated model, driven by the same Poisson clocks.
 (a) The two models have identical rates at every state with x1 < L and x2 < L, so the paths coincide until tau,
     the first time the state has x1 = L or x2 = L.  At tau, S = x1 + x2 >= L.
 (b) S = x1 + x2 has up-rate <= Lam = lam1 + lam2 and down-rate >= bmin * S (bmin = min(b1, b2)); hence S is
     dominated pathwise by Z, an M/M/inf birth-death process with birth Lam and death k*bmin, Z(0) = S(0).
     So tau >= tau_Z(L) (first passage of Z to L), and the cost rate c~1 x1 + c~2 x2 <= cmax * Z.
 (c) Every expected discounted cost from a state y with |y| = s <= 2L, in either model and under any policy, is at
     most B(s) = cmax * ( s/(alpha+bmin) + Lam/(alpha*(alpha+bmin)) ) (from E Z(t) <= s e^{-bmin t} + Lam/bmin).
 (d) Hence |V^pi(x) - V_L^pi(x)| <= B(2L) * psi(|x|), psi(s) = E_s[exp(-alpha tau_Z(L))] = prod_{k=s}^{L-1} phi_k,
     phi_k = Lam / (Lam + alpha + k*bmin*(1 - phi_{k-1})), phi_{-1} := 0  (first-step analysis of up-crossings),
     and taking infima over pi: |v(x) - v_L(x)| <= eps(x) := B(2L) * psi(|x|).
 (e) Delta(x) = mu1 [p v(x-e1+e2) + q v(x-e1) - v(x)] - mu2 [v(x-e2) - v(x)], so
     |Delta(x) - Delta_L(x)| <= 2 (mu1 + mu2) * eps_max with eps_max = B(2L) * psi(|x| + 1).
If |Delta_L| exceeds this at both states of a claimed violation, the strict violation holds in the infinite model.

The exact truncated values come from work/A2 exact policy iteration; they are re-checked here by the independent
substitution checker (verify_certificates.check) before the bound is applied.
"""
import os, sys, json
from fractions import Fraction as Q
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
sys.path.insert(0, os.path.join(here, "..", "work", "A2_exact_certification"))
from verify_certificates import check
from exact_pi import exact_pi, strict_violations, delta


def psi(Lam, bmin, alpha, s, L):
    phi_prev = Q(0); prod = Q(1)
    for k in range(0, L):
        phi = Lam / (Lam + alpha + k * bmin * (1 - phi_prev))
        if k >= s:
            prod *= phi
        phi_prev = phi
    return prod


def run(case, par, alpha, L):
    P = {k: Q(v) for k, v in par.items()}
    r = exact_pi(par, L, "block", alpha)
    cert = dict(case=case, crit=f"disc{alpha}", alpha=str(alpha), par=par, L=L, rule="block",
                policy="".join(str(a) for a in r["pol"]), g=None, f=[str(x) for x in r["f"]],
                claims=[["x1", a, b] for a, b in strict_violations(r, 8)[0]] +
                       [["x2", a, b] for a, b in strict_violations(r, 8)[1]])
    check(cert, scan_M=8, verbose=True)          # independent substitution check of the exact L-box solution
    Lam = P["lam1"] + P["lam2"]; bmin = min(P["b1"], P["b2"])
    cmax = max(P["h1"] + P["b1"] * P["K1"], P["h2"] + P["b2"] * P["K2"])
    B2L = cmax * (Q(2 * L) / (alpha + bmin) + Lam / (alpha * (alpha + bmin)))
    out = []
    for half, a, b in cert["claims"]:
        y = (a + 1, b) if half == "x1" else (a, b + 1)
        s = max(a + b, y[0] + y[1]) + 1
        eps = B2L * psi(Lam, bmin, alpha, s, L)
        err = 2 * (P["mu1"] + P["mu2"]) * eps
        d0, d1 = delta(r, a, b), delta(r, *y)
        lifted = min(abs(d0), abs(d1)) > err
        out.append(dict(claim=f"{half}@({a},{b})", Delta_L=[float(d0), float(d1)], err_bound=float(err),
                        lifted_to_infinite_model=lifted))
    return cert["claims"], out


if __name__ == "__main__":
    cases = json.load(open(os.path.join(here, "..", "work", "A2_exact_certification", "cases.json")))
    L = int(os.environ.get("TB_L", "30"))
    n_lifted = n_claims = 0
    for name in (sys.argv[1:] or ["C1", "C2", "C3", "C4", "C5", "C6", "D1", "D2"]):
        for alpha in (Q(1, 10), Q(1, 100)):
            claims, res = run(name, cases[name]["par"], alpha, L)
            for rr in res:
                n_claims += 1; n_lifted += rr["lifted_to_infinite_model"]
                print(f"    {name} alpha={alpha}: {rr['claim']}  Delta_L = {rr['Delta_L'][0]:+.4f}, {rr['Delta_L'][1]:+.4f}"
                      f"  truncation error bound = {rr['err_bound']:.3e}  -> lifted: {rr['lifted_to_infinite_model']}",
                      flush=True)
    print(f"truncation bound: {n_lifted}/{n_claims} discounted claims lifted to the infinite-state model (L={L})")
    assert n_claims > 0
