"""Retrospective work versus excess loss on tsml-eval. See README for limits.
The simulation never reads the held-out family's evaluation columns when
choosing its threshold. This is not a substitute for nested retraining."""
from pathlib import Path
import csv,sys
from decimal import Decimal
import numpy as np

names="InceptionTime H-InceptionTime LITETime ResNet Hydra MiniROCKET HC2".split()
def read(m):
    with (Path(sys.argv[1])/(m+"_accuracy.csv")).open() as f:
        rows=csv.reader(f)
        assert next(rows)[1:]==list(map(str,range(30)))
        return {s:list(map(Decimal,x)) for s,*x in rows}
db=list(map(read,names))
tasks=sorted(set.intersection(*(set(d) for d in db)))
# Scale all printed decimals to common units so near-ties are not ties.
places=max(-x.as_tuple().exponent for d in db for s in tasks for x in d[s])
scale=10**places
raw=np.array([[[int(x*scale) for x in d[s]] for d in db] for s in tasks],dtype=object)
y=raw.astype(float)/scale
assert y.shape==(112,7,30) and np.isfinite(y).all()
# Group related versions by visible names, with phalanx tasks pooled.
def family(s):
    if "Phalan" in s:return "Phalanx"
    for key in "Cricket ECG EOG Face Ford Freezer GunPoint InsectEPG Lightning MixedShapes NonInvasiveFetalECG Pig Semg SonyAIBORobotSurface ToeSegmentation TwoPatterns UWaveGestureLibrary Worms".split():
        if s.startswith(key):return key
    return s
groups=np.array([family(s) for s in tasks])
print("datasets",len(tasks),"name groups",len(set(groups)))
thresholds=np.array([0,.001,.0025,.005,.01,.02,.03,.05,.1,1])
def evaluate(order):
    # All rules see the same final 20 columns only at evaluation time.
    train=raw[:,:,order[:10]].cumsum(axis=2)
    valid=y[:,:,order[10:]].mean(axis=2)
    winners=train==train.max(axis=1,keepdims=True)
    losses=100*(valid.max(axis=1,keepdims=True)-
                (valid[:,:,None]*winners).sum(axis=1)/winners.sum(axis=1))
    gap=np.diff(np.sort(train,axis=1)[:,-2:,:],axis=1)[:,0,:].astype(float)/(scale*np.arange(1,11))
    reached=gap[:,:,None]>=thresholds-1e-12
    reached[:,-1,:]=True
    steps=reached.argmax(axis=1)
    costs=steps+1
    risk=np.take_along_axis(losses,steps,axis=1)
    chosen=np.zeros(len(tasks),dtype=int)
    for label in np.unique(groups):
        # Require mean cost <=3 on all other groups. Pick the smallest
        # empirical loss, breaking ties toward earlier stopping.
        ok=groups!=label
        best=np.argmin(np.where(costs[ok].mean(axis=0)<=3,risk[ok].mean(axis=0),np.inf))
        chosen[~ok]=best
    idx=np.arange(len(tasks)),chosen
    return np.array([losses[:,0],losses[:,2],losses[:,9],risk[idx],costs[idx]])
def report(title,stats):
    f=stats.mean(axis=-1)
    print(title,"mean pp fixed1 fixed3 fixed10 adaptive, mean columns",np.round(f.mean(axis=0),5))
    delta=f[:,3]-f[:,1]
    print("adaptive minus fixed3, pp, median and 5/95 percentiles",np.round(np.percentile(delta,[50,5,95]),5))
    print("runs beating fixed3",sum(delta<0),"of",len(delta),"runs over budget",sum(f[:,4]>3+1e-10))
report("original",evaluate(np.arange(30))[None,:,:])
rng=np.random.default_rng(6527)
report("reordered",np.array([evaluate(rng.permutation(30)) for _ in range(100)]))
report("resamples only (exclude default, evaluate 19)",np.array([evaluate(rng.permutation(np.arange(1,30))) for _ in range(100)]))
