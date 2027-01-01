"""Optional heuristic search for three-decimal examples. Verify with display.py.

No claim depends on the search converging. Different valid witnesses are possible.
"""
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path

import numpy as np
from pyarrow.parquet import read_table
from scipy.spatial import cKDTree

from extract import archive, NASA, ZENODO, BASE, NAMES, MAIN


def totals(errors):
    return np.array([(errors**2).sum(),np.expm1(np.maximum(errors/10,-errors/13)).sum()])


def lower(v,n):
    u = v/n
    u[0] = np.sqrt(u[0])
    low = (np.rint(1000*u)-.5)/1000
    low[0] *= low[0]
    return low*n


def seek(key, x, y, quartiles, rng):
    n = len(y)
    k = (n+4)//5
    r = sum(y <= 15)
    z = np.rint(10000*x)/10000
    b, b4 = totals(x-y), totals(z-y)
    a, a4 = lower(b,n), lower(b4,n)
    group = (4*np.arange(n))//n if quartiles else np.zeros(n,dtype=int)
    y = y[np.argsort(x)]
    y = np.concatenate([np.sort(y[group == j]) for j in range(4)])
    first = y[group == 0]
    t = sum(first <= 15)
    x = np.sort(x)
    z = np.sort(z)
    # Begin at the simultaneous loss minima for the largest feasible miss target.
    # An exact dual certificate in display.py handles the single exception.
    upper = r-t+min(t,len(first)-k)
    if not quartiles and key == 'FD003-transformer':
        upper = 9
    for m in range(upper,r-t-1,-1):
        q = r-m
        j = k-q
        initial = np.r_[y[:q],y[t:t+j],y[q:t],y[t+j:]]
        if (totals(x-initial) <= b+1e-6).all():
            break
    else:
        raise RuntimeError(key)
    ds = x[None,:]-np.arange(126)[:,None]
    A = np.expm1(np.maximum(ds/10,-ds/13))
    ii,jj = np.triu_indices(n,1)
    same_side = (ii>=k)|(jj<k)

    def moves(u):
        # Swaps among selected, among unselected, or within one urgency class.
        valid = ((u[ii]<=15)==(u[jj]<=15))|same_side
        valid &= u[ii]!=u[jj]
        valid &= group[ii]==group[jj]
        i,j = ii[valid],jj[valid]
        dq = 2*(x[j]-x[i])*(u[j]-u[i])
        da = A[u[j],i]+A[u[i],j]-A[u[i],i]-A[u[j],j]
        return i,j,np.stack([dq,da],axis=1)

    def evaluate(u):
        # Seek a common change bringing both precisions inside their display bands.
        raw = totals(x-u)
        rounded = totals(z-u)
        lo = np.maximum(a-raw,a4-rounded)
        hi = np.minimum(b-raw,b4-rounded)
        mid = (lo+hi)/2
        scale = np.maximum(abs((hi-lo)/2),np.array([.02,.0006]))
        loss = np.max(np.abs(mid)/scale)
        return loss,mid,scale,bool((lo<0).all() and (hi>0).all())

    for restart in range(200):
        u = initial.copy()
        for iteration in range(30):
            value,target,scale,done = evaluate(u)
            if done:
                assert sum(u[k:]<=15) == m
                return u.tolist()
            i,j,d = moves(u)
            if iteration < 5 and restart:
                # Randomized steps provide alternate starting points.
                t0 = target*rng.uniform(.15,.9)
                err = np.max(abs(d-t0)/scale,axis=1)
                use = [rng.choice(np.argpartition(err,8)[:8])]
            else:
                # A nearest-neighbor search locates complementary disjoint swaps.
                dist,ix = cKDTree(d/scale).query((target-d)/scale,k=1,p=np.inf)
                good = (i[ix]!=i)&(i[ix]!=j)&(j[ix]!=i)&(j[ix]!=j)
                dist[~good] = np.inf
                h = np.argmin(dist)
                if dist[h] >= value:
                    err = np.max(abs(d-target)/scale,axis=1)
                    if np.min(err) >= value:
                        break
                    use = [np.argmin(err)]
                else:
                    use = [h,ix[h]]
            for a0 in use:
                u[i[a0]],u[j[a0]] = u[j[a0]],u[i[a0]]
    raise RuntimeError('Search did not converge on '+key)


def run(args):
    nasa = archive(NASA,args.nasa)
    source = archive(ZENODO,args.archive)
    rng = [np.random.default_rng(970258) for _ in range(2)]
    output = {}
    for j in range(1,5):
        cohort = f'FD00{j}'
        y = np.array([min(int(v),125) for v in nasa.read('RUL_'+cohort+'.txt').split()])
        for model in NAMES:
            key = cohort+'-'+model
            path = BASE+MAIN+'/prediction_cache/'+model+'_'+cohort+'.parquet'
            rows = read_table(BytesIO(source.read(path)),use_threads=False).to_pylist()
            rows = [r for r in rows if r['split']=='test']
            assert np.array_equal([r['y_true'] for r in rows],y)
            x = np.asarray([r['y_pred'] for r in rows])
            output[key] = {mode:seek(key,x,y,bool(i),rng[i])
                           for i,mode in enumerate(('plain','quartiles'))}
            print(key,'candidate recovered',flush=True)
    with args.destination.open('x',encoding='ascii') as fp:
        print(json.dumps(output,separators=(',',':'),sort_keys=True),file=fp)
    print('Run display.py --witnesses with the new file to certify the candidates.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Use Python with assertions enabled')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('destination',type=Path)
    parser.add_argument('--nasa',type=Path)
    parser.add_argument('--archive',type=Path)
    run(parser.parse_args())
