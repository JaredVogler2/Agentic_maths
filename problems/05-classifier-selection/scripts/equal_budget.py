"""Allocate exactly 336 observations of classifier panels. No labels used for allocation."""
import csv
import sys
from decimal import Decimal
from pathlib import Path
import numpy as np

names="InceptionTime H-InceptionTime LITETime ResNet Hydra MiniROCKET HC2".split()
def read(name):
    with (Path(sys.argv[1])/(name+"_accuracy.csv")).open() as f:
        r=csv.reader(f)
        assert next(r)[1:]==list(map(str,range(30)))
        return {k:list(map(Decimal,v)) for k,*v in r}

db=[read(n) for n in names]
tasks=sorted(set.intersection(*(set(d) for d in db)))
scale=10**max(-x.as_tuple().exponent for d in db for k in tasks for x in d[k])
A=np.array([[[int(x*scale) for x in d[k]] for d in db] for k in tasks],dtype=object)
assert A.shape==(112,7,30)
def assess(ids):
    # The first five columns are reserved for allocation and selection.
    # The rest are held out even for tasks that stop early.
    S=A[:,:,ids[:5]].cumsum(axis=2)
    test=(A[:,:,ids[5:]].sum(axis=2).astype(float)/scale)/(len(ids)-5)
    top=S==S.max(axis=1,keepdims=True)
    risk=100*(test.max(axis=1)[:,None]-(test[:,:,None]*top).sum(axis=1)/top.sum(axis=1))
    values=[risk[:,2].mean()]
    for t in [1,2]:
        score=np.sort(S[:,:,t-1],axis=1)
        gap=score[:,-1]-score[:,-2]
        mid=sorted(gap)[55]
        prob=(gap<mid).astype(float)
        prob[gap==mid]=(56-prob.sum())/(gap==mid).sum()
        assert abs(prob.sum()-56)<1e-9 and abs((t+(6-2*t)*prob).sum()-336)<1e-9
        early,late=risk[:,t-1],risk[:,5-t]
        values.extend([np.mean((early+late)/2), np.mean(early+prob*(late-early))])
        # The same expectation by summing full and partial boundary groups.
        delta=late-early
        extra=delta[gap<mid].sum()+(56-sum(gap<mid))*delta[gap==mid].mean()
        assert abs((early.sum()+extra)/112-values[-1])<1e-11
    return values

out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow(['order','rule','runs','mean_loss_pp','mean_minus_fixed3_pp','wins_vs_fixed3','p05_diff','p95_diff'])
for key,indices in [('all',np.arange(30)),('without_default',np.arange(1,30))]:
    rng=np.random.default_rng(730411)
    runs=np.array([assess(rng.permutation(indices)) for _ in range(500)])
    for j,name in enumerate(('fixed3','random1to5','gap1to5','random2to4','gap2to4')):
        diff=runs[:,j]-runs[:,0]
        out.writerow([key,name,len(diff),'%.7f'%runs[:,j].mean(),'%.7f'%diff.mean(),
                      int((diff < -1e-12).sum()),*['%.7f'%v for v in np.percentile(diff,[5,95])]])
