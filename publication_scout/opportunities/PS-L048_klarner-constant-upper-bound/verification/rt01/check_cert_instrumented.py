"""Independent exact checker for an 'exact initial terms' certificate of Bui's 17-type system.
Independent of work/: the system is re-transcribed here as the GF equations printed in arXiv:2511.00461v2 (proof of
the 4.5238 theorem), parsed with sympy; the truncated polynomial corrections are recomputed with sympy expand.
Checks, in exact rational arithmetic:
  (i)  v_S >= P_S(zeta)
  (ii) v_S >= P_S(zeta) - [RHS_S(P)]_{deg<=N}(zeta) + RHS_S(v)
  (iii) exact counts satisfy S(n) <= [RHS_S(P)]_n for 1<=n<=N (Bui's inequalities at small n; equality at n=1)
  (iv) A(n) agrees with the OEIS A001168 b-file and A(n) <= G(n)
Mathematical justification: deep_dive.md section 3 / findings F04."""
import sys, json
import sympy as sp
from fractions import Fraction as Fr
EQS = """C = zeta + zeta*E
D = zeta + zeta*G
E = zeta + zeta*F
F = G + P
G = E + Q
H = D + S
P = E*H + Q*D + X*R + V*Y + U*Y*Z
Q = zeta*G + zeta*(G*E) + zeta**2*(U + T*G + R*U)
R = Y + W
S = zeta*G + zeta*E**2 + zeta**2*T + zeta**2*X*G + zeta**2*Y*U
T = X + V
U = D*H + S*D + Y*R + W*Y + U*Z**2
V = zeta*S + zeta**2*(G**2 + T*E + R*T)
W = zeta*S + zeta**2*(E*G + X*E + Y*T)
X = zeta*D + zeta**2*(G + U)
Y = zeta*C + zeta**2*(G + T)
Z = zeta*C + zeta**2*(E + X)"""
zeta=sp.Symbol('zeta')
names=[l.split('=')[0].strip() for l in EQS.splitlines()]
syms={n:sp.Symbol(n) for n in names}; loc=dict(syms); loc['zeta']=zeta
rhs={l.split('=')[0].strip(): sp.sympify(l.split('=',1)[1],locals=loc) for l in EQS.splitlines()}
cert=json.load(open(sys.argv[1])); N=cert['N']
z=Fr(*cert['zeta']); v={k:Fr(*a) for k,a in cert['values'].items()}
cnt=cert['exact_counts']
assert sorted(v)==sorted(names) and all(len(cnt[k])==N for k in names)
P={k: sum(sp.Integer(cnt[k][n-1])*zeta**n for n in range(1,N+1)) for k in names}
nchecks=0; fails=0; NEV=0; NBAD=0
def ev(expr,val,zv):
    global NEV,NBAD
    ex=expr.subs({**{syms[k]:sp.Rational(val[k].numerator,val[k].denominator) for k in names}, zeta:sp.Rational(zv.numerator,zv.denominator)})
    ns=sp.nsimplify(ex); NEV+=1
    if ns!=ex: NBAD+=1; print("NSIMPLIFY ALTERED VALUE", str(ns)[:50])
    return Fr(str(ex))
def ev_old(expr,val,zv):
    return Fr(str(sp.nsimplify(expr.subs({**{syms[k]:sp.Rational(val[k].numerator,val[k].denominator) for k in names}, zeta:sp.Rational(zv.numerator,zv.denominator)})))) 
for k in names:
    full=sp.Poly(sp.expand(rhs[k].subs({syms[j]:P[j] for j in names})),zeta)
    co={m[0]:c for m,c in zip(full.monoms(),full.coeffs())}
    trunc=sum(co.get(n,0)*zeta**n for n in range(0,N+1))
    for n in range(1,N+1):   # (iii)
        nchecks+=1
        if cnt[k][n-1] > co.get(n,0): fails+=1; print("(iii) FAIL",k,n,cnt[k][n-1],co.get(n,0))
    Pz=ev(P[k],v,z); Tz=ev(trunc,v,z); Rz=ev(rhs[k],v,z)
    s1=v[k]-Pz; s2=v[k]-(Pz-Tz+Rz); nchecks+=2
    print("%s  v=%.9f  slack(i)=%.3e  slack(ii)=%.3e"%(k,float(v[k]),float(s1),float(s2)))
    if s1<0 or s2<0: fails+=1; print("FAIL",k)
# (iv)
A=cert['A']; ob={}
for line in open(sys.argv[2]):
    if line.strip() and not line.startswith('#'):
        a,b=map(int,line.split()); ob[a]=b
for n in range(1,N+1):
    nchecks+=2
    if A[n-1]!=ob[n]: fails+=1; print("A mismatch",n)
    if A[n-1]>cnt['G'][n-1]: fails+=1; print("A>G",n)
B=1/z
print("certificate N=%d zeta=%s  => growth bound 1/zeta = %s = %.10f"%(N,z,B,float(B)))
print("checked %d conditions, %d failures"%(nchecks,fails))
assert nchecks>0 and fails==0
print("CERTIFICATE VALID (conditional on Bui's Lemma 'full' and on the exact counts)")
print("ev calls",NEV,"altered by nsimplify",NBAD)
