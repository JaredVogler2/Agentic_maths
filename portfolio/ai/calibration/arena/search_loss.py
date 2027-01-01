"""Alternative optimization using only released pair frontiers and sparse SciPy."""
from flow import BASE, Graph
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import coo_matrix
import numpy as np
import json


def model(size,group,sign):
    raw=json.loads((BASE/f'arena_{size}_{group}_frontier.json').read_bytes())
    k=Graph(size).m
    ii,jj,vv,yielded,cost=[],[],[],[],[]
    for j,(u,v,h,_,rows) in enumerate(raw):
        for r,a,b in rows:
            ii.extend([u,v,k+j])
            jj.extend([len(cost)]*3)
            vv.extend([r-h,h-r,1])
            yielded.append((j,r))
            cost.append(a if sign==1 else -b)
    target=np.r_[np.zeros(k),np.ones(len(raw))]
    mat=coo_matrix((vv,(ii,jj)),shape=(len(target),len(cost))).tocsc()
    opt=milp(cost,integrality=1,bounds=Bounds(0,1),constraints=LinearConstraint(mat,target,target),
             options={'mip_rel_gap':0})
    if not opt.success:
        raise RuntimeError(opt.message)
    x=np.rint(opt.x).astype(int)
    assert np.all(mat@x==target)
    picked=[r for (_,r),t in zip(yielded,x) if t]
    assert len(picked)==len(raw)
    return int(sign*(x@cost)),picked


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    for size in ('100k','140k'):
        for group in ('small','all'):
            for s in (1,-1):
                val,_=model(size,group,s)
                print(size,group,'minimum' if s==1 else 'maximum',val,flush=True)
