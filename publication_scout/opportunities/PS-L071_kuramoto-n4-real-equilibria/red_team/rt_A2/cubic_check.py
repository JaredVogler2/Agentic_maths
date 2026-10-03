"""Red-team A2: check derive.out's quartic consistency condition equals (const)*p12*(unit cubic) on the Klein quadric."""
import sympy as sp
p12,p13,p14,p23,p24,p34 = sp.symbols('p12 p13 p14 p23 p24 p34')
U4 = p12**2*p13*p23 - p12**2*p14*p24 + p13**2*p14*p24 - p13*p14**2*p23 - p13*p23*p24**2 + p14*p23**2*p24
U3 = p12*p13*p23 - p12*p14*p24 + p13*p14*p34 - p23*p24*p34
sub = {p34: (p13*p24 - p14*p23)/p12}
r = sp.simplify(sp.together(U4 - p12*U3.subs(sub)))
r2 = sp.simplify(sp.together(U4 + p12*U3.subs(sub)))
print('U4 - p12*U3 on quadric:', r); print('U4 + p12*U3 on quadric:', r2)
print('objects checked: 1 identity')
