import sys, networkx as nx
sys.path.insert(0,'.')
from ref_check import chi_at_most
out=open('ref_a2_bases.g6','w'); k=0; stats={}
for line in open('ref_tf.g6'):
    H=nx.from_graph6_bytes(line.strip().encode()); F=nx.complement(H)
    adj=[list(F[v]) for v in range(15)]
    if chi_at_most(adj,15,7): stats['chi<=7']=stats.get('chi<=7',0)+1; continue
    if max(len(c) for c in nx.find_cliques(F))>7: stats['K8']=stats.get('K8',0)+1; continue
    if min(d for _,d in F.degree())<7: stats['delta']=stats.get('delta',0)+1; continue
    if any((not F.has_edge(x,y)) and set(F[x])<=set(F[y]) for x in F for y in F if x!=y): stats['dom']=stats.get('dom',0)+1; continue
    out.write(nx.to_graph6_bytes(F,header=False).decode()); k+=1
out.close(); print(k, stats)
