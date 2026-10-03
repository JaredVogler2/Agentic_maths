import sympy as sp
from derive import B_affine, Lseq, a, b, n, X
Dm = sp.symbols('Dm')
R, S, _, _ = B_affine(2)
L2 = Lseq(2)
c0 = b/a; c1 = (b+1)/(a+1)
m = n-1
lam = m*(Dm + c0)/(b+m)
for name, c in (('H0', c0), ('H1', c1)):
    H = sp.together(c*L2 - R - S*lam)
    al = sp.factor(H.subs(Dm, 0)); be = sp.factor(sp.diff(H, Dm))
    print(name, 'alpha =', al); print(name, 'beta =', be)
