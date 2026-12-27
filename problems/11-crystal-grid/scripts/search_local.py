"""Candidate dual search via 3x3 semidefinite cones. Verification is separate.
Run with model.py directory, cell repeat count and output JSON path.
"""
import clarabel as cb
from scipy import sparse
from itertools import combinations_with_replacement
import json,sys
import numpy as np
sys.path.insert(0,sys.argv[1])
import model

# Arguments: directory containing model.py, cell repeats, output.
P=model.SRTIO
species=['O','Sr','Ti']
rep=int(sys.argv[2])
assert rep in (2,3,4,5,6)
num=np.array([3,1,1])*rep**3
g=4*rep
L=3.9*rep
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
    x,y=[coords[(coords%2==0).all(1)&(np.sum(coords%4==2,axis=1)==[2,0,3][z])] for z in (i,j)]
    off=(x[:,None,:]-y[None,:,:])%g
    counts.append(np.bincount(index[off@[g*g,g,1]].ravel(),minlength=len(size)))
counts=np.array(counts)
assert np.all(counts.sum(1)==num[A]*num[B])
assert all(a<=v<=b for (a,b),v in zip(bounds,counts.ravel()))
incumbent=counts.ravel()@cost

print("variables",len(cost),"feasible eV",round(incumbent,7))
# For each wavevector orbit the Fourier transform of the pair counts
# is a PSD matrix: average of real parts of complex outer products.
# Averaging over displacements in an orbit gives the same cosine kernel.
K=np.array([np.bincount(index,weights=np.cos(2*np.pi*(coords@k)/g))/size
            for k in classes[1:]])
eq=np.kron(np.eye(6),np.ones((1,len(size))))

# Clarabel uses column-major upper-triangle packing with sqrt(2) weights.
# Species order 00,01,11,02,12,22 differs from the six pair arrays above.
pmap=[0,1,3,2,4,5]
vlen=len(cost)
rows=np.array([np.sqrt(weights[z])*np.eye(6)[z] for z in pmap])
spectral=sparse.kron(K,rows,format="csr")[:,np.arange(vlen).reshape(-1,6).T.ravel()]
low,high=np.asarray(bounds).T
H=sparse.vstack([eq,-(counts.ravel()==0).astype(float),-sparse.eye(vlen),
                 sparse.eye(vlen),-spectral],format='csc')
rhs=np.concatenate([num[A]*num[B],[2-4*rep**3],-low,high,np.zeros(spectral.shape[0])])
cones=[cb.ZeroConeT(6),cb.NonnegativeConeT(1+2*vlen)]+[cb.PSDTriangleConeT(3) for _ in K]
opt=cb.DefaultSettings()
opt.verbose=False
opt.max_threads=1
opt.tol_gap_rel=1e-10
opt.tol_gap_abs=1e-9
opt.tol_feas=1e-10
# Add a local oxygen packing bound around each titanium atom.
m=len(classes)
sq=np.sum(classes**2,axis=1)
packing=np.zeros((6,m))
packing[2,sq==3]=1.5
packing[2,(sq==4)|(sq==5)]=1
packing[0,(sq==5)|(sq==6)]=-.25
packing[5,sq==2]=-.625
packing[5,sq==6]=-.5
H=sparse.vstack([H,sparse.csc_matrix(packing.ravel())],format='csc')
rhs=np.r_[rhs,6*rep**3]
cones.append(cb.NonnegativeConeT(1))
# Boundary of a partial residue in a cubic torus.
boundary=np.zeros((6,m))
boundary[[0,3,5],np.where((classes==[0,0,4]).all(1))[0][0]]=1
b=rep**3
delta=6 if rep==2 else 12
frac=delta/(2*(b-1)**2)
line=boundary.ravel()-frac*(counts.ravel()==0)
cmax=(15 if rep==2 else 30)*b - delta - frac*(4*b-2)
H=sparse.vstack([H,sparse.csc_matrix(line)],format='csc')
rhs=np.r_[rhs,cmax]
cones.append(cb.NonnegativeConeT(1))
sol=cb.DefaultSolver(sparse.csc_matrix((vlen,vlen)),np.array(cost),H,rhs,cones,opt).solve()
print(sol.status,sol.iterations,sol.obj_val,sol.obj_val-incumbent,flush=True)
z=np.array(sol.z)
cuts=[]
for h,packed in enumerate(z[7+2*vlen:7+2*vlen+6*len(K)].reshape(-1,6)):
    Q=np.zeros((3,3))
    Q[A,B]=Q[B,A]=packed[pmap]/np.sqrt(weights)
    w,V=np.linalg.eigh(Q)
    for u,v in zip(w,V.T):
        if u>0: cuts.append([h,v.tolist(),float(u)])
with open(sys.argv[3],"w") as f:
    json.dump(dict(version='local-3',rep=rep,packing=float(z[-2]),boundary=float(z[-1]),penalty=float(z[6]),eq=(-z[:6]).tolist(),cuts=cuts),f)
    f.write("\n")
