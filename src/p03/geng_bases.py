# Independent base enumerator (nauty geng on complements + exact filters, no SMS):
# H on t vertices, chi(H) >= 9, delta(H) >= 8, omega(H) <= 8, emin <= e(H) <= emax.
# Complement Hc: e(Hc) = C(t,2)-e(H), Delta(Hc) <= t-9, alpha(Hc) = omega(H) <= 8.
import sys, subprocess, itertools, networkx as nx
from pysat.solvers import Solver
from pysat.formula import IDPool
def colourable(G,k):
    nodes=list(G.nodes()); pool=IDPool(); cl=[[pool.id((v,c)) for c in range(k)] for v in nodes]
    for u,v in G.edges():
        for c in range(k): cl.append([-pool.id((u,c)),-pool.id((v,c))])
    with Solver(name='cadical195',bootstrap_with=cl) as s: return s.solve()
t,emin,emax=map(int,sys.argv[1:4])
N=t*(t-1)//2
cmd=['nauty-geng','-q',f'-D{t-9}',str(t),f'{N-emax}:{N-emin}']
out=subprocess.run(cmd,capture_output=True,text=True).stdout.split()
res=[]
for g6 in out:
    Hc=nx.from_graph6_bytes(g6.encode()); H=nx.complement(Hc)
    if max(len(c) for c in nx.find_cliques(H))>8: continue
    if colourable(H,8): continue
    res.append(H)
print('complements generated',len(out),'bases',len(res))
for H in res:
    print(sorted(H.degree(v) for v in H), H.number_of_edges(), nx.to_graph6_bytes(H,header=False).decode().strip())
