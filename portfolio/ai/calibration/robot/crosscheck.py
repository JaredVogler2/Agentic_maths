"""Separate LP calculation with one variable per attempt. Optional SciPy."""
from pathlib import Path
from collections import defaultdict
import csv
from fractions import Fraction as F
import numpy as np
from scipy.sparse import coo_matrix
from scipy.optimize import linprog


def expanded():
    raw=[]
    with Path(__file__).with_name('pairs.csv').open() as f:
        for r in csv.DictReader(f):
            for i in range(int(r['attempts'])):
                raw.append((r['task'],int(r['run']),int(r['a']),F(r['p_a']),int(r['b']),
                            F(r['p_b']),int(i<int(r['failures']))))
    return raw


def equalities(raw,level):
    ids={}
    ii=[]
    jj=[]
    for i,(t,r,a,pa,b,pb,h) in enumerate(raw):
        for j,(v,p) in enumerate(((a,pa),(b,pb))):
            g=(j,v,t,p,r)[:level+2]
            ii.append(ids.setdefault(g,len(ids)))
            jj.append(i)
    matrix=coo_matrix((np.ones(len(ii)),(ii,jj))).tocsr()
    return matrix,matrix@np.array([s[-1] for s in raw])


def ties(raw,by):
    w=np.zeros(len(raw))
    scores=sorted(s[by] for s in raw if s[2])
    limit=scores[38]
    for j,r in enumerate(raw):
        if r[2]:
            lo,hi=sum(v<r[by] for v in scores),sum(v<=r[by] for v in scores)
            w[j]=np.clip((39-lo)/(hi-lo),0.,1.)
    assert abs(w.sum()-39)<1e-7
    return w


if __name__=='__main__':
    raw=expanded()
    assert len(raw)==1472
    y=np.array([r[-1] for r in raw])
    ab=np.array([r[2]*r[4] for r in raw])
    wa=ties(raw,3)
    wb=ties(raw,5)
    scores=[ab,wa,wb,wb-wa]
    goals=[[2,10,39],[9,10,20],[10,10,11],[10,10,10]]
    other=[[671/29]*3,[11.5,11.75,12],[-675/58,-1321/116,-323/29]]
    for level in range(4):
        M,b=equalities(raw,level)
        for w,goal in zip(scores if level==2 else [ab],
                          [goals[level]]+(other if level==2 else []),strict=True):
            low_obs_high=[]
            for z in (1,0,-1):
                if not z:
                    x=y
                else:
                    opt=linprog(z*w,A_eq=M,b_eq=b,bounds=(0,1),method='highs-ds')
                    assert opt.success and np.abs(opt.x-opt.x.round()).max()<1e-7
                    x=opt.x.round()
                assert (M@x==b).all()
                low_obs_high.append(w@x)
            assert np.max(np.abs(np.array(low_obs_high)-np.array(goal)))<1e-7
            print(level,M.shape,low_obs_high)
    print('PASS 14 expanded endpoints and seven observed objectives.')
