# Independent replicator (2026-10-03). Algorithm: forced-state run-length DP counting
# working binary strings (1=works, 0=failed) of a Lin/Con/k/n:F system. Exact integers.
# At p=1/2: I_n(i) = (W_n(i;1) - W_n(i;0)) / 2^(n-1), W = #working states with comp i forced.
import sys, json, itertools
def W(n,k,i,forced):
    # state: current trailing run of failures (0..k-1); count of prefixes
    cnt=[0]*k; cnt[0]=1
    for pos in range(1,n+1):
        new=[0]*k
        choices=(forced,) if pos==i else (0,1)
        for r,c in enumerate(cnt):
            if not c: continue
            for s in choices:
                if s==1: new[0]+=c
                elif r+1<k: new[r+1]+=c
        cnt=new
    return sum(cnt)
def BI(n,k,i): return W(n,k,i,1)-W(n,k,i,0)   # = 2^(n-1) * I_n(i)
def brute(n,k,i):
    tot=0
    for bits in itertools.product((0,1),repeat=n):
        ok='0'*k not in ''.join(map(str,bits))
        if ok: tot += 1 if bits[i-1]==1 else -1
    return tot
if __name__=='__main__':
    # negative control / validation vs brute force
    nb=0
    for k in (2,3,4):
        for n in range(1,15):
            for i in range(1,n+1):
                assert BI(n,k,i)==brute(n,k,i),(n,k,i); nb+=1
    print('brute-force agreement cases:',nb)
    k,n,i,j=3,72,36,34
    a,b=BI(n,k,i),BI(n,k,j)
    print('2^71*I(36)=',a); print('2^71*I(34)=',b); print('diff I(36)-I(34) *2^71 =',a-b, 'claim holds:',a<b)
    from fractions import Fraction
    print('relative gap log10:', __import__('math').log10((b-a)/b))
    # j = tk+1 with t=11
    assert j==11*k+1
