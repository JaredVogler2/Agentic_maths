"""Optional search only. Exact witness verification in signature.py needs no solver."""
from fractions import Fraction as Q
from itertools import combinations
import json
import numpy as np
from scipy.linalg import qr
from scipy.optimize import linprog
from sympy import Matrix
from signature import (HERE,SHARED,panel,reduced,joint,allowed,verify,lower)


def linear(model, fixed=0, mode='ties'):
    h,cols=model
    pats=sorted(cols)
    C=np.asarray([cols[z] for z in pats],dtype=np.int64).T
    h=np.asarray(h,dtype=np.int64)
    B,g=C[fixed:],h[fixed:]
    bounds=[(min(allowed(z,mode)),max(allowed(z,mode))) for z in pats]
    n=len(g)
    left=np.block([[B,-np.eye(n)],[-B,-np.eye(n)]])
    eq=np.column_stack((C[:fixed],np.zeros((fixed,n)))) if fixed else None
    r=linprog(np.r_[np.zeros(len(cols)),np.ones(n)],A_ub=left,b_ub=np.r_[g,-g],
              A_eq=eq,b_eq=h[:fixed] if fixed else None,bounds=bounds+[(0,None)]*n)
    if not r.success:
        raise RuntimeError(r.message)
    p=np.r_[-r.eqlin.marginals,r.ineqlin.marginals[n:]-r.ineqlin.marginals[:n]]
    if fixed:
        p[:fixed]-=p[0]
    return C,h,bounds,r.x[:-n],p,r.fun


def exact_lift(C,h,free,approx):
    # Every nonbasic variable is integral in these witnesses.
    chosen=[i for i in range(len(approx)) if i not in free]
    out=[int(round(x)) for x in approx]
    if free:
        A=C[:,free]
        rhs=h-C[:,chosen]@np.asarray([out[i] for i in chosen],dtype=np.int64)
        rows=qr(A.T,pivoting=True,mode='economic')[2][:len(free)]
        assert np.linalg.matrix_rank(A[rows,:])==len(free)
        q=Matrix(A[rows,:]).to_DM()
        b=Matrix(rhs[rows]).to_DM()
        num,den=q.solve_den(b)
        vals=list(num.to_Matrix())
        for j,value in zip(free,vals,strict=True):
            out[j]=Q(int(value),int(den))
    return out


def solve(model,fixed=0,mode='ties'):
    C,h,bounds,x,p,cost=linear(model,fixed,mode)
    free_x=[i for i,(a,b) in enumerate(bounds) if a+1e-6<x[i]<b-1e-6]
    eq=np.abs(C@x-h)<1e-6
    exact=exact_lift(C[eq,:],h[eq],free_x,x)
    free_p=[i for i,v in enumerate(p) if ((0<i<fixed) or (i>=fixed and abs(v)<1-1e-6))]
    tight=np.abs(p@C)<1e-6
    print(mode,'fixed',fixed,'value',cost,'price unknowns',len(free_p),'rule unknowns',len(free_x),flush=True)
    price=exact_lift(C[:,tight].T,np.zeros(int(tight.sum()),dtype=np.int64),free_p,p)
    record=dict(rule=list(map(str,exact)),price=list(map(str,price)),
                distance=str(lower(list(map(Q,price)),*model,mode)))
    print(verify(record,model,fixed,mode),flush=True)
    return record


def find():
    a,b=panel('100k'),panel('140k')
    records={'six':[]}
    for subset in combinations(a[0],6):
        model=reduced(a,subset)
        p=linear(model)[4]
        for den in (1,2,4,8,16,32,64,128):
            grid=[Q(int(round(x*den)),den) for x in p]
            if lower(grid,*model)>55:
                records['six'].append(list(map(str,grid)))
                break
        else:
            raise ValueError(subset)
    x,y=reduced(a,SHARED),reduced(b,SHARED)
    records['unconstrained']=solve(joint([y]))
    records['calibrated']=solve(joint([x,y]),fixed=len(a[1]))
    records['combined']=solve(joint([x,y]))
    for tag,data in (('100k',a),('140k',b)):
        records['anonymous_'+tag]=solve(joint([reduced(data,SHARED,True)]))
    for mode in ('raw','direction','prescreen'):
        m=joint([reduced(panel('140k',mode),SHARED)])
        records[mode]=solve(m,mode=mode)
    return records


if __name__=='__main__':
    assert __debug__
    out=find()
    (HERE/'signature.json').write_text(json.dumps(out,sort_keys=True)+'\n')
