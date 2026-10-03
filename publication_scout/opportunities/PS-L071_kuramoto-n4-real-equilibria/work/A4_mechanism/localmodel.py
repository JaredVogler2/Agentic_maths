"""Local (blow-up) model of K4 equilibria near uniform coupling.  PS-L071 / A4.
Convention: F_i = sum_k b_ik sin(th_i - th_k) - P_i = dV/dth_i,  V = -sum_{i<k} b_ik cos(th_i-th_k) - sum_i P_i th_i,
node 4 reference (th_4 = 0).  Scaling: b = 1 + s^2 beta, P = s^3 pi, th = X + s*(x k1 + y k2) + O(s^3).
Reduced function at crossing X:  f_X = -x^2 y^2/2 + Q_X(x,y; beta) + l_X(x,y; pi).
"""
import sympy as sp, itertools, random
x, y, s = sp.symbols('x y s')
pairs = [(1,2),(1,3),(1,4),(2,3),(2,4),(3,4)]
B = {p: sp.Symbol(f'beta{p[0]}{p[1]}') for p in pairs}
PI = [sp.Symbol(f'pi{i}') for i in (1,2,3)]
pi_ = sp.pi
CROSS = {  # crossing point (th1,th2,th3), kernel basis k1,k2 (th4=0)
 'A': ((0, pi_, pi_), (1,1,0), (1,0,1)),   # u1=u4, u2=u3 = -u4
 'B': ((pi_, 0, pi_), (1,1,0), (0,1,1)),   # u2=u4
 'C': ((pi_, pi_, 0), (1,0,1), (0,1,1)),   # u3=u4
}

def theta(X, k1, k2, xx, yy):
    return [X[j] + xx*k1[j] + yy*k2[j] for j in range(3)] + [0]

def local_model(name, beta=B, piv=PI):
    X, k1, k2 = CROSS[name]
    th = theta(X, k1, k2, x, y)
    V0 = -sum(sp.cos(th[i-1]-th[k-1]) for i,k in pairs)
    V1 = -sum(beta[(i,k)]*sp.cos(th[i-1]-th[k-1]) for i,k in pairs)
    # exact identity check: V0 on the kernel plane = 2 - 8 sin^2(x/2) sin^2(y/2)
    ident = sp.simplify(sp.expand_trig(V0 - (2 - 8*sp.sin(x/2)**2*sp.sin(y/2)**2)))
    Q = sp.expand(sp.series(sp.series(V1, x, 0, 3).removeO(), y, 0, 3).removeO())
    Q = sp.expand(sum(t for t in Q.as_ordered_terms() if sp.Poly(t, x, y).total_degree() == 2))
    lin = -sum(piv[j]*(x*k1[j] + y*k2[j]) for j in range(3))
    return ident, Q, sp.expand(lin)

def local_system(f):
    return [sp.expand(sp.diff(f, x)), sp.expand(sp.diff(f, y))]

def count_local(Q, lin):
    """exact count of real / complex solutions of grad(-x^2y^2/2+Q+lin)=0 (rational coefficients)."""
    f = -x**2*y**2/2 + Q + lin
    g1, g2 = local_system(f)
    r = sp.Poly(sp.resultant(g1, g2, y), x)
    e2 = sp.Poly(g2, y).coeff_monomial(y)          # = 2e - x^2  (g2 is linear in y)
    if r.degree() != 5 or sp.degree(sp.gcd(r, r.diff(x)), x) > 0 or sp.degree(sp.gcd(r, sp.Poly(e2, x)), x) > 0:
        return None                               # degenerate (non-generic) local model
    # each real x-root gives unique y (generic; check gcd of g1,g2 at the root is linear in y): g2 is linear in y
    return r.count_roots()   # = number of real solutions when the y-coordinate is determined by g2 (linear in y)

if __name__ == '__main__':
    for nm in 'ABC':
        ident, Q, lin = local_model(nm)
        print(nm, 'V0 identity residual:', ident)
        print('   Q =', sp.factor_terms(sp.collect(Q, [x**2, x*y, y**2])))
        print('   l =', lin)
