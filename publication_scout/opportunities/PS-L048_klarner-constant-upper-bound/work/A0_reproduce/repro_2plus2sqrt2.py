"""Reproduce Bui arXiv:2412.20143: G(0)=G(1)=1, G(n)=2 sum_{m=1}^{n-1} G(m)G(n-1-m); GF (2x+1-sqrt(1-4x-4x^2))/(4x);
growth rate 2+2sqrt2 (exact, sympy). Also check A(n) <= G(n) against the OEIS A001168 b-file."""
import sympy as sp
x=sp.symbols('x')
N=40
G=[1,1]
for n in range(2,N+1): G.append(2*sum(G[m]*G[n-1-m] for m in range(1,n)))
zeta=(2*x+1-sp.sqrt(1-4*x-4*x**2))/(4*x)
ser=sp.series(zeta,x,0,N+1).removeO()
coef=[ser.coeff(x,n) for n in range(N+1)]
assert coef==G, "GF mismatch"; print("GF coefficients match recurrence for n=0..%d"%N)
roots=sp.solve(1-4*x-4*x**2,x); r=[q for q in roots if q>0][0]
print("radius (positive root of 1-4x-4x^2):",sp.nsimplify(r),"; growth 1/r =",sp.simplify(1/r),"=",sp.N(1/r,20))
assert sp.simplify(1/r-(2+2*sp.sqrt(2)))==0
# A071356 terms from OEIS (fetched 2026-10-04): 1,2,6,20,72,272,1064,4272,17504,72896,307648,1312896,5655808
assert G[1:14]==[1,2,6,20,72,272,1064,4272,17504,72896,307648,1312896,5655808]; print("matches OEIS A071356 (13 terms)")
A={}
for line in open('../../verification/A001168_bfile.txt'):
    if line.startswith('#') or not line.strip(): continue
    n,a=map(int,line.split()); A[n]=a
G2=[1,1]
for n in range(2,max(A)+1): G2.append(2*sum(G2[m]*G2[n-1-m] for m in range(1,n)))
k=0
for n,a in A.items():
    if n>=1: assert a<=G2[n]; k+=1
print("A(n) <= G(n) checked for",k,"values n=1..%d"%max(A))
