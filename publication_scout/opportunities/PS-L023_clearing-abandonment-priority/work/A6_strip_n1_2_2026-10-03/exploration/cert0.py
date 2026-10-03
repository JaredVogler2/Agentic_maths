import sympy as sp
from derive import B_affine, Lseq, a, b, n, X
t,k=sp.symbols('t k',positive=True)
Dm = sp.symbols('Dm')
R, S, _, _ = B_affine(2)
L2 = Lseq(2); c0=b/a
m=n-1; F=b*(a-b)/a; Dstar=F/(a*(m+b-1)+b)
H0s = sp.factor(sp.together((c0*L2 - R - S*(m*(Dm + c0)/(b+m))).subs(Dm, Dstar)))
num = sp.numer(H0s)
P0 = sp.factor(num/(-b*(a-b)))
print(P0.free_symbols)
Q = sp.expand(P0.subs({b:a+t, n:k+2}))
poly = sp.Poly(Q, a, t, k)
neg = [(mon, c) for mon, c in poly.terms() if c < 0]
print('terms', len(poly.terms()), 'negative', len(neg)); print(neg[:30])
