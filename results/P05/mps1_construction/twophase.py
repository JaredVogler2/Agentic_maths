import sys, json, random
from ortools.sat.python import cp_model
from coarse3 import zok, wok, tqok, qqok, solve
def relaxed(K, seed, tl=30):
    m=cp_model.CpModel(); full={b:[] for b in range(K)}; usec={}; gad=[]
    def add(name,args,fulls,cs):
        v=m.NewBoolVar(''); gad.append((v,name,args))
        for b in fulls: full[b].append(v)
        for c in cs: usec.setdefault(c,[]).append(v)
    for X in range(K):
        for Y in range(X+1,K):
            if zok(X,Y,K) or wok(X,Y,K): add('P',(X,Y),[X,Y],[Y-X])
    for S in range(K):
        for D in range(1,K):
            if tqok(S,D,K): add('TQ',(S,D),[S,S-D,S+D],[D])
            if qqok(S,D,K): add('QQ',(S,D),[S,S-D,S+D,S+2*D],[D])
            # mirrored versions are the same block sets in the relaxed model
    for b in range(K): m.AddExactlyOne(full[b])
    for c,l in usec.items():
        if len(l)>1: m.AddAtMostOne(l)
    s=cp_model.CpSolver(); s.parameters.max_time_in_seconds=tl; s.parameters.num_workers=4
    s.parameters.random_seed=seed; s.parameters.randomize_search=True
    r=s.Solve(m)
    if r not in (cp_model.OPTIMAL,cp_model.FEASIBLE): return None
    return [(n,a) for v,n,a in gad if s.Value(v) and n!='P']
K=int(sys.argv[1])
for seed in range(int(sys.argv[2])):
    tri=relaxed(K,seed)
    if tri is None: print('relaxed none'); break
    # each relaxed triple/quad may be realised as itself or as the mirror of its mirror image
    fixed=set()
    opts=[]
    for n,(S,D) in tri:
        opts.append([(n,(S,D)),('M'+n,(K-1-S,D))])
    # choose orientation randomly
    random.seed(seed)
    for o in opts: fixed.add(tuple(random.choice(o)))
    st,plan,ng=solve(K,60,workers=4,fixed=fixed)
    print(seed,sorted(fixed),st,flush=True)
    if st=='FEAS':
        print(json.dumps({'K':K,'status':st,'plan':plan})); break
