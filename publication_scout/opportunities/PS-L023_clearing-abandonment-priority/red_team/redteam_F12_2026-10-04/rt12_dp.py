"""Red team F12 (2026-10-04): own exact DPs written from the model definition (deep_dive s1).
No project code imported.
State: (m1, m2) waiting jobs at a decision epoch. Action u: earn w_u, a type-u job enters service ~Exp(mu_u);
during service each waiting job abandons at rate gamma_i (independently).  R(m) = max_u [w_u + E R(next)].
Delta(m) = [w1 + W1(m-e1)] - [w2 + W2(m-e2)] with W_u(m') = E[R(state at completion of type-u service | m' waiting)].
Method A: CTMC competing-exponentials recursion during service.
Method B: closed-form survivor law (inclusion-exclusion over the common service time).
Both restricted to rows m1 <= M1 (downward closed: the strip {m1 <= M1} is closed under transitions)."""
from fractions import Fraction as Fr
from math import comb

def dp_A(mu1, mu2, g1, g2, w1, w2, M1, N, policy=None):
    """Return dict R, Delta for m1<=M1, m2<=N.  policy=None: optimal; 'SP1': always type 1 when available."""
    R = {}
    Q = {1: {}, 2: {}}   # Q[u][(j1,j2)] = E R(next) given type-u service in progress, j waiting
    mu = {1: mu1, 2: mu2}
    Delta = {}
    for s in range(0, M1 + N + 1):
        for m1 in range(0, min(M1, s) + 1):
            m2 = s - m1
            if m2 > N: continue
            # R(m1,m2) needs Q_u(m - e_u), already computed (smaller total)
            opts = {}
            if m1 >= 1: opts[1] = w1 + Q[1][(m1 - 1, m2)]
            if m2 >= 1: opts[2] = w2 + Q[2][(m1, m2 - 1)]
            if not opts: R[(m1, m2)] = Fr(0)
            elif policy == 'SP1': R[(m1, m2)] = opts[1] if 1 in opts else opts[2]
            else: R[(m1, m2)] = max(opts.values())
            if m1 >= 1 and m2 >= 1: Delta[(m1, m2)] = opts[1] - opts[2]
            # now Q_u(m1,m2) for both u (needs R(m1,m2) and Q_u at smaller totals)
            for u in (1, 2):
                tot = mu[u] + m1 * g1 + m2 * g2
                v = mu[u] * R[(m1, m2)]
                if m1: v += m1 * g1 * Q[u][(m1 - 1, m2)]
                if m2: v += m2 * g2 * Q[u][(m1, m2 - 1)]
                Q[u][(m1, m2)] = v / tot
    return R, Delta

def surv(mu, g1, g2, m1, m2):
    """P(K1=k1,K2=k2) after Exp(mu) service with m1,m2 waiting.  Given S, survivals independent with
    prob x_i = exp(-g_i S).  E[x1^k1 (1-x1)^r1 x2^k2 (1-x2)^r2] by binomial expansion: E exp(-tS) = mu/(mu+t)."""
    P = {}
    for k1 in range(m1 + 1):
        for k2 in range(m2 + 1):
            r1, r2 = m1 - k1, m2 - k2
            s = Fr(0)
            for i in range(r1 + 1):
                for j in range(r2 + 1):
                    s += (-1) ** (i + j) * comb(r1, i) * comb(r2, j) * Fr(mu) / (mu + g1 * (k1 + i) + g2 * (k2 + j))
            P[(k1, k2)] = comb(m1, k1) * comb(m2, k2) * s
    return P

def dp_B(mu1, mu2, g1, g2, w1, w2, M1, N):
    """Optimal DP via explicit survivor law. O(N^3)-ish per row; use small N."""
    R = {(0, 0): Fr(0)}
    Delta = {}
    mu = {1: mu1, 2: mu2}
    cache = {}
    def W(u, j1, j2):
        P = surv(mu[u], g1, g2, j1, j2)
        return sum(p * R[k] for k, p in P.items())
    for s in range(1, M1 + N + 1):
        for m1 in range(0, min(M1, s) + 1):
            m2 = s - m1
            if m2 > N: continue
            opts = {}
            if m1 >= 1: opts[1] = w1 + W(1, m1 - 1, m2)
            if m2 >= 1: opts[2] = w2 + W(2, m1, m2 - 1)
            R[(m1, m2)] = max(opts.values())
            if m1 and m2: Delta[(m1, m2)] = opts[1] - opts[2]
    return R, Delta
