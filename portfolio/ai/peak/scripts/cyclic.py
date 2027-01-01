"""Independent checks of peak charges and omission allowances."""
import csv, sys, json
from collections import defaultdict,Counter
from pathlib import Path
from statistics import median
from math import ceil
from itertools import combinations, product
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from scripts.allowance import exact as original
from scripts.model import Job,repair
from scripts.finite import clipped,one_drop_example


def residues(group,C,B):
    """Compute every single omission using one cyclic order of page offsets."""
    m=len(group)
    rank=sorted(range(m),key=lambda j:(-group[j][0])%B)
    ans=[C*B]*(m+1)
    for t in sorted({d for _,d in group}):
        pivot=next((z for z,j in enumerate(rank) if (-group[j][0])%B>=t%B),m)
        indices=[i for i in rank[pivot:]+rank[:pivot] if group[i][1]>=t]
        n=len(indices)
        charges=[(group[i][0]+t+B-1)//B for i in indices]
        slack=C-sum(charges)
        assert slack>=0
        rg=[(-group[i][0]-t)%B for i in indices]
        assert all(a<=b for a,b in zip(rg,rg[1:]))
        base=B*(slack//n)+rg[slack%n]
        for i in range(m+1):
            if i==m or group[i][1]<t:
                ans[i]=min(ans[i],base)
        if n>1:
            for pos,(i,charge) in enumerate(zip(indices,charges)):
                k,r=divmod(slack+charge,n-1)
                j= r+(r>=pos)
                ans[i]=min(ans[i],B*k+rg[j])
    return ans[-1],ans[:-1]


def charge(a,B,prev,one):
    # Sweep active memberships at last possible ticks before a change.
    p,d=zip(*a)
    u=tuple(x+(1 if one else x) for x in d)
    order=sorted(range(len(p)),key=lambda i:p[i],reverse=True)
    scores=[0,0,0,0,0]
    for t in sorted(set(u+d)):
        n=0
        ret=[]
        cap=[]
        for j in order:
            if t>u[j]:continue
            w=(p[j]+t+B-1-prev)//B
            if len(cap)<4:cap.append(w)
            if t<=d[j]:n+=w
            elif len(ret)<4:ret.append(w)
        v=(n,n+sum(ret[:1]),n+sum(ret),sum(cap[:1]),sum(cap))
        scores=[max(s,b) for s,b in zip(scores,v)]
    return scores


def src(name):
    with (root/'evidence'/name).open() as inp:
        yield from csv.DictReader(inp)


def replay():
    data=defaultdict(list)
    for x in src("azure_lengths.csv"):
        data[x["trace"]].append((int(x['prompt']),int(x['generated'])))
    for p in (root/'evidence/freeinference').glob("*.csv"):
        data[p.stem]=[(int(x['prompt']),int(x['generated']))
                      for x in src("freeinference/"+p.name)]
    expected={}
    for srcname in ["current_cases.csv","trace_cases.csv"]:
        for x in src(srcname):
            name=x.get('trace',x.get('label'))
            key=(name,int(x['first_zero_based']),int(x.get('B',16)),int(x['Gamma']),x['cap_rule'])
            assert key not in expected
            expected[key]=tuple(int(x[k]) for k in ("nominal_pages","robust_pages","tail_pages"))
    paired=defaultdict(Counter)
    labels=Counter()
    allowances=defaultdict(list)
    for name,seq in data.items():
        azure=name in ('code','conv')
        for k in range(0,len(seq)-31,32):
            g=seq[k:k+32]
            for B,rule in product(([1,16,64] if azure else [16]),('+1','2d')):
                old=charge(g,B,0,rule=='+1')
                new=charge(g,B,1,rule=='+1') if B==16 else None
                for gamma,v in ((1,1),(4,2)):
                    key=(name,k,B,gamma,rule)
                    assert (old[0],old[v],old[v+2])==expected.pop(key)
                    labels["all_rows"]+=1
                    if new:
                        labels["paired_rows"]+=1
                        table=paired[(name if azure else 'free',gamma,rule)]
                        table["n"]+=1
                        table["current"]+=old[v]>old[0]
                        table["previous"]+=new[v]>new[0]
                        table["current_only"]+=old[v]>old[0] and new[v]<=new[0]
                        table["previous_only"]+=new[v]>new[0] and old[v]<=old[0]
                        table["headroom"]+=old[v]*100>101*old[0]
                        table["previous_headroom"]+=new[v]*100>101*new[0]
                        if rule=='+1':
                            assert max(old[v]-old[0],new[v]-new[0])<=len(g)
                if not azure and rule=='+1':
                    C=old[0]
                    zero,vals=residues(g,C,B)
                    assert (zero,vals)==original(g,C,B)
                    a=max(range(32),key=lambda i:g[i][0])
                    b=max(range(32),key=lambda i:g[i][1])
                    for key,val in [('best',max(vals)),('largest',vals[a]),('latest',vals[b]),('none',zero)]:
                        allowances[key].append(val)
                    labels["largest"]+=vals[a]==max(vals)
                    labels["latest"]+=vals[b]==max(vals)
                    labels["neither"]+=max(vals[a],vals[b])<max(vals)
                    labels["allowance_checks"]+=33
    assert not expected
    assert (labels['largest'],labels['latest'],labels['neither'])==(5883,289,63)
    out={k:[min(a),median(a),max(a)] for k,a in allowances.items()}
    return dict(counts=labels,allowance=out,charges={'/'.join(map(str,k)):v for k,v in paired.items()})


def small_control():
    tests=0
    for block,m,gamma,p0,delta in product((1,2,4,9),range(1,12),(1,2,3,7),(1,2,3,17),range(1,6)):
        jobs,cap,loss=one_drop_example(m,block,gamma,p0,delta)
        def fits(rest):
            for t in range(1,max((j.u for j in rest),default=0)+1):
                nom=sum((j.p+t+block-1)//block for j in rest if t<=j.d)
                ext=sorted((j.p+t+block-1)//block for j in rest if j.d<t<=j.u)
                if nom+sum(ext[-gamma:])>cap:return False
            return True
        a=(p0+block)//block;r=(delta+block-1)//block
        assert loss==(0 if gamma>=m else 1 if gamma==m-1 or a>=(m-1)*r else 2)
        assert all(j.p>=p0 and j.u-j.d<=delta for j in jobs)
        if loss:
            assert not any(fits(z) for z in combinations(jobs,m-loss+1))
        assert any(fits(z) for z in combinations(jobs,m-loss))
        tests+=1
    return tests


if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions.')
    data=dict(drop=small_control(),audit=replay())
    print(json.dumps(data,indent=2,sort_keys=True))
