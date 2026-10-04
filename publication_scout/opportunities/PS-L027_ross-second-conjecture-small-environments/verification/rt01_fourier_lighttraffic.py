"""RT01 red-team: independent light-traffic coefficient via Fourier diagonalisation of the circulant generator.
Derivation (red team, from the definition, not from Shmalo's formulas): two-arrival interaction term
  E[W] = eps*a*b2/2 + eps^2 * A_B(c) + o(eps^2),  A_B(c) = b1 * int_0^inf (a^2 + K(cu)) E(B-u)^+ du
       = a^2 b1 b2/2 + b1 * sum_k |ghat_k|^2 * E[(e^{y B} - 1 - y B)]/y^2,  y = c*lambda_k,
with K(t) = sum_{k!=0} |ghat_k|^2 exp(t lambda_k), lambda_k = w^k - 1 - eta (w = e^{2 pi i/m}), ghat = DFT(f - a)/m.
Service laws: deterministic 1; Uniform[1-h,1+h]; Erlang-k mean 1.  mpmath, 50 digits."""
import mpmath as mp, sys
mp.mp.dps = 50

def fvals(m, digits=6):
    return [2 + mp.mpf(int(mp.nint(10**digits*mp.cos(2*mp.pi*j/m + mp.pi/(2*m)))))/10**digits for j in range(m)]

def coeffs(m, eta, f):
    a = mp.fsum(f)/m; g = [x-a for x in f]
    w = mp.exp(2j*mp.pi/m); out = []
    for k in range(1, m):
        gh = mp.fsum(g[j]*w**(-j*k) for j in range(m))/m
        out.append((abs(gh)**2, w**k - 1 - eta))
    return a, out

def EB_moments(law):
    kind = law[0]
    if kind == 'det': return 1, 1
    if kind == 'unif': h = law[1]; return 1, 1 + h*h/3
    if kind == 'erl': k = law[1]; return 1, 1 + mp.mpf(1)/k

def Ephi(y, law):   # E[e^{yB} - 1 - yB]
    kind = law[0]
    if kind == 'det': return mp.exp(y) - 1 - y
    if kind == 'unif':
        h = law[1]; return (mp.exp(y*(1+h)) - mp.exp(y*(1-h)))/(2*h*y) - 1 - y
    if kind == 'erl':
        k = law[1]; return (1 - y/k)**(-k) - 1 - y

def A(m, eta, c, law, f=None):
    f = f or fvals(m); a, cs = coeffs(m, eta, f); b1, b2 = EB_moments(law)
    s = mp.fsum(wt*Ephi(c*lam, law)/(c*lam)**2 for wt, lam in cs)
    assert abs(mp.im(s)) < mp.mpf(10)**-40
    return a*a*b1*b2/2 + b1*mp.re(s)

if __name__ == "__main__":
    n = 0
    def rep(lbl, m, eta, c1, c2, law):
        global n
        A1 = A(m, eta, c1, law); A2 = A(m, eta, c2, law); n += 2
        print(f"{lbl}: A(c1)={mp.nstr(A1,20)} A(c2)={mp.nstr(A2,20)} Delta={mp.nstr(A2-A1,15)}")
        return A2-A1
    F = mp.mpf
    D = rep("m24 det c=29,30.4", 24, F(1)/10000, F(29), F(152)/5, ('det',))
    rep("m24 unif h=1/200", 24, F(1)/10000, F(29), F(152)/5, ('unif', F(1)/200))
    rep("m28 erl200 c=164/5,719/20", 28, F(1)/10000, F(164)/5, F(719)/20, ('erl', 200))
    rep("m28 erl200 c=32.82,35.94 (CTMC-check speeds)", 28, F(1)/10000, F('32.82'), F('35.94'), ('erl', 200))
    rep("m64 Shmalo eta=1/2048 unif h=1/100 c=2pi,3pi (cycle rate 1/sin(2pi/64): rescale)", 64, F(1)/2048*mp.sin(2*mp.pi/64), 2*mp.pi/mp.sin(2*mp.pi/64), 3*mp.pi/mp.sin(2*mp.pi/64), ('unif', F(1)/100))
    rep("NEG m23 det c=29,30.4", 23, F(1)/10000, F(29), F(152)/5, ('det',))
    # scan m=23 for any reversal on a c-grid (det)
    best = None
    for m in (20, 21, 22, 23, 24):
        cs = [F(10) + F(j)/4 for j in range(0, 161)]
        vals = [A(m, F(1)/10000, c, ('det',)) for c in cs]; n += len(cs)
        mx = max(vals[j+1]-vals[j] for j in range(len(vals)-1))
        print(f"m={m}: max consecutive increase of A_det on c in [10,50] step 1/4 = {mp.nstr(mx,6)}")
    print(f"CHECKED: {n} coefficient evaluations")
