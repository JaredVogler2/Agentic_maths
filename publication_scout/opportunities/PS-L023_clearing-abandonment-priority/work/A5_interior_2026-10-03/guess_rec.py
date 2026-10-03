"""Guess linear recurrences in n2 (polynomial coefficients) for B(n1, .) at fixed rational a, b."""
import sys, flint
from gmpy2 import mpq
from sp1_coeffs import coeffs
def nullity(rows):
    M=flint.fmpq_mat(len(rows),len(rows[0]),[flint.fmpq(int(x.numerator),int(x.denominator)) for r in rows for x in r])
    return M.ncols()-M.rank()
def test(u, start, order, deg, inhom=True):
    rows=[]
    for n in range(start+order, len(u)):
        row=[]
        for i in range(order+1):
            for k in range(deg+1): row.append(mpq(n)**k*u[n-i])
        if inhom:
            for k in range(deg+1): row.append(mpq(n)**k)
        rows.append(row)
    if len(rows) < len(rows[0])+5: return None
    return nullity(rows)
a,b=mpq(7,3),mpq(2,5)
N=70
C=coeffs(a,b,6,N)
for n1 in range(1,6):
    u=[None]+[C[(n1,n2)][1] for n2 in range(1,N+1)]
    found=None
    for order in range(1,8):
        for deg in range(0,7):
            k=test(u,1,order,deg)
            if k: found=(order,deg,k); break
        if found: break
    print('n1',n1,'(order,deg,nullity)',found)
