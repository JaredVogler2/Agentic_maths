"""Search for a common minimax tolerance on the two panels, with exact lifting.

The replay uses only signature.py. This optional reconstruction uses SciPy/SymPy.
"""
from fractions import Fraction as Q
import json
import numpy as np
from scipy.optimize import linprog
from signature import (SHARED, HERE, panel, reduced, joint, allowed, common_check)
from find_signature import exact_lift


def search():
    a,b=[reduced(panel(s),SHARED) for s in ('100k','140k')]
    split=len(a[0])
    h,cols=joint([a,b])
    sizes=[18158,18927]
    order=sorted(cols)
    C=np.array([cols[v] for v in order],dtype=np.int64).T
    h=np.array(h,dtype=np.int64)
    m,n=C.shape
    bounds=[(min(allowed(v,'ties')),max(allowed(v,'ties'))) for v in order]
    # The LP variable is the sum of absolute margin errors allowed on 100K.
    cover=np.zeros((2,m),dtype=np.int64)
    cover[0,:split]=1
    cover[1,split:]=1
    mat=np.block([[C,-np.eye(m),np.zeros((m,1))],
                  [-C,-np.eye(m),np.zeros((m,1))],
                  [np.zeros((2,n)),cover,-np.array(sizes)[:,None]/sizes[0]]])
    r=linprog(np.r_[np.zeros(n+m),1],A_ub=mat,b_ub=np.r_[h,-h,0,0],
              bounds=bounds+[(0,None)]*(m+1))
    if not r.success:
        raise RuntimeError(r.message)
    z=r.x[:n]
    marginals=r.ineqlin.marginals
    p=marginals[m:2*m]-marginals[:m]
    weights=-marginals[-2:]
    assert min(weights)>1e-6
    flexible=[i for i,(u,v) in enumerate(bounds) if u+1e-6<z[i]<v-1e-6]
    # Set the zero discrepancies to zero. The two panels reach the same
    # relative discrepancy, an additional linear equation on this face.
    err=C@z-h
    equal=np.abs(err)<1e-6
    signed=np.where(equal,0,np.sign(err)).astype(np.int64)
    joint_row=(np.array([sizes[1],-sizes[0]])@cover)*signed
    A=np.vstack([C[equal,:],joint_row@C])
    rhs=np.r_[h[equal],joint_row@h]
    zz=exact_lift(A,rhs,flexible,z)
    # A homogeneous price vector. Scale the first panel prices to unit norm.
    # Each active box price equals its panel's positive or negative magnitude.
    maxp=weights@cover
    free=np.abs(p)<maxp-1e-6
    width=int(sum(free))+2
    basis=np.zeros((m,width),dtype=np.int64)
    basis[free,:width-2]=np.eye(width-2)
    basis[~free,-2:]=cover[:,~free].T*np.sign(p[~free,None]).astype(np.int64)
    dual=C[:,flexible].T@basis
    approx=np.r_[p[free],weights]/weights[0]
    free_columns=list(range(width-2))+[width-1]
    params=exact_lift(dual,np.zeros(len(flexible),dtype=np.int64),free_columns,approx)
    price=[sum(int(a)*x for a,x in zip(row,params)) for row in basis]
    record={'rule':list(map(str,zz)),'price':list(map(str,price))}
    result=common_check(record,a,b)
    assert abs(float(Q(result['fraction']))*4*sizes[0]-r.fun)<1e-4
    print(result)
    return record


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    (HERE/'common.json').write_text(json.dumps(search(),sort_keys=True)+'\n')
