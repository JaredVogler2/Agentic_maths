"""Hindsight bounds over equal primary training optima. Binary proposals only."""
from collections import Counter,defaultdict
from fractions import Fraction as F
import csv,math,io

from .design import checked_flow,ideals,sorted_marginals,restore
from .empirical import read,designs,marginals,BUDGETS,K,D


def solve(prefix,budget,primary,secondary):
    """Maximize primary. Record range of secondary values and number tied.

    All subtrees include the current prefix unless empty. The initial call
    uses a virtual root that adds 1 to both normalized scores.
    """
    empty=(0,0,0,1)
    if len(prefix)<D:
        left,right=[solve(prefix+(x,),budget,primary,secondary) for x in (0,1)]
    else:
        left=right=[empty]
    out=[empty]
    for n in range(1,min(budget,len(left)+len(right)-1)+1):
        options=[]
        for u in range(min(n,len(left))):
            v=n-u-1
            if v>=len(right):
                continue
            z=left[u][0]+right[v][0]+primary(prefix)
            low=left[u][1]+right[v][1]+secondary(prefix)
            high=left[u][2]+right[v][2]+secondary(prefix)
            count=left[u][3]*right[v][3]
            options.append((z,low,high,count))
        best=max(t[0] for t in options)
        same=[t for t in options if t[0]==best]
        out.append((best,min(t[1] for t in same),max(t[2] for t in same),sum(t[3] for t in same)))
    return out


def bounds(folder):
    rows=defaultdict(dict)
    with (folder/'designs.csv').open(encoding='utf-8') as f:
        for r in csv.DictReader(f):
            rows[r['task'],r['training_half'],int(r['budget'])][r['method']]=r
    data=read(folder/'qwen_ranks.csv')
    counts=defaultdict(list)
    candidates={b:ideals(K,D,b) for b in BUDGETS}
    detail=io.StringIO()
    put=csv.writer(detail,lineterminator='\n').writerow
    names=('ordered_robust_n','secondary_n','product_n','joint_n',
           'robust_low','robust_high','secondary_low','secondary_high','product_low','product_high',
           'joint_low','joint_high','difference_low','difference_high','reported_delta')
    put(('task','fit','budget')+names)
    for task,fold,train,test in designs(data):
        n,m=len(train),len(test)
        p=marginals(train)
        q,order=sorted_marginals(p)
        held=Counter(z[:i] for z in test for i in range(D+1))
        emp=Counter(z[:i] for z in train for i in range(D+1))
        def score(v):
            return math.prod(p[d][j] for d,j in enumerate(v))*n**(D-len(v))
        prod=solve((),max(BUDGETS)+1,score,held.__getitem__)
        fit=solve((),max(BUDGETS)+1,emp.__getitem__,held.__getitem__)
        group='unseen' if fold=='unseen' else ('pooled' if task=='pooled' else 'within')
        for k in BUDGETS:
            table=rows[task,fold,k]
            robust=table['robust']
            best=F(robust['training_robust'])
            ties=[]
            for tree in candidates[k]:
                val=checked_flow(tree,q)
                assert val<=best
                if val==best:
                    z=restore(tree,order)
                    ties.append((F(sum(map(score,z)),n**D),F(sum(held[v] for v in z),m)))
            primary=[s for _,s in ties]
            high_score=max(z[0] for z in ties)
            assert high_score==F(robust['training_product'])
            secondary=[s for a,s in ties if a==high_score]
            assert F(robust['test_observed']) in secondary
            for cand,name in [(prod,'product'),(fit,'joint')]:
                x,low,high,count=cand[k+1]
                train_key='training_product' if name=='product' else 'training_observed'
                assert F(x,n**D if name=='product' else n)==F(table[name][train_key])+1
                assert F(low,m)<=F(table[name]['test_observed'])+1<=F(high,m)
            _,low,high,pc=prod[k+1]
            pl,ph=F(low,m)-1,F(high,m)-1
            _,low,high,jc=fit[k+1]
            jl,jh=F(low,m)-1,F(high,m)-1
            actual=F(robust['test_observed'])-F(table['product']['test_observed'])
            out=(len(primary),len(secondary),pc,jc,min(primary),max(primary),
                 min(secondary),max(secondary),pl,ph,jl,jh,min(primary)-ph,max(primary)-pl,actual)
            counts[group].append(out)
            put((task,fold,k)+out)
    text=["Distinct paths: "+" ".join(f"{t} {len(set(v))}" for t,v in data.items()),
          "First four columns after cases count nonunique optima. Other entries are means.",
          "group cases "+" ".join(names)]
    for key,x in counts.items():
        aggregates=[sum(v[i]>1 for v in x) for i in range(4)]
        aggregates.extend(sum(v[i] for v in x)/len(x) for i in range(4,len(names)))
        text.append(f"{key} {len(x)} "+" ".join(str(v) for v in aggregates))
    return detail.getvalue(),"\n".join(text)+"\n"
