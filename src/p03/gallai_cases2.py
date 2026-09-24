# Surviving join structures K_a v F_1 v ... v F_s of a 10-critical graph with n <= NMAX vertices,
# under three edge-lower-bound regimes for k-critical F on m vertices:
#   'deg' : e >= ceil(m(k-1)/2)          (min degree k-1)
#   'KY'  : Kostochka-Yancey 2014 Ore bound
#   'KYr' : KY + refined non-Ore bound (Combinatorica 2018) + k-Ore graphs on 2k-1 vertices contain K_{k-1}
import itertools, math, sys
NMAX=int(sys.argv[1]) if len(sys.argv)>1 else 18
def lb(k,m,mode):
    if k==3: return m if m%2==1 else None
    deg=math.ceil(m*(k-1)/2)
    if mode=='deg': return deg
    ky=math.ceil(((k+1)*(k-2)*m - k*(k-3))/(2*(k-1)))
    if mode=='KY': return max(deg,ky)
    # refined: Ore graphs only when m == 1 mod (k-1); those contain K_{k-1} (flag), else refined bound
    ref=math.ceil(((k+1)*(k-2)*m - max(2*k-6,k*k-5*k+2))/(2*(k-1)))
    return max(deg,ky), max(deg,ref), (m-1)%(k-1)==0
def parts(rem, mink):
    yield []
    for k in range(mink, rem+1):
        for rest in parts(rem-k, k):
            yield [k]+rest
for mode in ('deg','KY','KYr'):
    surv=[]
    for ks in parts(10,3):
        a=10-sum(ks)
        for ns in itertools.product(*[range(2*k-1,NMAX+1) for k in ks]):
            n=a+sum(ns)
            if n>NMAX or not ks: continue
            opts=[]
            for k,m in zip(ks,ns):
                r=lb(k,m,mode)
                if r is None: opts=None; break
                if mode=='KYr' and k>=4:
                    ky,ref,oreposs=r
                    # Ore option (edges = ky) allowed only if it avoids K_{k-1}-clash: clique of join = a + sum omega;
                    # K_{k-1} inside F_j plus a + other pieces' cliques >= 9 would give K_9. Keep conservative: Ore option contains K_{k-1}.
                    o=[(ref,False)]
                    if oreposs: o.append((ky,True))
                    opts.append(o)
                else:
                    opts.append([(r if not isinstance(r,tuple) else r[0],False)])
            if opts is None: continue
            for choice in itertools.product(*opts):
                es=[c[0] for c in choice]
                # clique number lower bound: a + sum over pieces (odd cycle:2, Ore piece: k-1, else 2)
                om=a+sum((k-1) if c[1] else 2 for k,c in zip(ks,choice))
                if om>=9: continue
                ok=True
                for aa in range(a+1):
                    for r in range(len(ns)+1):
                        for sub in itertools.combinations(range(len(ns)),r):
                            nn=aa+sum(ns[i] for i in sub)
                            if nn<3: continue
                            ee=aa*(aa-1)//2+sum(es[i] for i in sub)+aa*sum(ns[i] for i in sub)+sum(ns[i]*ns[j] for i,j in itertools.combinations(sub,2))
                            if ee>6*nn-12: ok=False
                if ok: surv.append((n,a,list(zip(ks,ns)),es,6*n-12))
    print(mode, 'survivors (n,a,[(k,n_F)],e_F lower,6n-12):')
    for s in sorted(set(map(lambda t:(t[0],t[1],tuple(t[2]),tuple(t[3]),t[4]),surv))): print('  ',s)
