"""Build a rational certificate for the 'exact initial terms' variant of Bui's 17-type system.
Usage: python3 make_cert.py <hist file> <N> <bound B as decimal string> <out.json>
Certificate: zeta = 1/B, values v_S (rationals with denominator 10^12) such that, exactly,
   v_S >= P_S(zeta)                                   (P_S = sum_{n<=N} exact S(n) zeta^n)
   v_S >= P_S(zeta) - [Phi_S(P)]_{<=N}(zeta) + Phi_S(v)  (Phi = Bui's GF right-hand side)
"""
import sys, json
from fractions import Fraction as Fr
sys.path.insert(0,'../A2_enum')
from patterns import counts
from systems import SYS17
from threshold import correction
from explore_N import iterate0
def evalF(c,z): 
    s=Fr(0); p=Fr(1)
    for a in c: s+=a*p; p*=z
    return s
def phiF(sy,S,z,v):
    tot=Fr(0)
    for co,k,vs in sy[S]:
        p=Fr(co)*z**k
        for x in vs: p*=v[x]
        tot+=p
    return tot
hist,N,B,out=sys.argv[1],int(sys.argv[2]),Fr(sys.argv[3]),sys.argv[4]
cnt=counts(hist); sy=SYS17
cor=correction(sy,cnt,N); P={S:[0]+list(cnt[S][:N]) for S in sy}
z=1/B
D=10**12
import numpy as np
names=list(sy)
v=iterate0(sy,float(z),cor,P,it=2000000)
assert v is not None, "float iteration diverged at zeta=1/B: B is below the system threshold"
def jac(v):
    J=np.zeros((len(names),len(names)))
    for a,S in enumerate(names):
        for co,k,vs in sy[S]:
            for idx,x in enumerate(vs):
                p=co*float(z)**k
                for jdx,y in enumerate(vs):
                    if jdx!=idx: p*=v[y]
                J[a,names.index(x)]+=p
    return J
J=jac(v); ev=np.linalg.eigvals(J); rho=max(abs(ev)); print("spectral radius of Jacobian at fixed point: %.6f"%rho)
w=np.linalg.solve(np.eye(len(names))-J,np.ones(len(names)))  # (I-J)w = 1, w>0 when rho<1
assert (w>0).all(); w=w/w.max()
for eta in (1e-9,1e-8,1e-7,1e-6,1e-5,1e-4):
    vr={S:Fr(int((v[S]+eta*w[a])*D)+1,D) for a,S in enumerate(names)}
    ok=True; slack={}
    for S in sy:
        lhs=vr[S]; pz=evalF(P[S],z); rhs=evalF(cor[S],z)+phiF(sy,S,z,vr)
        slack[S]=min(lhs-pz,lhs-rhs)
        if slack[S]<0: ok=False
    print("eta",eta,"ok" if ok else "fail", "min slack %.3e"%float(min(slack.values())))
    if ok:
        json.dump({"system":"Bui 2511.00461v2 Lemma full (17 types)","N":N,"B":sys.argv[3],
                   "zeta":[z.numerator,z.denominator],
                   "values":{S:[vr[S].numerator,vr[S].denominator] for S in sy},
                   "exact_counts":{S:cnt[S][:N] for S in sy},"A":cnt['A'][:N]},open(out,'w'),indent=0)
        print("certificate written",out); break
else:
    sys.exit(1)
