"""Generate a deterministic list of positive certificates. Redirect stdout to the run log.
A dot denotes a leaf. Each digit colors an internal edge in preorder (root at the
first internal vertex of the centroid representation). Witness files are regenerated
locally, with chunk digests in the log to verify the ordering and colors.
"""
from collections import Counter
from functools import cache
from itertools import combinations_with_replacement
from pathlib import Path
from hashlib import sha256
import subprocess,sys,random


@cache
def rooted(n):
    if n==1: return ('.',)
    return tuple('('+x+y+')' for k in range(1,n//2+1) for x in rooted(k)
                 for y in rooted(n-k) if k*2<n or x<=y)


def shapes(n):
    # Unordered triples of rooted branches at the unique strict leaf centroid,
    # plus unordered pairs joined across the unique equal-weight edge.
    for a,b,c in combinations_with_replacement(range(1,(n+1)//2),3):
        if a+b+c!=n: continue
        for x in rooted(a):
            for y in rooted(b):
                if a==b and x>y: continue
                for z in rooted(c):
                    if b==c and y>z: continue
                    yield '('+x+y+z+')'
    if n%2==0:
        for x,y in combinations_with_replacement(rooted(n//2),2):
            yield x+'|'+y


def skeleton(s):
    stack=[]; parent=[]; degree=[]
    for ch in s:
        if ch=='(':
            p=stack[-1] if stack else (0 if parent else -1)
            if p>=0: degree[p]+=1
            stack.append(len(parent)); parent.append(p); degree.append(int(p>=0))
        elif ch==')':stack.pop()
    assert not stack and set(degree)<={1,2,3}
    return parent,degree


def propose(parent,deg,rng):
    # Greedy first fit with random tie breaks. Restart if a quota conflicts.
    for _ in range(5000):
        occupied=[0]*len(parent); used=[0]*4; colors=[]
        seq=[0x01010101]
        for v,p in enumerate(parent[1:],1):
            allowed=[c for c in range(4) if not (occupied[p]>>c)&1 and used[c]<5]
            if not allowed: break
            best=min(used[c] for c in allowed)
            c=rng.choice([c for c in allowed if used[c]==best])
            occupied[p]|=1<<c; occupied[v]=1<<c; used[c]+=1
            colors.append(str(c))
            seq.append((seq[p] & ~(255<<(8*c))) | 1<<(8*c+used[c]))
        else:
            return ''.join(colors),[x for x,d in zip(seq,deg) for _ in range(3-d)]
    raise RuntimeError("greedy restart limit")


def run(n,solver,outdir):
    items=list(shapes(n))
    assert len(set(items))==len(items)=={22:52233,23:114796}[n]
    tries=Counter(); bins=Counter()
    with (Path(outdir)/f"witness{n}.txt").open('wb') as out:
        for start in range(0,len(items),5000):
            chunk=items[start:start+5000]
            trees=[skeleton(s) for s in chunk]
            bins.update(deg.count(1) for par,deg in trees)
            rng=random.Random(n*1000000+start)
            good={}; todo=list(range(len(chunk)))
            for k in range(1,101):
                batch=[propose(*trees[j],rng) for j in todo]
                inputs=''.join(f"{n} "+' '.join(map(str,x))+'\n' for _,x in batch)
                z=subprocess.run([solver],text=True,input=inputs,stdout=subprocess.PIPE,check=True)
                for j,line,(color,x) in zip(todo,z.stdout.splitlines(),batch,strict=True):
                    assert len(x)==n and len(color)==n-3 and line.split()[0] in ('1','2')
                    if line.split()[0]=='1':
                        good[j]=color
                        tries[k]+=1
                todo=[j for j in todo if j not in good]
                if not todo: break
            assert not todo, todo[:5]
            data=''.join(f'{s} {good[j]}\n' for j,s in enumerate(chunk)).encode()
            out.write(data)
            print(n,start,len(chunk),sha256(data).hexdigest(),flush=True)
    print(n,"success by trial",sorted(tries.items()),"cherries",sorted(bins.items()),flush=True)


if __name__=='__main__':
    for n in (22,23): run(n,sys.argv[1],sys.argv[2])
