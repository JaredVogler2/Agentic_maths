import sympy as sp
from derive import B_affine, Lseq, a, b, n, X
R, S, _, _ = B_affine(2)
L2 = Lseq(2); c0=b/a; c1=(b+1)/(a+1)
kt = sp.factor(sp.numer(sp.together(S)))  # kappa-tilde(n)
print('kt =', sp.collect(sp.expand(kt), n))
print('kt(0) =', sp.factor(kt.subs(n,0)))
print('kt at a=b+1:', sp.factor(kt.subs(a,b+1)), ' at a=b+2:', sp.factor(kt.subs(a,b+2)))
# recurrence: Z(n) = R(n)+S(n)*Lam(n-1) - c*L2 ; Lam(n-1) = (n-1)/(n-1+a) (Lam(n-2) + b/(b+n-2))
for nm, c in (('Z0', c0), ('Z1', c1)):
    Zn, Zp = sp.symbols('Zn Zp')
    Lp = (Zp - R.subs(n, n-1) + c*L2)/S.subs(n, n-1)   # Lam(n-2)
    Lc = (n-1)/(n-1+a)*(Lp + b/(b+n-2))
    rhs = sp.together(R + S*Lc - c*L2)
    # rhs = u*Zp + v ; write (n+a+1)(n+b+1) kt(n-1) Zn = (n-1)(n+b+1) kt(n) Zp + sig
    u = sp.factor(sp.diff(rhs, Zp)); v = sp.factor(rhs.subs(Zp, 0))
    print(nm, 'u =', u)
    sig = sp.factor(v*(n+a+1)*(n+b+1)*kt.subs(n, n-1))
    print(nm, 'sigma =', sig)
