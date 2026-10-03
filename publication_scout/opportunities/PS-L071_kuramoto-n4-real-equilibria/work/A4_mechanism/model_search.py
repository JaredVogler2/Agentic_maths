"""Numeric exploration of the reduced 7-parameter local model (screening only; candidates re-checked exactly).
Variables: m1=b12+b34, m2=b13+b24, m3=b14+b23 (beta matching sums), dA=b14-b23, dB=b24-b13, dC=b34-b12,
p12=pi1+pi2, p13=pi1+pi3, p23=pi2+pi3.  Local model: grad(-x^2y^2/2 + c x^2 + d xy + e y^2 + a x + b y) = 0."""
import numpy as np, sympy as sp, sys
x, y, c, d, e, a, b = sp.symbols('x y c d e a b')
f = -x**2*y**2/2 + c*x**2 + d*x*y + e*y**2 + a*x + b*y
r = sp.Poly(sp.resultant(sp.diff(f, x), sp.diff(f, y), y), x)
coef = sp.lambdify((c, d, e, a, b), r.all_coeffs(), 'numpy')
print('# generic resultant degree', r.degree(), file=sys.stderr)
def nreal_local(cc, dd, ee, aa, bb, tol=1e-7):
    rt = np.roots(np.array(coef(cc, dd, ee, aa, bb), dtype=float))
    re = rt[np.abs(rt.imag) < tol*(1+np.abs(rt))].real
    re = re[np.abs(re**2 - 2*ee) > 1e-9]
    return len(re), (np.min(np.abs(rt.imag[np.abs(rt.imag) >= tol*(1+np.abs(rt))])) if len(re) < 5 else 0.0)
def models(v):
    m1, m2, m3, dA, dB, dC, p12, p13, p23 = v
    return [((m3-m2)/2, dA, (m3-m1)/2, -p12, -p13), ((m2-m3)/2, dB, (m2-m1)/2, -p12, -p23),
            ((m1-m3)/2, dC, (m1-m2)/2, -p13, -p23)]
def total(v):
    out = [nreal_local(*mm) for mm in models(v)]
    return 5 + sum(o[0] for o in out), sum(o[1] for o in out), [o[0] for o in out]
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1]))
    hist = {}; best = []
    for it in range(int(sys.argv[2])):
        v = rng.normal(size=9); v[6:] *= rng.uniform(0.01, 3)
        T, J, cs = total(v); hist[T] = hist.get(T, 0) + 1
        if T == 20: best.append(v)
    print('random (Gaussian beta, scaled pi) histogram:', dict(sorted(hist.items())))
    print('n20 =', len(best))
    for v in best[:10]:
        m1, m2, m3 = v[:3]
        print(np.round(v, 3).tolist(), ' |e_B|=|m2-m1|/2=%.3g' % abs((m2-m1)/2))
