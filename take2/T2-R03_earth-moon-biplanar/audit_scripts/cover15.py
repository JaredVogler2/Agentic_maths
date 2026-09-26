# take2 T2-R03 audit (2026-09-26): coverage of the stored t=15 bases by the SAT-closed instances of
# src/p03/leaves_t12_t15/run_all.sh. Output recorded in ../AUDIT.md section 4 / I-6. Runtime < 1 min.
# Audit check: do the SAT-closed t=15 instances (endtoend_t15 runs) cover all 10 stored t=15 bases,
# and do the 11 DG7_m+e specs cover every non-edge orbit of DG7_m (m=1,2,3)?
import sys, itertools, glob, networkx as nx
sys.path.insert(0,'/home/user/Agentic_maths/src/p03/leaves_t12_t15')
from lemmas_t15 import dg7
from endtoend_t15 import blowup_complement
def G_of(E,n=13):
    G=nx.Graph(); G.add_nodes_from(range(n)); G.add_edges_from(E); return G
inst={}
for m in (1,2,3): inst[f'DG7_m{m}']=G_of(dg7(m)[0])
specs=[(1,0,5),(1,0,6),(1,6,11),(2,5,12),(2,0,5),(2,0,7),(2,7,11),(3,5,12),(3,0,5),(3,0,8),(3,8,11)]
for m,a,b in specs:
    E=set(dg7(m)[0]); assert (a,b) not in E; E.add((a,b)); inst[f'DG7_m{m}+({a},{b})']=G_of(E)
inst['blowup(1,2,4,4,2)']=G_of(blowup_complement([1,2,4,4,2]))
omega=lambda G:max(len(c) for c in nx.find_cliques(G))
# 1) orbit coverage of DG7_m + e
for m in (1,2,3):
    E0=set(dg7(m)[0]); miss=0; k7=0; tot=0
    for a,b in itertools.combinations(range(13),2):
        if (a,b) in E0: continue
        tot+=1; G=G_of(E0|{(a,b)})
        if omega(G)>=7: k7+=1
        if not any(nx.is_isomorphic(G,H) for k,H in inst.items() if k.startswith(f'DG7_m{m}+')):
            # may be iso to another m's +e instance
            if not any(nx.is_isomorphic(G,H) for H in inst.values()): miss+=1
    print(f'm={m}: {tot} non-edges, {k7} give K7, uncovered={miss}')
# 2) base coverage
for fn in sorted(glob.glob('/home/user/Agentic_maths/results/P03/bases/base15_*.txt')):
    tok=open(fn).read().split(); t,mm=int(tok[0]),int(tok[1])
    E=[(int(tok[2+2*k]),int(tok[3+2*k])) for k in range(mm)]
    H=G_of(E,15); assert all(H.degree(z)==14 for z in (0,1))
    R=H.subgraph(range(2,15)).copy()
    hits=[k for k,G in inst.items() if nx.is_isomorphic(R,G)]
    print(fn.split('/')[-1], 'e(R)=',R.number_of_edges(),'omega(R)=',omega(R),'->',hits)
print('instances with omega>=7:',[k for k,G in inst.items() if omega(G)>=7])
