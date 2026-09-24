import math, itertools
C=math.comb
def f(k,n):
    """lower bound on edges of a k-critical graph on n vertices (None if none exist)"""
    if n<k: return None
    if n==k: return C(k,2)
    if n==k+1: return None
    ky=math.ceil(((k+1)*(k-2)*n-k*(k-3))/(2*(k-1))) if k>=4 else (n if (k==3 and n%2==1) else None)
    if k==3: return ky
    if n<=2*k-1: return max(C(n,2)-(n-k)**2-1, ky)
    return max(ky, math.ceil(n*(k-1)/2))
N=19; B=6*N-12
print('Gallai f_10(n) vs 6n-12:', [(n,f(10,n),6*n-12) for n in range(12,20)])
print('independent triple lemma L(19,t), budget',B)
for t in range(11,17):
    s=N-3-t
    L=27+f(9,t)+6*s-C(s,2)
    print('  t=%d f9=%d s=%d L=%d slack=%d'%(t,f(9,t),s,L,B-L))
