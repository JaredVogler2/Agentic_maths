"""Red-team F10 (2026-10-03): independent exact DP for the CGL clearing system.
Written from the model text (deep_dive.md s1) only; imports no project code.
State (j1, j2) = jobs waiting at a decision epoch (server free).  Choosing type u:
reward w_u at service start, service Exp(mu_u); each waiting type-i job abandons at
rate g_i during the service (job in service cannot abandon).  First-step recursion
over competing exponentials (no uniformisation):
  Ex_u[f](j1,j2) = (mu_u f(j1,j2) + j1 g1 Ex_u[f](j1-1,j2) + j2 g2 Ex_u[f](j1,j2-1)) / (mu_u + j1 g1 + j2 g2)
= E[f(waiting state at the completion) | type-u service starts with (j1,j2) waiting].
"""
from gmpy2 import mpq

def expect_after(f, mu, g1, g2, N1, N2):
    """E_u[f] table on [0..N1]x[0..N2] for a service of rate mu."""
    E = [[None]*(N2+1) for _ in range(N1+1)]
    for j1 in range(N1+1):
        for j2 in range(N2+1):
            num = mu*f[j1][j2]
            if j1: num += j1*g1*E[j1-1][j2]
            if j2: num += j2*g2*E[j1][j2-1]
            E[j1][j2] = num/(mu + j1*g1 + j2*g2)
    return E

def solve(mu1, mu2, g1, g2, w1, w2, N1, N2, policy='opt'):
    """Value table. policy 'opt' (optimal), 'sp1' (strict priority to type 1).
    Returns V and the continuation tables C1[j1][j2]=E_1[V](j1,j2), C2 likewise
    (continuation after starting a type-u service with (j1,j2) waiting)."""
    V = [[None]*(N2+1) for _ in range(N1+1)]
    C1 = [[None]*(N2+1) for _ in range(N1+1)]
    C2 = [[None]*(N2+1) for _ in range(N1+1)]
    # process in order of j1+j2 so that V(j1,j2) is known before C_u(j1,j2)
    for s in range(N1+N2+1):
        for j1 in range(max(0, s-N2), min(N1, s)+1):
            j2 = s-j1
            opts = []
            if j1: opts.append(w1 + C1[j1-1][j2])
            if j2: opts.append(w2 + C2[j1][j2-1])
            if not opts: v = mpq(0)
            elif policy == 'opt': v = max(opts)
            else: v = opts[0]  # sp1: type 1 if any
            V[j1][j2] = v
            for (C, mu) in ((C1, mu1), (C2, mu2)):
                num = mu*v
                if j1: num += j1*g1*C[j1-1][j2]
                if j2: num += j2*g2*C[j1][j2-1]
                C[j1][j2] = num/(mu + j1*g1 + j2*g2)
    return V, C1, C2

def gain_table(V, C1, C2, w1, w2, N1, N2):
    """Delta(m) = [w1 + C1(m-e1)] - [w2 + C2(m-e2)], m1,m2>=1 (with the given continuation)."""
    return {(n1, n2): (w1 + C1[n1-1][n2]) - (w2 + C2[n1][n2-1])
            for n1 in range(1, N1+1) for n2 in range(1, N2+1)}
