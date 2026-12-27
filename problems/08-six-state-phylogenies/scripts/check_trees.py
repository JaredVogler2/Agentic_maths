"""Use a local copy of r6_n21.jsonl.gz and a compiled insert.cpp."""
from collections import Counter
import gzip, json, subprocess, sys


def make(row):
    # Rebuild the internal tree from the union of its cuts. Missing incident
    # edges are pendant leaves. Their names are immaterial for uniqueness.
    assert row["n"]==21 and row["r"]==6 and row["m"]==len(row["blocks"])==4
    adj={i:[] for i in range(21,40)}
    for color,block in enumerate(row["blocks"]):
        assert 1<=len(block)<=5
        for u,v in block:
            adj[u].append((v,color))
            adj[v].append((u,color))
    assert sum(map(len,adj.values()))==36
    assert all(len(t)<=3 and len(set(c for v,c in t))==len(t) for t in adj.values())
    # Proper edge coloring ensures each cut endpoint lies in the span of
    # leaves of its own state (both other directions reach leaves).
    seen=set()
    counts=[0]*4
    labels=[]
    def dfs(u,parent,x):
        assert u not in seen
        seen.add(u)
        labels.extend([x]*(3-len(adj[u])))
        for v,c in adj[u]:
            if v!=parent:
                counts[c]+=1
                dfs(v,u,(x & ~(255<<(8*c))) | 1<<(8*c+counts[c]))
    dfs(21,None,0x01010101)
    assert len(seen)==19 and len(labels)==21
    def enc(u,p):
        items=["()"]*(3-len(adj[u]))+[enc(v,u) for v,c in adj[u] if v!=p]
        return "("+''.join(sorted(items))+")"
    core=set(adj)
    while len(core)>2:
        core-={u for u in core if sum(v in core for v,c in adj[u])==1}
    canon="|".join(sorted(enc(u,next(iter(core-{u}),None)) for u in core))
    assert canon==row['canon']
    return labels


def main():
    seq=[]; seen=set()
    with gzip.open(sys.argv[1]) as f:
        for i,row in enumerate(map(json.loads,f)):
            assert row["shape"]==i and row["canon"] not in seen
            seen.add(row["canon"])
            x=make(row)
            seq.append("21 "+" ".join(map(str,x)))
            if i%100==0:
                seq.append("21 "+" ".join(str(t>>8) for t in x))
    assert len(seen)==23846
    results=subprocess.run([sys.argv[2]],input="\n".join(seq)+"\n",text=True,stdout=subprocess.PIPE,check=True)
    counts=Counter()
    for line,s in zip(results.stdout.splitlines(),seq,strict=True):
        n,visits=map(int,line.split())
        control=int(s.split()[1])<2**24
        counts["drop_one" if control else "full",n]+=1
    print(sorted(counts.items()))
    assert counts[("full",1)]==23846 and counts[("drop_one",2)]==239


if __name__=="__main__": main()
