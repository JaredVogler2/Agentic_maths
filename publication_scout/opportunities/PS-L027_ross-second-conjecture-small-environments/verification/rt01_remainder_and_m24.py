"""RT01: (1) empirical check of the sign/size of Shmalo's O(eps^3) remainder R = w - eps a b2/2 - eps^2 A_B(c)
for the m=28 Erlang-200 case (truncation-free G-matrix w vs Fourier A_B); compared with the Cor 2.4 bound
eps^3 M^3 b1^2 b2 / (2 (1 - eps M b1)).  (2) m=24 cycle with near-deterministic Erlang-k service at finite eps."""
import sys; sys.path.insert(0, '.')
import mpmath as mp
from flint import arb
from rt01_gmatrix_finite_traffic import cycle, EW
import rt01_fourier_lighttraffic as LT
F = mp.mpf; n = 0
for (m, k, c) in [(28, 200, F(164)/5), (28, 200, F(719)/20)]:
    f = LT.fvals(m); a = mp.fsum(f)/m; M = max(f); b2 = 1 + F(1)/k
    Ac = LT.A(m, F(1)/10000, c, ('erl', k))
    Q, fa = cycle(m, arb(1)/10000)
    for e in ("0.01", "0.001", "0.0001"):
        w, *_ = EW(Q, fa, arb(str(mp.nstr(c, 30))), arb(e), k); n += 1
        wv = mp.mpf(w.mid().str(40, radius=False).strip('[]'))
        ee = F(e); R = wv - ee*a*b2/2 - ee**2*Ac
        bound = ee**3*M**3*b2/(2*(1-ee*M))
        print(f"m={m} k={k} c={mp.nstr(c,8)} eps={e}: R={mp.nstr(R,8)} R/eps^3={mp.nstr(R/ee**3,8)} Cor2.4 bound/eps^3={mp.nstr(bound/ee**3,8)} 0<=R<=bound: {0 <= R <= bound}")
        assert 0 <= R <= bound
for k in (1000, 4000):
    D = LT.A(24, F(1)/10000, F(152)/5, ('erl', k)) - LT.A(24, F(1)/10000, F(29), ('erl', k))
    print(f"m=24 Erlang-{k}: light-traffic Delta = {mp.nstr(D, 10)}"); n += 2
k = 4000
Q, fa = cycle(24, arb(1)/10000)
for e in ("0.001", "0.0001"):
    w1, *_ = EW(Q, fa, arb(29), arb(e), k); w2, *_ = EW(Q, fa, arb(152)/5, arb(e), k); n += 2
    print(f"m=24 Erlang-{k} eps={e}: w(30.4)-w(29) = {float(w2-w1):+.6e}  /eps^2 = {float((w2-w1)/arb(e)**2):+.6e}"); sys.stdout.flush()
print(f"CHECKED: {n} evaluations")
