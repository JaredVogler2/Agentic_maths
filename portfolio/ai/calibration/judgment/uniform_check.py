"""Optional check using independent flow and full assignment optimization.

Requires NumPy and SciPy. Use python3 -B judgment/uniform_check.py
or supply the evidence path as the first argument.
"""
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow
from uniform import construct, read, value


def maxflow(need, reserve, cap):
    """Source to labels to cases to sink. Return all routed label counts."""
    n,m=len(reserve),len(need)
    assert cap.shape==(n,m) and min(need)>=0 and min(reserve)>=0
    assert sum(need)==sum(reserve)
    rows,cols=np.nonzero(cap)
    src,sink=m+n,m+n+1
    vector=np.r_[need,reserve,cap[rows,cols]]
    # The first two banks of edges have one entry per label and per case.
    a=np.r_[[src]*m,np.arange(m,m+n),cols]
    b=np.r_[np.arange(m),[sink]*n,m+rows]
    mat=csr_matrix((vector,(a,b)),shape=(m+n+2,m+n+2))
    z=maximum_flow(mat,src,sink)
    use=z.flow[:m,m:m+n].toarray().T
    assert (use>=0).all() and (use<=cap).all()
    assert z.flow_value==sum(need)
    return use


def run(directory):
    demand,masks=read(directory)
    offer=((np.array(masks)[:,None]>>np.arange(8))&1).astype('int64')
    target=np.repeat(np.arange(8),demand)
    tested=list(range(1,168))+[174,199,210,230,555,1305,4500]
    for k in tested:
        p,G=construct(demand,masks,k)
        fixed=np.zeros_like(offer)
        fixed[:,3]=p
        fixed[list(G),1]=1
        need=k*np.array(demand)-fixed.sum(axis=0)
        rest=k-fixed.sum(axis=1)
        aggregate=fixed+maxflow(need,rest,k*offer)
        assert (aggregate.sum(axis=1)==k).all()
        assert (aggregate.sum(axis=0)==k*np.array(demand)).all()
        assert (aggregate<=k*offer).all()
        # Find the worst full human assignment. No threshold or
        # distinguished secondary label enters this minimization.
        mat=aggregate[:,target]
        a,b=linear_sum_assignment(mat)
        worst=int(mat[a,b].sum())
        focal=int(np.sort(aggregate[:,3])[:198].sum())
        assert worst==value(k) and worst>=focal
        if k in (7,10,13,18,54,157):
            print("length",k,"worst sum",worst,"focal only",focal)
    print("Verified full assignment minima for",len(tested),"lengths.")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/"evidence"
    run(folder)

