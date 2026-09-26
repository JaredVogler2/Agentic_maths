# Usage: python3 leaf16a2.py LO HI   (candidate index range; 1522 candidates in total)
# Status (2026-09-26): candidates 0..19 all UNSAT (<= 14 lazy iterations each, 2.9 s). A full run 0..1522 hit a
# 420 s timeout with no survivor printed before the cut-off (progress was not logged then). A full run needs more
# than 7 CPU-min; run it in slices, e.g. 0 400, 400 800, 800 1200, 1200 1522.
# Independent re-implementation (take2 T2-R03 audit) of the leaf-16, alpha(F+)=2 refutation.
# Candidates: complements Fc of F+ (15 vertices): triangle-free, connected, min deg>=2, max deg<=7, 45..50 edges,
# factor-critical.  For each: unknown edges x[i][v] between independent triple I and F+.  Necessary conditions:
# d_J(i)>=8, d_J(v)>=8, e(J)=e(F+)+sum x <=84, no i complete to a 7-clique of F+, lex order on I rows,
# and J not 8-colourable (lazy clauses: every 8-colouring of F+ is blocked by some i seeing all 8 classes).
import sys, itertools, time, networkx as nx
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
def colour8(n, E):
    k=8; v=lambda x,c: x*k+c+1
    with Solver(name='cadical195') as S:
        for x in range(n): S.add_clause([v(x,c) for c in range(k)])
        for a,b in E:
            for c in range(k): S.add_clause([-v(a,c),-v(b,c)])
        if not S.solve(): return None
        m=set(l for l in S.get_model() if l>0)
        return [next(c for c in range(k) if v(x,c) in m) for x in range(n)]
def run(g6, maxit=100000):
    Fc=nx.from_graph6_bytes(g6.encode()); F=nx.complement(Fc); n=15
    eF=F.number_of_edges(); pool=IDPool()
    x=[[pool.id(('x',i,v)) for v in range(n)] for i in range(3)]
    S=Solver(name='cadical195')
    def card(lits,bound,kind):
        enc=(CardEnc.atleast if kind=='ge' else CardEnc.atmost)(lits=lits,bound=bound,vpool=pool,encoding=EncType.seqcounter)
        for cl in enc.clauses: S.add_clause(cl)
    for i in range(3): card(x[i],8,'ge')
    card([x[i][v] for i in range(3) for v in range(n)],84-eF,'le')
    for v in range(n):
        need=8-F.degree(v)
        if need>0: card([x[i][v] for i in range(3)],need,'ge')
    for C in nx.find_cliques(F):
        if len(C)>=7:
            for C7 in itertools.combinations(C,7):
                for i in range(3): S.add_clause([-x[i][u] for u in C7])
    # lex: row0 >=lex row1 >=lex row2 (valid: I rows interchangeable). Simple encoding via equality prefix vars.
    for a,b in ((0,1),(1,2)):
        eq_prev=None
        for v in range(n):
            # if prefix equal then x[a][v] >= x[b][v]
            cl=[x[a][v],-x[b][v]]
            if eq_prev is not None: cl=[-eq_prev]+cl
            S.add_clause(cl)
            e=pool.id(('eq',a,b,v))  # e -> (prefix eq and x_a==x_b)
            if eq_prev is not None: S.add_clause([-e,eq_prev])
            S.add_clause([-e,x[a][v],-x[b][v]]); S.add_clause([-e,-x[a][v],x[b][v]])
            # e <- (eq_prev and equal)
            base=[] if eq_prev is None else [-eq_prev]
            S.add_clause(base+[e,x[a][v],x[b][v]]); S.add_clause(base+[e,-x[a][v],-x[b][v]])
            eq_prev=e
    FE=list(F.edges()); it=0
    while it<maxit:
        if not S.solve(): S.delete(); return ('UNSAT',it)
        m=set(l for l in S.get_model() if l>0)
        N=[[v for v in range(n) if x[i][v] in m] for i in range(3)]
        E=FE+[(15+i,v) for i in range(3) for v in N[i]]
        col=colour8(18,E)
        if col is None: S.delete(); return ('SURVIVOR',it,N)
        classes=[[v for v in range(n) if col[v]==c] for c in range(8)]
        classes=[c for c in classes if c]
        z=[pool.id(('z',it,i)) for i in range(3)]
        S.add_clause(z)
        for i in range(3):
            for cl in classes: S.add_clause([-z[i]]+[x[i][v] for v in cl])
        it+=1
    S.delete(); return ('TIMEOUT',it)
if __name__=='__main__':
    import os, subprocess
    here=os.path.dirname(os.path.abspath(__file__)); g6f=os.path.join(here,'tf15.g6')
    if not os.path.exists(g6f):   # 0.5 s: triangle-free, connected, mindeg>=2, maxdeg<=7, 45..50 edges, 15 vertices
        open(g6f,'w').write(subprocess.run(['nauty-geng','-tcq','-d2','-D7','15','45:50'],capture_output=True,text=True).stdout)
    lines=[l.strip() for l in open(g6f) if l.strip()]
    import networkx as nx
    lo,hi=int(sys.argv[1]),int(sys.argv[2])
    fc=[]
    for g6 in lines:
        G=nx.from_graph6_bytes(g6.encode())
        if all(len(nx.max_weight_matching(G.subgraph([u for u in G if u!=v]),maxcardinality=True))==7 for v in G): fc.append(g6)
    print('factor-critical candidates:',len(fc),flush=True)
    t0=time.time(); stats={}; its=[]
    for k,g6 in enumerate(fc[lo:hi]):
        r=run(g6); stats[r[0]]=stats.get(r[0],0)+1; its.append(r[1])
        if r[0]!='UNSAT': print('candidate',lo+k,g6,r,flush=True)
        if (k+1)%50==0: print(f'  progress: {k+1} done, {stats}, {time.time()-t0:.1f}s',flush=True)
    print(f'range [{lo},{min(hi,len(fc))}): {stats}, max iterations {max(its) if its else 0}, mean {sum(its)/max(1,len(its)):.1f}, {time.time()-t0:.1f}s',flush=True)
