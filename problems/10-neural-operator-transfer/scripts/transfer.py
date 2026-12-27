"""Retrospective model choice. Input is the pinned RealPDEBench leaderboard JSON.
All outcomes are real-test scores. Never treat a training label as a test domain."""
from collections import defaultdict
import json,sys
from statistics import mean
from itertools import combinations

data=json.load(open(sys.argv[1]))["records"]
s="simulated_training"; t="real_finetuning"
D=defaultdict(dict)
for r in data:
    d,m,p=r['dataset'],r['model'],r['paradigm']
    assert (m,p) not in D[d]
    D[d][m,p]=r
metrics=['rmse','mae','rel_l2','r2','frmse','fe']
models=sorted(set.intersection(*[{m for m,p in rows if p==s and rows[m,t]["rmse"] is not None
                                 and all(rows[m,s][k] is not None for k in metrics)} for rows in D.values()]))
print("Rows",len(data),"common panel",models)
def score(d,m,p=t,k='rmse'):
    return D[d][m,p][k]*(-1 if k=='r2' else 1)
def gap(d,m,p=t):
    return 100*(score(d,m,p)/min(score(d,j,p) for j in models)-1)
def choose(d,k):
    return min(models,key=lambda m:score(d,m,s,k))
def source_rule(train,p):
    return min(models,key=lambda m:mean(gap(d,m,p) for d in train))
assert len(D)==5 and len(models)>=3
for p in [s,t]:
    print(p,"from other systems only")
    losses=[]
    for test in D:
        train=[d for d in D if d!=test]
        m=source_rule(train,p)
        best=min(models,key=lambda j:score(test,j,p))
        loss=gap(test,m,p)
        print(test,m,score(test,m,p),best,score(test,best,p),round(loss,3))
        losses.append(loss)
    print("mean relative excess %",round(mean(losses),3))
print("Diagnostic only: real-test scores before vs after fine-tuning")
for d in D:
    train=[j for j in D if j!=d]
    k=min(metrics,key=lambda k:mean(gap(j,choose(j,k)) for j in train))
    a,b=choose(d,k),choose(d,'rmse')
    flips=sum((score(d,i,s)-score(d,j,s))*(score(d,i)-score(d,j))<0 for i,j in combinations(models,2))
    ties=sum((score(d,i,s)-score(d,j,s))*(score(d,i)-score(d,j))==0 for i,j in combinations(models,2))
    print(d,"flips",flips,"ties",ties,"learned metric",k,a,round(gap(d,a),3),"rmse",b,round(gap(d,b),3))
