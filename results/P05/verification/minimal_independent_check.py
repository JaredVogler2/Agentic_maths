import json,sys
fams={}
bad=0
for line in open('results/P05/verification/H351_manifest.sha256'):
    p=line.split()[1]; d=json.load(open(p)); n=d['n']; f=d['family']
    cov=[0]*(n+1); mods=[]
    for r,m in d['classes']:
        mods.append(m)
        hits=[x for x in range(1,n+1) if (x-r)%m==0]
        if len(hits)<2: bad+=1;print('hits',p)
        for x in hits: cov[x]+=1
    ok=all(c==1 for c in cov[1:]) and len(set(mods))==len(mods) and min(mods)>=2
    ok&= {'P':min(mods)>=3,'N3':all(m%3 for m in mods),'M3':all(m%3==0 for m in mods)}[f]
    if not ok: bad+=1;print('bad',p)
    fams.setdefault(f,[]).append(n)
for f,v in fams.items(): print(f,len(v),min(v),max(v),sorted(v)==list(range(min(v),max(v)+1)))
assert {f:sorted(v) for f,v in fams.items()}=={'N3':list(range(41,82)),'M3':list(range(109,327)),'P':list(range(17,109))}
# recursion closure
N3=set(fams['N3']);M3=set(fams['M3'])
for a in range(82,5000): 
    assert a//2 in N3; N3.add(a)
for n in range(327,5000):
    L=[len(range(r,n+1,3)) for r in (1,2,3)]
    # need some assignment: one singleton (>=2), one N3, one M3
    import itertools
    assert any(L[i]>=2 and L[j] in N3 and L[k] in M3 for i,j,k in itertools.permutations(range(3))), n
    M3.add(n)
print('bad',bad,'closure ok')
sys.exit(1 if bad else 0)
