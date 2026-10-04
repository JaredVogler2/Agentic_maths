"""RT01 red-team: truncation-free finite-traffic mean workload for Markov-modulated Poisson arrivals with
Erlang-k(mean 1) service, via the M/G/1-type (skip-free-to-the-left) structure of (phases N, environment J).
Derivation (red team): A(z) = k I + z (cQ - eps L - k I) + eps L z^{k+1};  p(z) A(z) = k (1 - z) pi0,
pi0 = (1 - rho) * stationary vector of T0 = cQ - eps L + eps L G^k, G = minimal solution of
(k I + eps L - cQ) G = k I + eps L G^{k+1}.  Differentiating twice at z = 1:
  E N = [(k+1) rho + 2 eps x L 1] / (2 (1 - rho)),  x cQ = -k pi0 - pi (cQ - kI + k eps L), x 1 = 0;  E W = E N / k.
Arithmetic: python-flint arb_mat at 200 bits (used as high-precision floating point; G iteration to 1e-45).
Sanity: constant environment -> Pollaczek-Khinchine; light-traffic limit -> Fourier coefficient A."""
from flint import arb, arb_mat, ctx
import mpmath as mp, sys, math
ctx.prec = 200

def cycle(m, eta, digits=6, reversible=False):
    Q = [[arb(0)]*m for _ in range(m)]
    for i in range(m):
        for j in range(m):
            if i != j: Q[i][j] = arb(eta)/m
        if reversible:
            Q[i][(i+1) % m] += arb(1)/2; Q[i][(i-1) % m] += arb(1)/2
        else:
            Q[i][(i+1) % m] += 1
        Q[i][i] = -sum((Q[i][j] for j in range(m) if j != i), arb(0))
    f = [2 + arb(round(10**digits*math.cos(2*math.pi*j/m + math.pi/(2*m))))/10**digits for j in range(m)]
    # check rounding robust: recompute with mpmath
    with mp.workdps(30):
      f2 = [2 + mp.mpf(int(mp.nint(10**digits*mp.cos(2*mp.pi*j/m + mp.pi/(2*m)))))/10**digits for j in range(m)]
    assert all(abs(float(f[j]) - float(f2[j])) < 1e-12 for j in range(m))
    return Q, f

def mpow(Mx, e):
    R = None; B = Mx
    while e:
        if e & 1: R = B if R is None else R*B
        B = B*B; e >>= 1
    return R

def stat(Tm):   # row vector p with p T = 0, sum p = 1
    m = Tm.nrows()
    A = arb_mat(m, m)
    for i in range(m):
        for j in range(m):
            A[i, j] = Tm[j, i] if i < m-1 else arb(1)
    b = arb_mat(m, 1); b[m-1, 0] = 1
    x = A.solve(b, nonstop=True)
    return [x[i, 0] for i in range(m)]

def mid(a): return arb(a.mid())

def EW(Q, f, c, eps, k, tol=1e-45, maxit=100000):
    m = len(Q); eps = arb(eps); c = arb(c)
    cQ = arb_mat([[c*Q[i][j] for j in range(m)] for i in range(m)])
    L = arb_mat([[f[i]*eps if i == j else arb(0) for j in range(m)] for i in range(m)])
    I = arb_mat([[arb(1) if i == j else arb(0) for j in range(m)] for i in range(m)])
    Minv = (I*k + L - cQ).inv()
    G = arb_mat(m, m)
    for it in range(maxit):
        Gn = Minv*(I*k + L*mpow(G, k+1))
        Gn = arb_mat([[mid(Gn[i, j]) for j in range(m)] for i in range(m)])
        diff = max(abs(float(Gn[i, j] - G[i, j])) for i in range(m) for j in range(m))
        G = Gn
        if diff < tol: break
    else: raise RuntimeError("G not converged")
    rowsum_err = max(abs(float(sum((G[i, j] for j in range(m)), arb(0)) - 1)) for i in range(m))
    T0 = cQ - L + L*mpow(G, k)
    pi = stat(cQ); pi = [mid(p) for p in pi]
    rho = eps*sum((pi[i]*f[i] for i in range(m)), arb(0))
    s0 = stat(T0); pi0 = [mid(p)*(1-rho) for p in s0]
    # rhs = -k pi0 - pi (cQ - kI + k eps L) = -k pi0 + k pi - k pi L   (pi cQ = 0)
    rhs = [-k*pi0[j] + k*pi[j] - k*pi[j]*f[j]*eps for j in range(m)]
    # solve x cQ = rhs, x 1 = 0: replace last equation by sum x = 0
    A = arb_mat(m, m); b = arb_mat(m, 1)
    for i in range(m):
        for j in range(m):
            A[i, j] = cQ[j, i] if i < m-1 else arb(1)
        b[i, 0] = rhs[i] if i < m-1 else arb(0)
    x = A.solve(b, nonstop=True)
    resid = max(abs(float(sum((x[i, 0]*cQ[i, j] for i in range(m)), arb(0)) - rhs[j])) for j in range(m))
    xL1 = sum((x[i, 0]*f[i] for i in range(m)), arb(0))   # x Lambda 1 with UNSCALED Lambda (bug fixed in RT01 run: eps was applied twice)
    EN = ((k+1)*rho + 2*eps*xL1)/(2*(1-rho))
    return EN/k, it, rowsum_err, resid

if __name__ == "__main__":
    n = 0
    # sanity 1: constant environment (m=2 identical rates) vs PK
    Q, _ = cycle(3, 1); f = [arb(2)]*3
    for k in (1, 5):
        w, *_ = EW(Q, f, 1, arb(1)/10, k); n += 1
        rho = arb(2)/10; pk = arb(2)/10*(1+arb(1)/k)/(2*(1-rho))
        print(f"PK sanity k={k}: EW={w.str(15)} PK={pk.str(15)}"); assert abs(float(w-pk)) < 1e-30
    def case(lbl, m, eta, c1, c2, k, epss, rev=False):
        global n
        Q, f = cycle(m, eta, reversible=rev)
        print(f"== {lbl}")
        for e in epss:
            w1, it1, r1, s1 = EW(Q, f, c1, e, k); w2, it2, r2, s2 = EW(Q, f, c2, e, k); n += 2
            d = w2 - w1
            print(f"  eps={e}: w1={w1.str(18)} w2={w2.str(18)} diff={float(d):+.6e} diff/eps^2={float(d/arb(e)**2):+.8e}"
                  f" [iters {it1},{it2}; G rowsum err {max(r1,r2):.1e}; x resid {max(s1,s2):.1e}]")
            sys.stdout.flush()
    eta = arb(1)/10000
    case("m28 Erlang-200 c1=164/5 c2=719/20 (exact-certificate speeds)", 28, eta, arb(164)/5, arb(719)/20, 200,
         ["0.01", "0.003", "0.001", "0.0001", "0.00001"])
    case("m28 Erlang-200 c1=32.82 c2=35.94 (discovery CTMC speeds)", 28, eta, arb("32.82"), arb("35.94"), 200, ["0.01", "0.001"])
    case("NEG m28 reversible Erlang-200", 28, eta, arb(164)/5, arb(719)/20, 200, ["0.001"], rev=True)
    case("NEG m28 Erlang-1", 28, eta, arb(164)/5, arb(719)/20, 1, ["0.001"])
    print(f"CHECKED: {n} mean-workload evaluations")
