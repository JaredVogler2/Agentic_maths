"""Optional deterministic quadrature for the continuous demand supplement.

Use NumPy 2.3.5 in a separate environment, one BLAS thread. Reports the
normalized two-copy survival integral, never the optimal inventory cost.
"""
import os
for key in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS"):
    os.environ[key]="1"
from math import exp,sinh
from pathlib import Path
import json

import numpy as np
from numpy.polynomial.legendre import leggauss,legvander

# X has density proportional to exp(-rate*x) on [-down,up].
XI=2.833147956103689
TAU=0.9838333431581573
EXAMPLES={"uniform": (5,1,0.,XI,TAU,3),
          "dual":(1,5,XI,XI,XI-TAU,.5),
          "balanced":(1,1,1.,2.,1.,1.5)}


def normalizer(a,b,c):
    return a+b if c==0 else (exp(c*b)-exp(-c*a))/c


def integration(nodes,weight,c):
    """Cardinal integration matrices on a whole, first or last unit cell."""
    inv=np.linalg.inv(legvander(2*nodes-1,len(nodes)-1))
    def rule(a,b):
        # Linearly transform a Gauss rule to [a,b]. Integrate the value
        # interpolant in a Legendre basis, multiplied by the exact kernel.
        z=a+(b-a)*nodes
        coeff=legvander(2*z-1,len(nodes)-1)@inv
        return ((b-a)*weight*np.exp(c*z))@coeff
    left=np.stack([rule(u,1) for u in nodes])
    right=np.stack([rule(0,u) for u in nodes])
    whole=rule(0,1)
    assert np.max(np.abs(left+right-whole))<2.e-12
    return left,right,whole


def series(name,order,top):
    down,up,rate,xi,minimum,power=EXAMPLES[name]
    theta=min(minimum,xi/2)
    c=theta-rate
    z=normalizer(down,up,c)
    psi=z/normalizer(down,up,-rate)
    # Work under the tilt on b in [0,down*L]. For larger b all paths survive.
    grid,weights=leggauss(order)
    nodes=(1+grid)/2
    weights=weights/2
    left,right,whole=integration(nodes,weights,c)
    left=(left*np.exp(c*(-down-nodes[:,None]))/z).T
    right=(right*np.exp(c*(up-nodes[:,None]))/z).T
    middle=np.array([exp(c*j) for j in range(-down+1,up)])
    outside=np.exp(-theta*(np.arange(down+up)[:,None]+nodes))
    roll=np.exp(-c*nodes)/z
    gain=np.exp(-theta*down)/psi
    assert 0<gain<1
    # I_L(b) exactly equals exp(-theta*b)/psi**L for b>=down*L.
    tail=1.
    block=np.zeros((0,order))
    out={}
    for n in range(1,top+1):
        width=down*n
        pad=np.vstack([np.zeros((down,order)),block,outside*tail])
        mid=np.convolve(pad@whole,middle[::-1],mode="valid")[1:1+width]
        block=pad[:width]@left+pad[down+up:]@right+mid[:,None]*roll
        tail*=gain
        if n&(n-1)==0:
            assert np.isfinite(block).all() and block.min()>-1e-12
            w=np.exp(-(xi-2*theta)*nodes)*weights
            shells=np.exp(-(xi-2*theta)*np.arange(width))
            scale=xi*float(shells@(block**2@w))+tail**2*exp(-(xi-2*theta)*width)
            out[n]=scale*n**power
            if n==1:
                # F_1(b) = probability X > -b. Check directly on the same cells.
                points=np.arange(width)[:,None]+nodes
                truth=((points+up)/(down+up) if rate==0 else
                       (np.exp(rate*points)-exp(-rate*up))/(exp(rate*down)-exp(-rate*up)))
                assert np.max(np.abs(truth-block*psi*np.exp(theta*points)))<2e-10
            if name=='uniform' and n in (2,4,8):
                # Compare the continuous transform with exact rational CDFs.
                from smooth import spitzer,cell
                ref=spitzer(n,down,up)[n]
                for j,row in enumerate(block):
                    coeff=cell(ref,j,n)
                    exact=sum(float(g)*nodes**k for k,g in enumerate(coeff))
                    assert np.max(abs(row*np.exp(theta*(j+nodes))*psi**n-exact))<2e-10
    return out


def report(top=1024):
    result={}
    for name in EXAMPLES:
        a=series(name,10,top)
        b=series(name,14,top)
        err=max(abs(v/b[n]-1) for n,v in a.items())
        assert err<1.e-8,(name,err)
        result[name]={str(n):f'{v:.7g}' for n,v in b.items()}
    return result


if __name__=="__main__":
    if not __debug__:raise SystemExit('Run without -O')
    print(json.dumps(report(),indent=2))
