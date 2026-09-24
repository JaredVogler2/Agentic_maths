import sys, ast, itertools, json, time
import networkx as nx
from ortools.sat.python import cp_model
def maxtf(G, tl=60, workers=1):
    m=cp_model.CpModel(); x={}
    for u,v in G.edges(): a,b=min(u,v),max(u,v); x[(a,b)]=m.NewBoolVar('')
    for a,b,c in itertools.combinations(sorted(G.nodes()),3):
        if G.has_edge(a,b) and G.has_edge(a,c) and G.has_edge(b,c):
            m.AddBoolOr([x[(a,b)].Not(),x[(a,c)].Not(),x[(b,c)].Not()])
    m.Maximize(sum(x.values()))
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=workers
    st=s.Solve(m)
    return int(s.ObjectiveValue()), int(s.BestObjectiveBound()), st==cp_model.OPTIMAL, [e for e,v in x.items() if s.Value(v)]
if __name__=='__main__':
    n=int(sys.argv[1]); lim=int(sys.argv[2]); out=open(sys.argv[3],'w')
    k=0
    for line in sys.stdin:
        if not line.startswith('['): continue
        k+=1
        if k>lim: break
        F=nx.Graph(); F.add_nodes_from(range(n)); F.add_edges_from(ast.literal_eval(line.strip()))
        G=nx.complement(F); t=time.time()
        val,bd,opt,E=maxtf(G)
        rec={'idx':k,'F_g6':nx.to_graph6_bytes(F,header=False).decode().strip(),'eG':G.number_of_edges(),'maxtf':val,'bound':bd,'opt':opt,'witness':E,'excluded':val>4*n-8}
        out.write(json.dumps(rec)+'\n'); out.flush()
        print(k,'eG',rec['eG'],'maxtf',val,'bound',bd,'opt',opt,'EXCLUDED' if rec['excluded'] else 'survives','%.1fs'%(time.time()-t),flush=True)
