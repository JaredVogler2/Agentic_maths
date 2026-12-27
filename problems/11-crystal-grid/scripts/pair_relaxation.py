"""Pair-count relaxation of P1 with valid Fourier cuts. Run with paths to
the original model.py directory and G195 result JSON. Optional third path saves dual. Numerical only."""
from itertools import combinations_with_replacement
import json,sys
import numpy as np
from scipy.optimize import linprog
sys.path.insert(0,sys.argv[1])
import model

config=json.load(open(sys.argv[2]))
P=model.SRTIO
species=['O','Sr','Ti']
num=np.array([24,8,8])
g=8
L=7.8
xyz=model.grid_frac(g)
coords=np.rint(xyz*g).astype(int)
# A variable counts all ordered a-to-b pairs having a given absolute
# displacement up to signed coordinate permutations. Keep only a<=b.
classes,index,size=np.unique(np.sort(np.minimum(coords,g-coords),axis=1),
                            axis=0,return_inverse=True,return_counts=True)
index=index.ravel()
pairs=list(combinations_with_replacement(range(3),2))
A,B=map(np.array,zip(*pairs))
weights=np.where(A==B,1,2)
phi=model.ewald_phi(classes/g,L)
cost=[]; bounds=[]; counts=[]
for i,j in pairs:
    a,b=species[i],species[j]
    v=model.KE*P['charge'][a]*P['charge'][b]*phi
    cap=np.minimum(num[i]*num[j],min(num[i],num[j])*size)
    if (a,b) in P['buck']:
        bk,dist=model.buck_pair(classes/g,L,*P['buck'][a,b],None)
        v=v+bk
        cap[dist<0.75*(P['radius'][a]+P['radius'][b])-1e-12]=0
    bounds.extend([(num[i] if i==j else 0,)*2]+[(0,float(x)) for x in cap[1:]])
    cost.extend(v*(.5 if i==j else 1.))
    x,y=[coords[config["atoms"][z]] for z in (a,b)]
    off=(x[:,None,:]-y[None,:,:])%g
    counts.append(np.bincount(index[off@[64,8,1]].ravel(),minlength=len(size)))
counts=np.array(counts)
assert np.all(counts.sum(1)==num[A]*num[B])
assert all(a<=v<=b for (a,b),v in zip(bounds,counts.ravel()))
incumbent=counts.ravel()@cost
assert abs(incumbent-config['objective'])<1e-7
print("variables",len(cost),"feasible eV",round(incumbent,7))
# For each wavevector orbit the Fourier transform of the pair counts
# is a PSD matrix: average of real parts of complex outer products.
# Averaging over displacements in an orbit gives the same cosine kernel.
K=np.array([np.bincount(index,weights=np.cos(2*np.pi*(coords@k)/g))/size
            for k in classes[1:]])
eq=np.kron(np.eye(6),np.ones((1,len(size))))
# Reward use of a displacement absent from the candidate. Near equality
# after the reward proves strict separation for integral off-support counts.
cost=np.array(cost)-0.001*(counts.ravel()==0)
cuts=[]
directions=[]
for t in range(41):
    res=linprog(cost,A_ub=np.array(cuts) if cuts else None,
                b_ub=np.zeros(len(cuts)) if cuts else None,
                A_eq=eq,b_eq=num[A]*num[B],bounds=bounds,method="highs")
    assert res.success and res.fun<=incumbent+1e-6
    M=np.zeros((len(K),3,3))
    M[:,A,B]=M[:,B,A]=K@res.x.reshape(6,-1).T
    w,V=np.linalg.eigh(M)
    if t in (0,1,5,10,20,30) or w.min()>-1e-6:
        print(t,len(cuts),"penalized LP eV %.6f gap %.6f min_eig %.6g" %
              (res.fun,incumbent-res.fun,w.min()))
    if w.min()>-1e-6: break
    for h,l in zip(*np.where(w < -1e-6)):
        v=V[h,:,l]
        cut=-np.outer(weights*v[A]*v[B],K[h]).ravel()
        assert cut@counts.ravel()<1e-7
        cuts.append(cut)
        directions.append((h,v))

if len(sys.argv)>3:
    kept=[[int(h),v.tolist(),-float(u)]
          for (h,v),u in zip(directions,res.ineqlin.marginals,strict=True) if u<0]
    with open(sys.argv[3],"w") as out:
        json.dump(dict(eq=res.eqlin.marginals.tolist(),cuts=kept),out,indent=1)
        out.write("\n")
