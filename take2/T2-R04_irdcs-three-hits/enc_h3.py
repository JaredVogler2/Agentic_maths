# Independent from-the-definition CNF for "H-cover of [1,n] exists" (take2 audit, T2-R04).
# Variable per class (a,m), m>=2, 1<=a<=m, |S(a,m)|>=H. Each point: exactly one class; each modulus: at most one class.
import sys, itertools
n=int(sys.argv[1]); H=int(sys.argv[2]); out=sys.argv[3]
cls=[(a,m) for m in range(2,n+1) for a in range(1,m+1) if len(range(a,n+1,m))>=H]
var={c:i+1 for i,c in enumerate(cls)}
cont={x:[] for x in range(1,n+1)}
for (a,m) in cls:
    for x in range(a,n+1,m): cont[x].append(var[(a,m)])
cl=[]
for x in range(1,n+1):
    cl.append(cont[x])                       # at least one (empty clause if none: trivially UNSAT)
    cl += [[-u,-v] for u,v in itertools.combinations(cont[x],2)]
bym={}
for (a,m) in cls: bym.setdefault(m,[]).append(var[(a,m)])
for m,vs in bym.items(): cl += [[-u,-v] for u,v in itertools.combinations(vs,2)]
with open(out,'w') as f:
    f.write(f"p cnf {len(cls)} {len(cl)}\n")
    for c in cl: f.write(" ".join(map(str,c))+" 0\n")
print(f"n={n} H={H} vars={len(cls)} clauses={len(cl)}")
