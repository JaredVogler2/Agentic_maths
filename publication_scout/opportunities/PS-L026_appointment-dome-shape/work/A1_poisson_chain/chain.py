"""Exact objective for the single-server appointment problem with i.i.d. Exp(1) services.

Model (frozen in STATUS.md): customers 1..n arrive punctually at t_1 = 0 <= t_2 <= ... <= t_n,
gaps x_i = t_{i+1} - t_i (i = 1..n-1), FCFS, service times i.i.d. Exp(1), no no-shows.

  F(x) = wW * sum_i E[W_i] + wI * sum_i E[I_i] + wO * E[(C_n - T)^+]

W_i = waiting time of customer i, I_i = server idle time immediately before customer i arrives
(I_1 = 0), C_n = completion time of the last customer, T = session length.  With wO = 0 this is the
Hassin-Mendel / Wang / Kuiper-Kemper-Mandjes objective (gamma = omega = wI, wW = 1 - omega).

Method (Poisson-depletion chain): N_i = number in system just before arrival i (N_1 = 0).
Memorylessness gives E[W_i | N_i = k] = k.  With m = N_i + 1 present at t_i, departures during the gap
x_i form a Poisson(1) process stopped when the system empties:
   P(N_{i+1} = j | m) = e^{-x} x^{m-j}/(m-j)!  (1 <= j <= m),  P(N_{i+1}=0 | m) = Q(m, x)
   E[I_{i+1} | m] = E[(x - Erlang_m)^+] = x Q(m,x) - m Q(m+1,x)
with Q(m,x) = P(Pois(x) >= m).  Overtime: d = T - t_n,
   E[(Erlang_m - d)^+] = m P(Pois(d) <= m) - d P(Pois(d) <= m-1)   (d >= 0),   m - d   (d < 0).

All formulas are finite sums of polynomials times exp(-x), so the code is generic over the number type
(float, complex for complex-step gradients, mpmath mpf, python-flint arb, hyper-dual numbers over arb).
"""


def _nonneg(d):
    """Branch test for the overtime formula. Ball types must decide the sign rigorously."""
    v = d.a if hasattr(d, 'a') and hasattr(d, 'd') else d       # hyper-dual -> value part
    if hasattr(v, 'mid') and hasattr(v, 'rad'):                  # arb ball
        if v >= 0:
            return True
        if v < 0:
            return False
        raise ValueError('overtime branch undecided: T - t_n straddles 0')
    return float(getattr(v, 'real', v)) >= 0


def objective(x, n, wW, wI, wO=0, T=None, exp=None, one=1):
    """x: list of n-1 gaps (any ring type); exp: exp function for that type; one: unit of the type."""
    assert len(x) == n - 1
    zero = one * 0
    p = [one]  # distribution of N_i over k = 0..i-1
    F = zero
    t = zero
    for i in range(n):
        EN = zero
        for k, pk in enumerate(p):
            if k:
                EN = EN + pk * k
        F = F + EN * wW
        if i == n - 1:
            break
        xi = x[i]
        e = exp(-xi)
        # Poisson pmf terms pois[r] = e^{-x} x^r / r!, r = 0..len(p)+1
        R = len(p) + 2
        pois = [e]
        for r in range(1, R):
            pois.append(pois[-1] * xi / r)
        # cumulative: P(Pois <= r)
        cdf = []
        s = zero
        for r in range(R):
            s = s + pois[r]
            cdf.append(s)
        newp = [zero] * (len(p) + 1)
        idle = zero
        for k, pk in enumerate(p):
            m = k + 1
            Qm = one - cdf[m - 1]          # P(Pois >= m)
            Qm1 = one - cdf[m]             # P(Pois >= m+1)
            idle = idle + pk * (xi * Qm - Qm1 * m)
            newp[0] = newp[0] + pk * Qm
            for j in range(1, m + 1):
                newp[j] = newp[j] + pk * pois[m - j]
        F = F + idle * wI
        p = newp
        t = t + xi
    if wO:
        d = T - t
        if not _nonneg(d):
            # t_n > T: overtime = C_n - T = t_n + Erlang_m - T, expectation m - d
            ot = zero
            for k, pk in enumerate(p):
                ot = ot + pk * (d * (-1) + (k + 1))
            return F + ot * wO
        ot = zero
        R = len(p) + 2
        e = exp(-d)
        pois = [e]
        for r in range(1, R):
            pois.append(pois[-1] * d / r)
        cdf = []
        s = zero
        for r in range(R):
            s = s + pois[r]
            cdf.append(s)
        for k, pk in enumerate(p):
            m = k + 1
            ot = ot + pk * (cdf[m] * m - d * cdf[m - 1])
        F = F + ot * wO
    return F


def components(x, n, T=None, exp=None, one=1):
    """Return (sum E W, sum E I, E overtime or None, E makespan) for diagnostics."""
    W = objective(x, n, 1, 0, 0, None, exp, one)
    I = objective(x, n, 0, 1, 0, None, exp, one)
    O = objective(x, n, 0, 0, 1, T, exp, one) if T is not None else None
    # makespan: C_n = t_n + W_n + S_n ; sum of idle I = t_n + E W_n - (n-1)  =>  E C_n = I + n
    return W, I, O, I + n
