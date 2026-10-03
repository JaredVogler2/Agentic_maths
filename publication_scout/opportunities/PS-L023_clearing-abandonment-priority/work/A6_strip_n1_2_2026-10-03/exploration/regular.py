import sympy as sp
from derive import B_affine, Lseq, a, b, n, X, Lam
R, S, _, _ = B_affine(2)
L2 = Lseq(2); c0=b/a; c1=(b+1)/(a+1)
m = n-1
def LamB(k, mm):  # Lam_{b+k}(mm), rational
    val = mm/(mm+b)
    for t in range(k):
        cc = b+t
        val = ((cc+1-b)*val + b*mm/(cc+1))/(mm+cc+1)
    return sp.factor(val)
L1, L2b = LamB(1, m), LamB(2, m)
I = L1 + (a-b-1)*(L2b - L1)
K = sp.factor(S*(a-b-1)*(a-b-2))
z1 = sp.factor(sp.together(R + S*I - c1*L2))
z0 = sp.factor(sp.together(R + S*I - c0*L2))
print('K =', K)
print('zhat1 denominator:', sp.factor(sp.denom(z1)))
print('zhat0 denominator:', sp.factor(sp.denom(z0)))
import pickle
pickle.dump(dict(K=K, z1=z1, z0=z0), open('regular.pkl','wb'))
