"""Expansion of the one-glue face return map for n=4: charpoly lam^2 - T lam + D with
T = 2 r1 r3 + r2^2 - r2 r3^2, D = r1^2 r2.  Both roots have modulus > 1 iff D > 1 and |T| < 1 + D
(Schur-Cohn for the reversed polynomial D mu^2 - T mu + 1).  Prove on r1 > r2 > r3 > 1 via the
substitution r3 = 1+c, r2 = 1+c+b, r1 = 1+c+b+a (a,b,c > 0): every coefficient positive."""
import sympy as sp
a,b,c=sp.symbols('a b c',positive=True)
r3=1+c; r2=1+c+b; r1=1+c+b+a
T=2*r1*r3+r2**2-r2*r3**2; D=r1**2*r2
for name,expr in [('1+D-T',1+D-T),('1+D+T',1+D+T),('D-1',D-1)]:
    P=sp.Poly(sp.expand(expr),a,b,c)
    coeffs=P.coeffs()
    print(name,': terms',len(coeffs),' min coeff',min(coeffs),' constant term',P.coeff_monomial(1),
          ' all coefficients >= 0:',all(x>=0 for x in coeffs))
# also the non-strict boundary: r1 >= r2 >= r3 >= 1 (a,b,c >= 0): value at a=b=c=0
print('at r1=r2=r3=1: 1+D-T =',(1+D-T).subs({a:0,b:0,c:0}),' 1+D+T =',(1+D+T).subs({a:0,b:0,c:0}))
