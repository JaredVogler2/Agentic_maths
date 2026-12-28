"""Disjoint model selection and evaluation. Use glass_folds.py output on stdin."""
import csv
import sys
from collections import Counter, defaultdict
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.neural_network import MLPClassifier
from threadpoolctl import threadpool_limits
from glass import elements, read
from glass_baseline import fractions
from glass_models import grouped_split

def data():
    base = {r['system']:int(r['fold']) for r in csv.DictReader(sys.stdin)}
    rows = [(fractions(f), y, '-'.join(sorted(elements(f))))
            for j in range(5)
            for f,(y,_) in read(f'data/matbench_cv/glass/test{j}.csv').items()
            if len(elements(f)) > 1]
    names = sorted({e for x,_,_ in rows for e in x})
    X = np.array([[x.get(e,0) for e in names] for x,_,_ in rows])
    y = np.array([t for _,t,_ in rows])
    labels = defaultdict(Counter)
    for _,t,g in rows:
        labels[g][t] += 1
    g,idx = np.unique([g for _,_,g in rows],return_inverse=True)
    assert len(g)==393 and len(X)==5675 and labels.keys()==base.keys()
    splits = [base]+[grouped_split(labels,s) for s in [171,372]]
    return X,y,idx,[np.array([sp[g[i]] for i in idx]) for sp in splits]

def probabilities(X,y,train,test,model):
    if model=='ET':
        fit=ExtraTreesClassifier(n_estimators=100,n_jobs=1,random_state=23)
        fit.fit(X[train],y[train])
    else:
        fit=MLPClassifier(hidden_layer_sizes=(64,32),random_state=23)
        for _ in range(40):
            fit.partial_fit(X[train],y[train],classes=[0,1])
    return fit.predict_proba(X[test])[:,1]

def weights(y,g,style):
    # Average over classes, then over rows or represented systems within class.
    w=np.zeros(len(g))
    for c in (0,1):
        mask=y==c
        freq=np.bincount(g[mask])
        w[mask]=1 if style=='row' else 1/freq[g[mask]]
        w[mask]/=2*w[mask].sum()
    assert abs(w.sum()-1)<1e-10
    return w

def run():
    X,y,g,splits=data()
    thresholds=np.arange(5,96)/100
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['split','model','tuning','thresholds','row_BA','system_BA','negative_systems','positive_systems'])
    for j,fold in enumerate(splits):
        for i in range(5):
            assert not set(g[fold==i]) & set(g[fold!=i])
        for model in ('ET','MLP'):
            pred=np.full(len(y),np.nan)
            chosen={'fixed':[], 'row':[], 'system':[]}
            inner={}
            for i in range(5):
                outer=fold==i
                pred[outer]=probabilities(X,y,~outer,outer,model)
                val=np.full(len(y),np.nan)
                for k in range(5):
                    if i==k: continue
                    pair=tuple(sorted([i,k]))
                    if pair not in inner:
                        held=outer|(fold==k)
                        testpred=np.full(len(y),np.nan)
                        testpred[held]=probabilities(X,y,~held,held,model)
                        inner[pair]=testpred
                    val[fold==k]=inner[pair][fold==k]
                assert np.isfinite(val[~outer]).all()
                correct=((val[~outer,None]>thresholds)==y[~outer,None]).astype(float)
                chosen['fixed'].append(.5)
                for style in ('row','system'):
                    scores=weights(y[~outer],g[~outer],style)@correct
                    best=np.flatnonzero(scores>=scores.max()-1e-12)
                    chosen[style].append(thresholds[min(best,key=lambda n:(abs(n-45),n))])
            assert np.isfinite(pred).all()
            for mode,levels in chosen.items():
                good=(pred>np.array(levels)[fold])==y
                scores=[weights(y,g,s)@good for s in ('row','system')]
                alt=np.mean([np.mean([good[(y==c)&(g==i)].mean()
                                    for i in np.unique(g[y==c])]) for c in [0,1]])
                assert abs(scores[1]-alt)<1e-12
                out.writerow([j,model,mode,' '.join('%.2f'%v for v in levels),
                              *['%.8f'%v for v in scores],*[len(set(g[y==c])) for c in (0,1)]])
            sys.stdout.flush()

if __name__=='__main__':
    with threadpool_limits(limits=1):
        run()
