"""Test the separated-branch construction across the five base sizes.
Usage: python3 scripts/separated.py /path/to/insert. No randomization."""
from extend import shapes,skeleton
import subprocess,sys


def color(parent):
    m=(len(parent)+3)//5  # ceil((n-3)/5), len(parent)=n-2
    used=[set() for _ in parent]
    colors=[None]
    sizes=[0]*m
    for v,p in enumerate(parent[1:],1):
        c=min((x for x in range(m) if x not in used[p]),key=lambda x:(sizes[x],x))
        used[p].add(c);used[v].add(c)
        sizes[c]+=1
        colors.append(c)
    while max(sizes)-min(sizes)>=2:
        a=sizes.index(max(sizes)); b=sizes.index(min(sizes))
        adj=[[] for _ in parent]
        for v,c in enumerate(colors[1:],1):
            if c in (a,b):
                adj[v].append(parent[v]); adj[parent[v]].append(v)
        for x,links in enumerate(adj):
            if len(links)!=1: continue
            prev=-1; path=[]
            while True:
                nxt=[u for u in adj[x] if u!=prev]
                if not nxt: break
                path.append(max(x,nxt[0]))
                prev,x=x,nxt[0]
            if len(path)%2 and colors[path[0]]==a:
                for v in path:colors[v]=a+b-colors[v]
                sizes[a]-=1; sizes[b]+=1
                break
        else: raise AssertionError('no balancing path')
    assert max(sizes)<=5
    return colors


def line(parent,degree):
    colors=color(parent)
    marks=[set() for _ in parent]
    nums=[0]*4
    seq=[0x01010101]
    for v,c in enumerate(colors[1:],1):
        p=parent[v]
        for u in [v,p]:
            assert c not in marks[u]
            marks[u].add(c)
        nums[c]+=1
        seq.append((seq[p] & ~(255<<(8*c))) | 1<<(8*c+nums[c]))
    labels=[x for x,d in zip(seq,degree) for _ in range(3-d)]
    return str(len(labels))+" "+" ".join(map(str,labels))


for n in range(19,24):
    batch=[]; total=0
    for s in shapes(n):
        parent,degree=skeleton(s)
        total+=1
        if any(degree[v]==degree[p]==3 for v,p in enumerate(parent) if p>=0):
            continue
        batch.append(line(parent,degree))
    result=subprocess.run([sys.argv[1]],input="\n".join(batch)+"\n",text=True,
                          check=True,stdout=subprocess.PIPE)
    passed=sum(t.split()[0]=="1" for t in result.stdout.splitlines())
    assert len(batch)==passed
    print(n,"total",total,"separated",len(batch),"unique",passed)
