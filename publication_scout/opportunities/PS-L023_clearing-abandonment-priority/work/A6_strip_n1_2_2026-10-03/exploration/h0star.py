import sympy as sp
from derive import B_affine, Lseq, a, b, n, X
Dm = sp.symbols('Dm')
R, S, _, _ = B_affine(2)
L2 = Lseq(2); c0=b/a; c1=(b+1)/(a+1)
m=n-1; F=b*(a-b)/a; Dstar=F/(a*(m+b-1)+b)
lam = m*(Dm + c0)/(b+m)
H0s = sp.factor(sp.together((c0*L2 - R - S*lam).subs(Dm, Dstar)))
print('H0@D* =', H0s)
H1s = sp.factor(sp.together((c1*L2 - R - S*lam).subs(Dm, Dstar)))
print('H1@D* =', H1s)
