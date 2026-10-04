#!/usr/bin/env python3
"""Write a topologically renumbered copy of an .alb instance (BBR code asserts i<j on every arc) and the map new->old."""
import sys, heapq
sys.path.insert(0, '../A1_checker_cpsat'); from alb import read_alb
n,c,t,prec=read_alb(sys.argv[1]); out=sys.argv[2]
succ={i:[] for i in range(1,n+1)}; indeg={i:0 for i in range(1,n+1)}
for a,b in prec: succ[a].append(b); indeg[b]+=1
h=[i for i in indeg if indeg[i]==0]; heapq.heapify(h); order=[]
while h:
    i=heapq.heappop(h); order.append(i)
    for j in succ[i]:
        indeg[j]-=1
        if indeg[j]==0: heapq.heappush(h,j)
assert len(order)==n
new={old:k+1 for k,old in enumerate(order)}
bad=sum(1 for a,b in prec if a>b)
with open(out,'w') as f:
    f.write(f"<number of tasks>\n{n}\n\n<cycle time>\n{c}\n\n<task times>\n")
    for k,old in enumerate(order): f.write(f"{k+1} {t[old-1]}\n")
    f.write("\n<precedence relations>\n")
    for a,b in sorted((new[a],new[b]) for a,b in prec): f.write(f"{a},{b}\n")
    f.write("\n<end>\n")
with open(out+'.map','w') as f:
    for k,old in enumerate(order): f.write(f"{k+1} {old}\n")
print(f"renumbered {n} tasks, {len(prec)} arcs; arcs with a>b in original: {bad}")
