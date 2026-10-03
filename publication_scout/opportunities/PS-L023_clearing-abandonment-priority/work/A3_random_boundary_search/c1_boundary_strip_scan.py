#!/usr/bin/env python3
"""Float64 screen (discovery only): Delta(1,n), n <= 20000, on the C1 boundary w1*mu1 = w2*mu2 with g1 = g2 = 1, w2 = 1,
for mu1 in {1.1..20} and mu2/mu1 in {1.01..10}. Prints min Delta(1,n) and n^2 Delta(1,n) at n = 1e3, 5e3, 2e4."""
import numpy as np, time
# float64 strip DP for many parameter points at once: states (0,k),(1,k) for k<=L  and (k,0),(k,1)
def strip1n(P, L):
    mu1,mu2,g1,g2,w1,w2 = (P[:,i] for i in range(6))
    K=P.shape[0]
    R0=np.zeros((L+1,K)); W1_0=np.zeros((L+1,K)); W2_0=np.zeros((L+1,K))
    R1=np.zeros((L+1,K)); W1_1=np.zeros((L+1,K)); W2_1=np.zeros((L+1,K))
    D=np.full((L+1,K),np.nan)
    # level by level: (0,k) depends on W2(0,k-1); (1,k) on W1(0,k), W2(1,k-1)
    for k in range(0,L+1):
        if k>=1: R0[k]=w2+W2_0[k-1]
        # W_u(0,k)
        for (W,mu) in ((W1_0,mu1),(W2_0,mu2)):
            W[k]=(mu*R0[k] + (k*g2*W[k-1] if k>=1 else 0))/(mu+k*g2)
        a1=w1+W1_0[k]
        if k>=1:
            a2=w2+W2_1[k-1]; D[k]=a1-a2; R1[k]=np.maximum(a1,a2)
        else:
            R1[k]=a1
        for (W,Wz,mu) in ((W1_1,W1_0,mu1),(W2_1,W2_0,mu2)):
            W[k]=(mu*R1[k] + g1*Wz[k] + (k*g2*W[k-1] if k>=1 else 0))/(mu+g1+k*g2)
    return D
P=[]
for mu1 in [1.1,1.5,2,3,5,10,20]:
    for ratio in [1.01,1.1,1.5,2,4,10]:
        mu2=mu1*ratio; w1=mu2/mu1
        P.append((mu1,mu2,1.0,1.0,w1,1.0))
P=np.array(P)
t=time.time()
L=20000
D=strip1n(P,L)
print('time %.1f'%(time.time()-t))
for i,p in enumerate(P):
    d=D[1:,i]; mn=d.min()
    print('mu1=%5.2f mu2=%6.2f w1=%5.2f  min D(1,n)=%.3e at n=%d   n^2 D at n=1e3,5e3,2e4: %.4e %.4e %.4e'%(p[0],p[1],p[4],mn,d.argmin()+1, D[1000,i]*1e6, D[5000,i]*25e6, D[20000,i]*4e8))
