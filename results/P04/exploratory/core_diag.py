import sys, json
n=int(sys.argv[1]); core=json.loads(sys.argv[2])
P=set(x for x in range(1,n+1) if any(x%m==r for m,r in core))
used={m for m,_ in core}
cands=[]
for m in range(2,n):
    if m in used: continue
    for a in range(1,m+1):
        S=list(range(a,n+1,m))
        if len(S)>=3 and not (set(S)&P): cands.append((m,a,len(S)))
Q=[x for x in range(1,n+1) if x not in P]
cnt={x:0 for x in Q}
for m,a,k in cands:
    for x in range(a,n+1,m): cnt[x]+=1
zero=[x for x in Q if cnt[x]==0]
print("n",n,"|Q|",len(Q),"cands",len(cands),"uncoverable",zero[:40])
from collections import Counter
print("hits dist",Counter(k for _,_,k in cands))
