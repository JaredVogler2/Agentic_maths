import networkx as nx, itertools
from dg import DG
dgs={m:nx.Graph([tuple(e) for e in DG(m)[1]]) for m in (1,2,3)}
for j in range(10):
    a=open(f"/home/user/Agentic_maths/results/P03/bases/base15_{j}.txt").read().split()
    n,e=int(a[0]),int(a[1]); nums=list(map(int,a[2:])); G=nx.Graph(); G.add_nodes_from(range(n)); G.add_edges_from(zip(nums[0::2],nums[1::2]))
    U=[v for v in G if G.degree(v)==n-1]; R=G.subgraph([v for v in G if v not in U[:2]]).copy()
    iso=[m for m in dgs if nx.is_isomorphic(R,dgs[m])]
    sub=[m for m in dgs if R.number_of_edges()==42 and nx.algorithms.isomorphism.GraphMatcher(R,dgs[m]).subgraph_is_monomorphic()]
    om=max(len(c) for c in nx.find_cliques(G))
    print(f"base15_{j}: e(H)={e}, universal={len(U)}, e(R)={R.number_of_edges()}, iso DG_m={iso}, contains DG_m (if 42)={sub}, omega(H)={om}, mindeg R={min(d for _,d in R.degree())}")
