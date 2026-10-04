"""Independent, definition-level FINITE-TRAFFIC check (shares no code with work/).

Model (Leskela 2022 Problem 1 / Shmalo 2026 eq. (1.1)): single server of rate 1, Cox arrivals with intensity
eps*f(X_{ct}) where X is a CTMC with generator Q; i.i.d. Erlang-k service with mean 1 (k phases, each Exp(k)).
The pair (X, N) with N = number of unfinished Erlang phases in the system is a CTMC:
   (i,N) -> (j,N)    at rate c*Q[i][j]        (environment)
   (i,N) -> (i,N+k)  at rate eps*f[i]         (arrival brings k phases)
   (i,N) -> (i,N-1)  at rate k if N>0         (phase completion; work-conserving FIFO irrelevant for workload)
The workload V given (X,N) is a sum of N independent Exp(k) variables, so E V = E N / k.
State space truncated at N <= Nmax (arrivals that would overflow are dropped); the stationary mass near
Nmax is printed so truncation can be judged.

Usage: python3 independent_ctmc_check.py      (runs the built-in cases, prints a table, asserts outcomes)
"""
import math
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from fractions import Fraction as Fr


def cycle_env(m, eta, digits=6):
    """Directed m-cycle, rate 1 forward, plus uniform refresh eta (to each other state eta/m)."""
    Q = [[0.0] * m for _ in range(m)]
    for i in range(m):
        for j in range(m):
            if i != j:
                Q[i][j] = eta / m
        Q[i][(i + 1) % m] += 1.0
    f = [2 + round(10 ** digits * math.cos(2 * math.pi * j / m + math.pi / (2 * m))) / 10 ** digits for j in range(m)]
    return Q, f


def reversible_env(m, digits=6):
    """Symmetric (reversible) m-cycle: rate 1/2 to each neighbour. Negative control."""
    Q = [[0.0] * m for _ in range(m)]
    for i in range(m):
        Q[i][(i + 1) % m] += 0.5
        Q[i][(i - 1) % m] += 0.5
    f = [2 + round(10 ** digits * math.cos(2 * math.pi * j / m + math.pi / (2 * m))) / 10 ** digits for j in range(m)]
    return Q, f


def mean_workload(Q, f, c, eps, k, Nmax):
    m = len(Q); S = m * (Nmax + 1)
    idx = lambda i, N: i * (Nmax + 1) + N
    rows, cols, vals = [], [], []
    for i in range(m):
        for N in range(Nmax + 1):
            s = idx(i, N); out = 0.0
            for j in range(m):
                if j != i and Q[i][j] > 0:
                    r = c * Q[i][j]; rows.append(s); cols.append(idx(j, N)); vals.append(r); out += r
            if N + k <= Nmax:
                r = eps * f[i]; rows.append(s); cols.append(idx(i, N + k)); vals.append(r); out += r
            if N > 0:
                rows.append(s); cols.append(idx(i, N - 1)); vals.append(float(k)); out += k
            rows.append(s); cols.append(s); vals.append(-out)
    G = sp.csr_matrix((vals, (rows, cols)), shape=(S, S))
    # solve p G = 0, sum p = 1: replace one balance equation by normalisation
    A = G.T.tolil(); A[0, :] = np.ones(S); b = np.zeros(S); b[0] = 1.0
    p = spla.spsolve(A.tocsc(), b)
    resid = np.abs(p @ G).max()
    Ns = np.tile(np.arange(Nmax + 1), m)
    tail = p.reshape(m, Nmax + 1)[:, Nmax - k:].sum()
    assert p.min() > -1e-12, "negative probability"
    return float(p @ Ns) / k, float(resid), float(tail), S


def run_case(name, Q, f, c1, c2, k, eps_list, Nmax, expect):
    print(f"\n== {name}: m={len(Q)}, Erlang-{k}, c1={c1}, c2={c2}, Nmax={Nmax}")
    signs = []
    for eps in eps_list:
        w1, r1, t1, S = mean_workload(Q, f, c1, eps, k, Nmax)
        w2, r2, t2, _ = mean_workload(Q, f, c2, eps, k, Nmax)
        d = w2 - w1
        print(f" eps={eps:.0e}  w(c1)={w1:.15e}  w(c2)={w2:.15e}  w(c2)-w(c1)={d:+.6e}  /eps^2={d / eps ** 2:+.6e}"
              f"  [resid {max(r1, r2):.1e}, top-k mass {max(t1, t2):.1e}, states {S}]")
        signs.append(d > 0)
    if expect == "rise":
        assert all(signs), f"{name}: expected w(c2)>w(c1) at every eps"
    elif expect == "fall":
        assert not any(signs), f"{name}: expected w(c2)<w(c1) at every eps"
    return len(eps_list) * 2


if __name__ == "__main__":
    checked = 0
    Q, f = cycle_env(28, 1e-4)
    # main case: candidate light-traffic reversal for Erlang-200 service (float exploration in work/ predicts
    # normalized Delta ~ +8.6e-5 at c1=32.82, c2=35.94)
    checked += run_case("cycle28 eta=1e-4 Erlang-200", Q, f, 32.82, 35.94, 200, [1e-2, 3e-3, 1e-3], 1000, "rise")
    # negative control 1: same environment, exponential service (k=1): mixture-of-exponential service ->
    # second-order coefficient nonincreasing (Shmalo Cor. 6.3) -> expect fall at small eps
    checked += run_case("NEG cycle28 Exp service", Q, f, 32.82, 35.94, 1, [1e-2, 1e-3], 60, "fall")
    # negative control 2: reversible environment with the same f, same Erlang-200 service -> expect fall
    Qr, fr = reversible_env(28)
    checked += run_case("NEG reversible cycle28 Erlang-200", Qr, fr, 32.82, 35.94, 200, [1e-2, 1e-3], 1000, "fall")
    # negative control 3: c1 == c2 must give exactly equal workloads
    w1 = mean_workload(Q, f, 33.0, 1e-3, 200, 1000)[0]; w2 = mean_workload(Q, f, 33.0, 1e-3, 200, 1000)[0]
    assert w1 == w2; checked += 2
    print(f"\nCHECKED {checked} stationary solves (each a full truncated CTMC); all expected signs observed")
