"""RT01 red-team checker (independent of discovery code).
1. Own transcription of Bui's 19 neighbourhood grids (from TeX macros \\myC..\\myZ, arXiv:2511.00461v2 source).
2. Counts N_T(n) from rt_enum histograms (column-major window code).
3. Compare with discovery exact_counts in the certificate JSON and with OEIS A001168.
4. Lemma 'full' recurrences transcribed from the LEMMA STATEMENT (index form, not the GF form); check them on counts.
5. Certificate check in exact Fractions: v_S >= P_S(z) and v_S >= sum_{n<=N} S(n) z^n - sum_{n<=N} R_S[P](n) z^n + Phi_S(v,z),
   where R_S[P](n) is the lemma RHS evaluated on the exact counts (index form), Phi_S the GF form written here
   independently of the discovery checker, and also checks GF form == index form on random integer sequences."""
import sys, json, random
from fractions import Fraction as Fr
GR = {  # rows top->bottom ; x forbidden, o required, . free
 'C':["x.x","xox","xxx"],'D':["x..","xox","xxx"],'E':["xox","xxx"],'F':[".o.","xxx"],'G':["xo.","xxx"],
 'H':["x..","xo.","xxx"],'L':["xo..","xxxx"],'M':["x...","xo..","xxxx"],'P':["oo.","xxx"],'Q':["xoo","xxx"],
 'R':["x...","xoo.","xxxx"],'S':["x..","xoo","xxx"],'T':["xoo.","xxxx"],'U':[".oo.","xxxx"],'V':["xooo","xxxx"],
 'W':["x...","xooo","xxxx"],'X':["xoox","xxxx"],'Y':["x...","xoox","xxxx"],'Z':["x..x","xoox","xxxx"]}
def masks(g):
    R=len(g); r0=[r for r in range(R) if 'o' in g[r]][0]; c0=g[r0].index('o'); must=forb=0
    for r in range(R):
        for c,ch in enumerate(g[r]):
            dx=c-c0; dy=r0-r   # dy=+1 above
            if ch in 'ox':
                assert -1<=dx<=2 and -1<=dy<=1
                b=1<<((dx+1)*3+(dy+1))
                if ch=='o': must|=b
                else: forb|=b
    return must,forb
def load(paths):
    A={}; W={}
    for p in paths:
        for line in open(p):
            t=line.split()
            if t[0]=='A': A[int(t[1])]=A.get(int(t[1]),0)+int(t[2])
            else: W.setdefault(int(t[1]),{}); W[int(t[1])][int(t[2])]=W[int(t[1])].get(int(t[2]),0)+int(t[3])
    return A,W
if __name__=='__main__':
    cert=json.load(open(sys.argv[1])); hist=sys.argv[2].split(','); bfile=sys.argv[3]
    A,W=load(hist); NM=max(A); N=cert['N']; assert N<=NM
    cnt={}
    for k,g in GR.items():
        mm,fm=masks(g); cnt[k]=[0]+[sum(c for m,c in W[n].items() if m&mm==mm and m&fm==0) for n in range(1,NM+1)]
    checks=0; fails=0
    def chk(cond,msg):
        global checks,fails
        checks+=1
        if not cond: fails+=1; print("FAIL",msg)
    ob={}
    for line in open(bfile):
        if line.strip() and not line.startswith('#'):
            a,b=map(int,line.split()); ob[a]=b
    for n in range(1,NM+1):
        chk(A[n]==ob[n],"A(%d)"%n); chk(sum(W[n].values())==n*A[n],"sumW %d"%n)
    # compare with discovery counts
    for k in cert['exact_counts']:
        for n in range(1,N+1): chk(cert['exact_counts'][k][n-1]==cnt[k][n],"count %s(%d) disc=%d rt=%d"%(k,n,cert['exact_counts'][k][n-1],cnt[k][n]))
    print("discovery counts vs RT counts compared:",17*N)
    # Lemma 'full' in index form
    def cv(a,b,m): return sum(a[i]*b[m-i] for i in range(1,m)) if m>=2 else 0
    def cv3(a,b,c,m): return sum(a[i]*b[j]*c[m-i-j] for i in range(1,m) for j in range(1,m-i)) if m>=3 else 0
    def at(a,m): return a[m] if m>=1 else 0
    def lem(s,n):  # RHS of Lemma 'full' at n>=2 (as printed), s dict of lists indexed from 1
        C,D,E,F,G,H,P,Q,R,S,T,U,V,Wq,X,Y,Z=[s[k] for k in 'CDEFGHPQRSTUVWXYZ']
        return {
        'C': at(E,n-1), 'D': at(G,n-1), 'E': at(F,n-1), 'F': at(G,n)+at(P,n), 'G': at(E,n)+at(Q,n), 'H': at(D,n)+at(S,n),
        'U': cv(D,H,n)+cv(S,D,n)+cv(Y,R,n)+cv(Wq,Y,n)+cv3(U,Z,Z,n),
        'T': at(X,n)+at(V,n),
        'P': cv(E,H,n)+cv(Q,D,n)+cv(X,R,n)+cv(V,Y,n)+cv3(U,Y,Z,n),
        'Q': at(G,n-1)+cv(G,E,n-1)+at(U,n-2)+cv(T,G,n-2)+cv(R,U,n-2),
        'R': at(Y,n)+at(Wq,n),
        'S': at(G,n-1)+cv(E,E,n-1)+at(T,n-2)+cv(X,G,n-2)+cv(Y,U,n-2),
        'V': at(S,n-1)+cv(G,G,n-2)+cv(T,E,n-2)+cv(R,T,n-2),
        'W': at(S,n-1)+cv(E,G,n-2)+cv(X,E,n-2)+cv(Y,T,n-2),
        'X': at(D,n-1)+at(G,n-2)+at(U,n-2),
        'Y': at(C,n-1)+at(G,n-2)+at(T,n-2),
        'Z': at(C,n-1)+at(E,n-2)+at(X,n-2)}
    init={k:(1 if k in 'CDEFGH' else 0) for k in 'CDEFGHPQRSTUVWXYZ'}
    nviol=0; neq=0
    for k in init: chk(cnt[k][1]==init[k],"init %s"%k)
    for n in range(2,NM+1):
        r=lem(cnt,n)
        for k in r:
            chk(cnt[k][n]<=r[k],"lemma %s(%d): %d > %d"%(k,n,cnt[k][n],r[k]))
            if cnt[k][n]==r[k]: neq+=1
    print("Lemma 'full' instances checked n=2..%d: %d, equalities %d"%(NM,17*(NM-1),neq))
    # GF form independently written
    def phi(s,z):
        C,D,E,F,G,H,P,Q,R,S,T,U,V,Wq,X,Y,Z=[s[k] for k in 'CDEFGHPQRSTUVWXYZ']
        return {'C':z+z*E,'D':z+z*G,'E':z+z*F,'F':G+P,'G':E+Q,'H':D+S,
          'P':E*H+Q*D+X*R+V*Y+U*Y*Z,'Q':z*G+z*G*E+z*z*(U+T*G+R*U),'R':Y+Wq,
          'S':z*G+z*E*E+z*z*T+z*z*X*G+z*z*Y*U,'T':X+V,'U':D*H+S*D+Y*R+Wq*Y+U*Z*Z,
          'V':z*S+z*z*(G*G+T*E+R*T),'W':z*S+z*z*(E*G+X*E+Y*T),'X':z*D+z*z*(G+U),'Y':z*C+z*z*(G+T),'Z':z*C+z*z*(E+X)}
    # consistency: GF form vs index form on random polynomials (degree<=8), compare coefficients via evaluation at many points
    random.seed(1)
    for trial in range(3):
        s={k:[0]+[random.randint(0,9) for _ in range(8)] for k in init}
        for zt in [Fr(1,3),Fr(2,7),Fr(1,5)]:
            sv={k:sum(Fr(s[k][i])*zt**i for i in range(1,9)) for k in s}
            ph=phi(sv,zt)
            # index form: sum_n lem(s,n) z^n for n>=2, plus degree-1 constant (z for CDEFGH-type GF z-terms) up to degree 3*8+2
            for k in s:
                tot=sum(lem({kk:s[kk]+[0]*30 for kk in s},n)[k]*zt**n for n in range(2,30))
                # degree-1 terms of phi: z for C,D,E ; F,G,H inherit via E,D ; others none
                tot+= {'C':zt,'D':zt,'E':zt}.get(k,0)
                # same-index rows (F,G,H,T,R) at n=1 use s[.][1]
                if k in 'FGHTR':
                    tot+= lem({kk:s[kk]+[0]*30 for kk in s},1+0*1)[k]*zt if False else 0
                    a={'F':('G','P'),'G':('E','Q'),'H':('D','S'),'T':('X','V'),'R':('Y','W')}[k]
                    tot+= (s[a[0]][1]+s[a[1]][1])*zt
                chk(tot==ph[k],"GF/index mismatch %s"%k)
    # certificate
    z=Fr(*cert['zeta']); v={k:Fr(*cert['values'][k]) for k in init}
    Pz={k:sum(Fr(cnt[k][n])*z**n for n in range(1,N+1)) for k in init}
    # truncated R_S[P]: degree-1 part and lemma part for 2<=n<=N  (same as [Phi(P)]_{<=N})
    padded={k:cnt[k][:N+1]+[0]*(3*N+3) for k in init}
    Qz={k:Fr(0) for k in init}
    for k in 'CDE': Qz[k]+=z
    for k,a in {'F':('G','P'),'G':('E','Q'),'H':('D','S'),'T':('X','V'),'R':('Y','W')}.items(): Qz[k]+=(cnt[a[0]][1]+cnt[a[1]][1])*z
    for n in range(2,N+1):
        r=lem(padded,n)
        for k in init: Qz[k]+=r[k]*z**n
    pv=phi(v,z); minsl=None
    for k in init:
        s1=v[k]-Pz[k]; s2=v[k]-(Pz[k]-Qz[k]+pv[k])
        chk(s1>=0,"(i) %s"%k); chk(s2>=0,"(ii) %s"%k)
        print("%s slack(i)=%.3e slack(ii)=%.3e"%(k,float(s1),float(s2)))
        minsl=s2 if minsl is None else min(minsl,s2)
    print("N=%d zeta=%s 1/zeta=%s=%.10f min slack(ii)=%.3e"%(N,z,1/z,float(1/z),float(minsl)))
    print("checked %d conditions, %d failures"%(checks,fails))
    assert checks>0 and fails==0
    print("RT01: certificate VALID given Lemma 'full' and counts")
