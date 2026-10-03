"""Definition-level checker (independent of work/A1_poisson_chain/chain.py).

Algorithm: symbolic Lindley recursion on the waiting-time *distribution*, by explicit convolution integrals
in sympy, straight from the definitions
    W_1 = 0,  V_i = W_i + S_i,  W_{i+1} = (V_i - x_i)^+,  I_{i+1} = (x_i - V_i)^+,
    overtime = (t_n + V_n - T)^+,  S_i ~ Exp(1) i.i.d.
The law of W_i is kept as (atom at 0, density on (0, inf)) and every expectation is an integral.
No Poisson-chain formula, no memorylessness shortcut E[W | N] = N is used.

Gaps are sympy symbols (positive), so the result is a closed-form F(x_1..x_{n-1}) that can be
differentiated symbolically.  Practical for n <= 5 (expression swell beyond that).
"""
import sympy as sp

w, u = sp.symbols('w u', positive=True)


def closed_form(n, wW, wI, wO=0, T=None):
    xs = sp.symbols('x1:%d' % n, nonnegative=True)
    atom, dens = sp.Integer(1), sp.Integer(0)     # W_1 = 0
    EW, EI = sp.Integer(0), sp.Integer(0)
    t = sp.Integer(0)
    for i in range(n):
        EW += sp.integrate(w * dens, (w, 0, sp.oo))
        # density of V = W + S on (0, inf): atom*e^{-u} + int_0^u dens(w) e^{-(u-w)} dw
        g = atom * sp.exp(-u) + sp.integrate(dens * sp.exp(-(u - w)), (w, 0, u))
        g = sp.expand(sp.simplify(g))
        if i == n - 1:
            break
        x = xs[i]
        EI += sp.integrate((x - u) * g, (u, 0, x))
        atom = sp.expand(sp.integrate(g, (u, 0, x)))
        dens = sp.expand(g.subs(u, w + x))
        t = t + x
    F = wW * EW + wI * EI
    if wO:
        d = T - t      # assumes T >= t_n at the evaluation point (checked by caller)
        F += wO * sp.integrate((u - d) * g, (u, d, sp.oo), conds='none')
    return xs, sp.expand(F)


if __name__ == '__main__':
    xs, F = closed_form(3, sp.Rational(1, 2), sp.Rational(1, 2))
    print(sp.simplify(F))
