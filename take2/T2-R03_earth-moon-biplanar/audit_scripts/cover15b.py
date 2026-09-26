import sys, itertools, networkx as nx
sys.path.insert(0,'/home/user/Agentic_maths/src/p03/leaves_t12_t15')
exec(open('cover15.py').read().split('# 1) orbit coverage')[0])
for m in (1,2,3):
    E0=set(dg7(m)[0])
    for a,b in itertools.combinations(range(13),2):
        if (a,b) in E0: continue
        G=G_of(E0|{(a,b)})
        cov=any(nx.is_isomorphic(G,H) for H in inst.values())
        if not cov: print('m',m,'uncovered non-edge',(a,b),'omega',omega(G))
