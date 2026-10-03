"""Independent exact SAT check of leaf t=15 (auditor's own encoding, not derived from endtoend_t15.py).
G = H + w + I, I={i0,i1,i2} independent; unknowns: N_Q(w), T_i, [i~w].
Constraints: d(w)>=9, d(i)>=9, e(G)<=102, K9-free, and G not 9-colourable expressed exactly over all
9-colourings (partitions into 9 independent classes) of H.  (a)/(P1)/(P2) are NOT imposed."""
import itertools, sys, time
from pysat.formula import IDPool
from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical153
sys.path.insert(0,'.')
from dg import DG, partitions

def solve(Hn, HE, label, extra_k9=True, budget=102):
    V=list(range(Hn)); E={frozenset(e) for e in HE}
    P=partitions(V,E,9); P=[p for p in P if len(p)==9]
    pool=IDPool(); cl=[]
    nw=[pool.id(('w',v)) for v in V]; t=[[pool.id(('t',i,v)) for v in V] for i in range(3)]; iw=[pool.id(('iw',i)) for i in range(3)]
    def atleast(lits,k):
        cl.extend(CardEnc.atleast(lits,k,vpool=pool,encoding=EncType.seqcounter).clauses)
    atleast(nw+iw,9)
    for i in range(3): atleast(t[i]+[iw[i]],9)
    allv=nw+[x for i in range(3) for x in t[i]]+iw
    cl.extend(CardEnc.atmost(allv,budget-len(E),vpool=pool,encoding=EncType.seqcounter).clauses)
    if extra_k9:
        for k in (7,8):
            for K in itertools.combinations(V,k):
                if all(frozenset(p) in E for p in itertools.combinations(K,2)):
                    if k==8:
                        cl.append([-nw[v] for v in K])
                        for i in range(3): cl.append([-t[i][v] for v in K])
                    else:
                        for i in range(3): cl.append([-iw[i]]+[-t[i][v] for v in K]+[-nw[v] for v in K])
    for pi,p in enumerate(P):
        hit={}
        for i in range(3):
            for c,cls in enumerate(p):
                h=pool.id(('h',pi,i,c)); hit[i,c]=h
                # h <-> OR t[i][v], v in cls
                cl.append([-h]+[t[i][v] for v in cls])
                for v in cls: cl.append([h,-t[i][v]])
        for c,cls in enumerate(p):
            # if w misses class c, some i blocked by c
            bl=[]
            for i in range(3):
                b=pool.id(('b',pi,c,i)); bl.append(b)
                for c2 in range(9):
                    if c2!=c: cl.append([-b,hit[i,c2]])
                cl.append([-b,hit[i,c],iw[i]])
            cl.append([nw[v] for v in cls]+bl)
    # symmetry: I-vertices are interchangeable -> rows (iw_i, t_i) lexicographically nonincreasing
    for i in range(2):
        a=[iw[i]]+t[i]; b=[iw[i+1]]+t[i+1]
        eq=[pool.id(('eq',i,j)) for j in range(len(a)+1)]
        cl.append([eq[0]])
        for j in range(len(a)):
            cl.append([-eq[j],a[j],-b[j]])
            cl.append([-eq[j+1],eq[j]]); cl.append([-eq[j+1],-a[j],b[j]]); cl.append([-eq[j+1],a[j],-b[j]])
            cl.append([eq[j+1],-eq[j],a[j],b[j]]); cl.append([eq[j+1],-eq[j],-a[j],-b[j]])
    s=Cadical153(bootstrap_with=cl); t0=time.time(); r=s.solve(); dt=time.time()-t0
    model=s.get_model() if r else None
    print(f"{label}: colourings={len(P)} vars={pool.top} clauses={len(cl)} -> {'SAT' if r else 'UNSAT'} ({dt:.1f}s)",flush=True)
    return r, model, pool

def KjoinDG(m, extra=None):
    V,E,*_=DG(m); idx={v:j+2 for j,v in enumerate(V)}
    HE=[(0,1)]+[(z,j) for z in (0,1) for j in range(2,15)]+[(idx[a],idx[b]) for a,b in (tuple(e) for e in E)]
    if extra: HE.append((idx[extra[0]],idx[extra[1]]))
    return HE

if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="dg":
        for m in map(int,sys.argv[2:]): solve(15,KjoinDG(m),f"K2vDG(7)_{m}")
    elif mode=="dg_nok9":
        for m in (1,2,3): solve(15,KjoinDG(m),f"K2vDG(7)_{m} no-K9",extra_k9=False)
    elif mode=="bases":
        for j in range(10):
            a=open(f"/home/user/Agentic_maths/results/P03/bases/base15_{j}.txt").read().split()
            n,e=int(a[0]),int(a[1]); nums=list(map(int,a[2:])); HE=list(zip(nums[0::2],nums[1::2])); assert len(HE)==e
            solve(n,HE,f"base15_{j} (e(H)={e})")
    elif mode=="posctrl":
        solve(15,KjoinDG(1),"K2vDG(7)_1 budget 110 (positive control)",budget=110)
