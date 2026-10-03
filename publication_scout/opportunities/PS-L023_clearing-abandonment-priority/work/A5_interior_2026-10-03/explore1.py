from sp1_coeffs import *
from gmpy2 import mpq
import itertools
for (a,b) in [(mpq(2),mpq(1)),(mpq(1,2),mpq(3)),(mpq(3),mpq(1,3)),(mpq(1,4),mpq(1,5)),(mpq(5),mpq(7))]:
    N=12
    C=coeffs(a,b,N,N); L=Lseq(a,b,N)
    c0=b/a; c1=(b+1)/(a+1); lo,hi=min(c0,c1),max(c0,c1)
    okA=all(C[m][0]==L[m[0]] for m in C)
    T={m:C[m][1]/C[m][0] for m in C}
    between=all(lo<=T[m]<=hi for m in T)
    print(float(a),float(b),'A==L(n1):',okA,'between:',between, 'c0',float(c0),'c1',float(c1))
    for n1 in range(1,6):
        print('  n1=%d'%n1,' '.join('%.5f'%float(T[(n1,n2)]) for n2 in range(1,10)))
