#!/usr/bin/env python3
"""Red-team independent replication (2026-10-02) of the PS-L021 transient certificates C1..C4.

Written from the definitions in the 2021-04-04 Chen-Whitt preprint (Sect. 2.1-2.2), WITHOUT reading the
discovery agent's verification code.  Algorithm (deliberately different from the agent's Lindley /
path-enumeration methods): Spitzer's identity for the running maximum of a random walk,

    sum_{n>=0} t^n E[exp(s M_n)] = exp( sum_{j>=1} t^j/j * E[exp(s S_j^+)] ),

with M_n = max(0, S_1, ..., S_n), S_j = X_1 + ... + X_j, X = V - U.  Differentiating in t gives
n*phi_n(s) = sum_{j=1}^n a_j(s) phi_{n-j}(s); extracting s^q/q! gives the exact moment recursion

    E[M_n^q] = (1/n) sum_{j=1}^n sum_{r=0}^q binom(q,r) E[(S_j^+)^r] E[M_{n-j}^{q-r}],

E[M_0^0] = 1, E[M_0^q] = 0 (q >= 1).  With W_0 = 0 the preprint states W_n =_d max{S_k: 0<=k<=n}, so
E[W_n^q] = E[M_n^q].  All arithmetic is exact (fractions.Fraction).

A second, separately coded check (direct distributional Lindley recursion W_n = (W_{n-1}+X)^+) is
included only as an internal consistency test of THIS file.
"""
import json
import sys
from fractions import Fraction as Fr
from math import comb

HERE = __file__.rsplit('/', 1)[0]


def pmf(d):
    """dict of strings -> list of (value, prob) with exact Fractions, merged."""
    out = {}
    for x, p in d.items():
        x, p = Fr(x), Fr(p)
        out[x] = out.get(x, Fr(0)) + p
    return sorted(out.items())


def F0(c2):
    # preprint Sect. 2.2: mass c2/(1+c2) on 0 and 1/(1+c2) on 1+c2
    return [(Fr(0), c2 / (1 + c2)), (1 + c2, 1 / (1 + c2))]


def Fu(c2, M):
    # preprint Sect. 2.2: (M-1)^2/(c2+(M-1)^2) on 1 - c2/(M-1) and c2/(c2+(M-1)^2) on M
    d = c2 + (M - 1) ** 2
    return [(1 - c2 / (M - 1), (M - 1) ** 2 / d), (M, c2 / d)]


def moment(law, r):
    return sum(p * x ** r for x, p in law)


def in_P2(law, c2, M):
    """Membership in P_2(1, c2, [0, M]) (preprint Sect. 2.2): support in [0, M], probabilities >= 0
    summing to 1, mean 1, second moment 1 + c2 (i.e. scv c2).  Also report M > 1 + c2."""
    checks = {
        'probs_nonneg': all(p >= 0 for _, p in law),
        'probs_positive': all(p > 0 for _, p in law),
        'sum_1': sum(p for _, p in law) == 1,
        'support_in_0_M': all(0 <= x <= M for x, _ in law),
        'mean_1': moment(law, 1) == 1,
        'second_moment_1_plus_c2': moment(law, 2) == 1 + c2,
        'M_gt_1_plus_c2': M > 1 + c2,
    }
    checks['ok'] = all(checks.values())
    return checks


def service_ok(G, rho):
    return {
        'probs_positive': all(p > 0 for _, p in G),
        'sum_1': sum(p for _, p in G) == 1,
        'support_nonneg': all(x >= 0 for x, _ in G),
        'mean_rho': moment(G, 1) == rho,
        'rho_lt_1': rho < 1,
    }


def increment_law(F, G):
    """law of X = V - U (V ~ G, U ~ F independent), as dict value -> prob."""
    X = {}
    for v, pv in G:
        for u, pu in F:
            X[v - u] = X.get(v - u, Fr(0)) + pv * pu
    return X


def convolve(A, B):
    C = {}
    for a, pa in A.items():
        for b, pb in B.items():
            C[a + b] = C.get(a + b, Fr(0)) + pa * pb
    return C


def spitzer_moments(F, G, n, kmax):
    """E[W_n^q] for q = 0..kmax with W_0 = 0, via Spitzer's identity (exact)."""
    X = increment_law(F, G)
    a = {}  # a[j][r] = E[(S_j^+)^r]
    S = {Fr(0): Fr(1)}
    for j in range(1, n + 1):
        S = convolve(S, X)
        assert sum(S.values()) == 1
        a[j] = [Fr(1)] + [sum(p * x ** r for x, p in S.items() if x > 0) for r in range(1, kmax + 1)]
    m = {0: [Fr(1)] + [Fr(0)] * kmax}
    for N in range(1, n + 1):
        row = []
        for q in range(kmax + 1):
            tot = Fr(0)
            for j in range(1, N + 1):
                for r in range(q + 1):
                    tot += comb(q, r) * a[j][r] * m[N - j][q - r]
            row.append(tot / N)
        m[N] = row
    return m[n]


def lindley_moments(F, G, n, kmax):
    """Internal consistency check only: distribution of W_n by W_n = (W_{n-1} + X)^+, W_0 = 0."""
    X = increment_law(F, G)
    W = {Fr(0): Fr(1)}
    for _ in range(n):
        Wn = {}
        for w, pw in W.items():
            for x, px in X.items():
                y = w + x
                if y < 0:
                    y = Fr(0)
                Wn[y] = Wn.get(y, Fr(0)) + pw * px
        W = Wn
    return [sum(p * w ** q for w, p in W.items()) for q in range(kmax + 1)]


def main():
    cert_path = HERE + '/../findings/F01_transient-counterexamples-k2-k4/certificates.json'
    certs = json.load(open(cert_path))['certificates']
    # Values reported by the discovery agent (findings/F01.../verify_transient.out), copied as strings.
    reported = {
        'C1': ('50453/264500', '22771/121000', '9321/49000'),
        'C2': ('257421/1369000', '22771/121000', '9321/49000'),
        'C3a': ('1926546038567/10771326225000', '409097853/2287656250', '484551126/7987890625'),
        'C3b': ('176140975801063605109/402444753214185000000', '19338100179071/44289025000000',
                '5630010819561/57113417968750'),
        'C4': ('18982471340565153324736754209801/5851139637927168000000000000000',
               '78840043556010103/22062197265625000',
               '16475446975345626037669/5076198708750000000000'),
    }
    all_ok = True
    results = {}
    for c in certs:
        cid, n, k, side = c['id'], c['n'], c['k'], c['side']
        c2, M, rho = Fr(c['c2']), Fr(c['M']), Fr(c['rho'])
        G, F = pmf(c['G']), pmf(c['F'])
        f0, fu = F0(c2), Fu(c2, M)
        memb = {'F': in_P2(F, c2, M), 'F0': in_P2(f0, c2, M), 'Fu': in_P2(fu, c2, M)}
        gok = service_ok(G, rho)
        vals = {}
        for name, law in (('F', F), ('F0', f0), ('Fu', fu)):
            sp = spitzer_moments(law, G, n, k)
            li = lindley_moments(law, G, n, k)
            assert sp == li, (cid, name, 'Spitzer and Lindley disagree')
            vals[name] = sp[k]
        if side == 'upper':
            viol = vals['F'] > vals['F0']
            gap = vals['F'] - vals['F0']
        else:
            viol = vals['F'] < vals['Fu']
            gap = vals['Fu'] - vals['F']
        rep = reported[cid]
        match = (str(vals['F']) == rep[0], str(vals['F0']) == rep[1], str(vals['Fu']) == rep[2])
        # n = 1 negative control (F03 says the ordering holds at n = 1)
        n1 = {name: spitzer_moments(law, G, 1, k)[k] for name, law in (('F', F), ('F0', f0), ('Fu', fu))}
        n1_ok = n1['Fu'] <= n1['F'] <= n1['F0']
        ok = memb['F']['ok'] and memb['F0']['ok'] and memb['Fu']['ok'] and all(gok.values()) and viol and all(match)
        all_ok &= ok
        results[cid] = {
            'side': side, 'n': n, 'k': k, 'c2': str(c2), 'M': str(M), 'rho': str(rho),
            'F0': [[str(x), str(p)] for x, p in f0], 'Fu': [[str(x), str(p)] for x, p in fu],
            'membership': memb, 'G_checks': gok,
            'E_F': str(vals['F']), 'E_F0': str(vals['F0']), 'E_Fu': str(vals['Fu']),
            'violation': viol, 'gap': str(gap), 'gap_float': float(gap),
            'rel_gap': float(gap / (vals['F0'] if side == 'upper' else vals['Fu'])),
            'matches_reported_F_F0_Fu': match, 'n1_order_holds': n1_ok, 'ok': ok,
        }
        print(f"{cid}: side={side} n={n} k={k} c2={c2} M={M} rho={rho}")
        print(f"   F0 = {[(str(x), str(p)) for x, p in f0]}   Fu = {[(str(x), str(p)) for x, p in fu]}")
        print(f"   P2 membership F/F0/Fu: {memb['F']['ok']}/{memb['F0']['ok']}/{memb['Fu']['ok']}; G checks {all(gok.values())}")
        print(f"   E[W_n(F)^k]  = {vals['F']}  ~ {float(vals['F']):.12g}")
        print(f"   E[W_n(F0)^k] = {vals['F0']}  ~ {float(vals['F0']):.12g}")
        print(f"   E[W_n(Fu)^k] = {vals['Fu']}  ~ {float(vals['Fu']):.12g}")
        print(f"   violation={viol}  gap={gap} ~ {float(gap):.6e}  rel={results[cid]['rel_gap']:.3e}")
        print(f"   exact match with reported (F,F0,Fu): {match};  n=1 order holds: {n1_ok};  OK={ok}")
    json.dump(results, open(HERE + '/rt_transient_spitzer.json', 'w'), indent=1)
    print('ALL C1..C4 REPLICATED:', all_ok)
    return 0 if all_ok else 1


if __name__ == '__main__':
    sys.exit(main())
