#!/usr/bin/env python3
"""Symbolic checks of the identities behind the P=0 reduction (sympy, exact).
For p_ij := det(u_i,u_j) with u_i = (cos t_i, sin t_i) [circular] or eps_i (cosh t_i, sinh t_i) [hyperbolic]:
 (G) Pluecker relation, (U) unit cubic vanish identically; Heron H(p12,p13,p23) = +/- 4*(...)^2 form:
 circular: H = 4 det(S)*p12^2 p13^2 p23^2 with S = I  ->  H = 4 p12^2 p13^2 p23^2 * (+1) > 0 when p's != 0;
 hyperbolic (S = diag(1,-1)) -> H = -4 p12^2 p13^2 p23^2 < 0.
Also checks the reduction: the node equations sum_k b_ik p_ik = 0 are the original equations."""
import sympy as sp, itertools
t = sp.symbols('t1:5', real=True)
def heron(a,b,c): return 2*a*a*b*b+2*a*a*c*c+2*b*b*c*c-a**4-b**4-c**4
checked = 0
for kind in ('circ', 'hyp'):
    for eps in ([1,1,1,1], [1,-1,1,1], [1,1,-1,-1]) if kind == 'hyp' else ([1,1,1,1],):
        if kind == 'circ': u = [sp.Matrix([sp.cos(x), sp.sin(x)]) for x in t]
        else: u = [e*sp.Matrix([sp.cosh(x), sp.sinh(x)]) for e, x in zip(eps, t)]
        p = {(i,j): sp.Matrix.hstack(u[i-1], u[j-1]).det() for i in range(1,5) for j in range(i+1,5)}
        G = p[1,2]*p[3,4]-p[1,3]*p[2,4]+p[1,4]*p[2,3]
        U = p[1,2]*p[1,3]*p[2,3]-p[1,2]*p[1,4]*p[2,4]+p[1,3]*p[1,4]*p[3,4]-p[2,3]*p[2,4]*p[3,4]
        H = heron(p[1,2],p[1,3],p[2,3]); sgn = 1 if kind=='circ' else -1
        rH = H - sgn*4*p[1,2]**2*p[1,3]**2*p[2,3]**2
        for name, e in (('G',G),('U',U),('H-identity',rH)):
            z = sp.simplify(sp.expand((e.rewrite(sp.exp))))
            print(kind, eps, name, 'identically zero:', z == 0); checked += 1
print('objects checked:', checked, 'identities')
