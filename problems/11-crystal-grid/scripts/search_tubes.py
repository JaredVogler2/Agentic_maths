"""Optional search for TUBES.md. Only verify_tubes.py determines validity."""
from itertools import combinations_with_replacement as cwr,product,permutations
import json, sys
from scipy.linalg import qr
import clarabel as cb,numpy as np
from scipy.special import erfc
from scipy import sparse as sp
pi=np.pi
a=.54
K=14.399645351950543
h=.975
Z=np.array([-2,2,4])
pairs=list(cwr(range(3),2))
p,q=np.array(pairs).T
m=np.where(p==q,1.,2.)
perm=np.array(list(permutations(range(3))))
def orbits(d):
 return len(set(permutations(d)))*2**np.count_nonzero(d)
def transform(D,x):
 return np.cos(x[:,None,None,:]*D[None,:,perm]).prod(-1).mean(-1)
def field(x):
 D=np.array([d for d in cwr(range(14),3) if 0<np.dot(d,d)<=155])
 r=h*np.linalg.norm(D,axis=1)
 base=K*erfc(a*r)/r
 C=base[:,None]*(Z[p]*Z[q])[None,:]
 for i,(A,rho,B) in enumerate([(1388.77,.36262,175),(1952.39,.33685,19.22),(4590.7279,.261,0)]):
  C[:,i]+=np.where(r<=10,A*np.exp(-r/rho)-B/r**6,0)
 out=transform(D,x)@(np.array(list(map(orbits,D)))[:,None]*C)
 for d in product(range(-1,2),repeat=3):
  n2=np.sum((x+2*pi*np.array(d))**2,axis=1)
  n2=np.where(n2<1e-20,np.inf,n2)
  out+=(4*pi*K/h)*np.outer(np.exp(-n2/(2*a*h)**2)/n2,Z[p]*Z[q])
 return out
def ref(d):
 d=np.array(d)
 t=np.count_nonzero(d%4)
 if np.any(d%2):return np.zeros(6)
 return np.array([[3,0,0,1,0,1],[0,0,1,0,0,0],[2,1,0,0,0,0],[0,0,0,0,1,0]][t])
cap=np.array([3,1,1,1,1,1])
def types(d):
 r=ref(d)
 t=np.where(r==0,1,np.where(r==cap,-1,2))
 t[np.array([5,4,2,1,1,1])>np.dot(d,d)]=0
 return t
def pack(d):
 v=np.dot(d,d)
 return np.array([-.25 if v in (5,6) else 0,0,{3:1.5,4:1,5:1}.get(v,0),0,0,{2:-.625,6:-.5}.get(v,0)])*orbits(d)/m
def mats(R,corner=False,cluster=False):
 D=list(cwr(range(R+1),3))
 U=[]; names=[];ns=0
 for i,d in enumerate(D):
  for j,t in enumerate(types(d)):
   if t not in (1,-1):continue
   if cluster and d[-1]==7 and j in (1,2):continue
   A=np.zeros((len(D),6))
   A[i,j]=t
   names.append((d,j))
   U.append(A)
 def add(name,a):
  names.append(name)
  U.append(a)
 add("pack", -np.array(list(map(pack,D))))
 if cluster:
  assert corner and R==7
  # One twenty-fourth of the 15-site inequality in GLOBAL.md.
  A=np.zeros_like(U[-1])
  for d,k,val in [((0,0,2),2,-42),((0,0,4),2,-18),((0,2,2),2,24),((0,2,2),5,24),
                  ((1,1,1),2,-68),((1,1,1),5,96),((1,1,3),0,60),((1,1,3),2,60),
                  ((1,1,3),5,-48),((0,0,2),5,24),((2,2,2),5,-12)]:
   A[D.index(d),k]=val/(6*m[k])
  add("cluster",A)
 if corner:
  # Negative one half of the oxygen-centered inequality in SLABS.md.
  B=np.zeros_like(U[-1])
  for d,k,w in [((0,0,2),2,-3),((2,2,2),2,-.5),((0,0,4),5,3),
                ((0,2,2),5,15),((2,2,4),5,3)]:
   B[D.index(d),k]=w
  add("corner",B)
 if R>=4:
  A=np.zeros_like(U[-1])
  A[0,[0,3,5]]=1;A[D.index((0,0,4)),[0,3,5]]=-1
  add("margin",A)
 ns=len(U)-int(cluster)  # Allow a negative trial margin in the full-cube search.
 for i,d in enumerate(D):
  for j,t in enumerate(types(d)):
   if t!=0:continue
   A=np.zeros_like(U[-1]);A[i,j]=1
   add((d,j),A)
 return np.array(D),np.array(U),names,ns
def amps(x):
 w=np.rint(2*x/pi).astype(int)
 t=(-1)**w
 return np.stack([np.sum(t,axis=1)*t.prod(axis=1),np.ones(len(x)),t.prod(axis=1)],axis=1)
def asmat(x):
 r=np.zeros(x.shape[:-1]+(3,3))
 r[...,p,q]=r[...,q,p]=x
 return r
def solve(R,N,X=None,anchor_slack=0.14,wave_slack=0.028,path=None,corner=False,cluster=False):
 D,U,names,ns=mats(R,corner,cluster)
 if X is None:
  X=np.array(list(cwr(range(N//2+1),3)))*2*pi/N
  X=X[np.sum(abs(X*4/pi-np.rint(X*4/pi))>1e-8,axis=1)<=1]
  X=np.vstack([X,[[l*pi/4,h1*pi/4,i*pi/128] for l,h1 in [(0,0),(0,1),(1,2),(2,2)] for i in range(4,128) if i%4 and ((l,h1)==(0,0) or abs(i-86)<12 or abs(i-54)<6 or abs(i-122)<6)]])
 idx=np.all(abs(X*2/pi-np.rint(X*2/pi))<1e-8,axis=1)
 P=X[idx];Q=X[~idx]
 refval=amps(P)
 C=field(P);F=transform(D,P)
 A=asmat(np.einsum('ij,kjl->kil',F,U))
 B=asmat(C)
 # Finite penalty along the charge direction at zero for search only.
 B[0]+=1000*np.outer(Z,Z)
 rhs=np.einsum('ijk,ik->ij',B,refval)
 lhs=np.einsum('lijk,ik->ijl',A,refval)
 rhs=rhs[1:].ravel();lhs=lhs[1:].reshape(-1,len(U))
 for u,v in zip(P,refval):
  if pi/2 not in u:continue
  step=np.eye(3)[list(u).index(pi/2)]*1e-5
  E=np.array([u+step,u-step])
  d=transform(D,E)
  coeff=(d[0]-d[1])/(2e-5)
  f=field(E)
  weight=m*v[p]*v[q]
  lhs=np.vstack([lhs,np.einsum('j,kjl,l->k',coeff,U,weight)])
  rhs=np.r_[rhs,(f[0]-f[1])@weight/(2e-5)]
 pmap=[0,1,3,2,4,5]
 g=np.zeros(len(U));g[names.index("margin")]=-1
 RQ=np.concatenate([P,Q]);BQ=field(RQ);BQ[0]=B[0,p,q]
 for z,(x,f) in enumerate(zip(RQ,BQ)):
  if z>0 and z<len(P):
   v=refval[z];P0=np.eye(3)-np.outer(v,v)/(v@v)
   f-=anchor_slack*P0[p,q]-np.outer(v,v)[p,q]
  else:
   f-=wave_slack*(np.sin(2*x)@np.sin(2*x))*np.eye(3)[p,q]
 T=transform(D,RQ)
 hmat=(np.einsum('ij,kjl->ilk',T,U)*np.sqrt(m)[None,:,None])[:,pmap,:].reshape(-1,len(U))
 rhs2=(BQ*np.sqrt(m))[:,pmap].ravel()
 H=sp.vstack([sp.csc_matrix(lhs.reshape(-1,len(U))),-sp.eye(ns,len(U)),sp.csc_matrix(hmat)],format='csc')
 Y=np.r_[rhs.ravel(),np.full(ns,-.0000002 if cluster else -.000003 if corner else -.000002),rhs2]
 cones=[cb.ZeroConeT(rhs.size),cb.NonnegativeConeT(ns)]+[cb.PSDTriangleConeT(3) for _ in RQ]
 opt=cb.DefaultSettings();opt.verbose=False;opt.max_threads=1
 opt.tol_gap_rel=1e-8;opt.tol_gap_abs=1e-8;opt.tol_feas=1e-8
 print("start",N,len(U),len(RQ),H.nnz,flush=True)
 sol=cb.DefaultSolver(sp.csc_matrix((len(U),len(U))),g,H,Y,cones,opt).solve()
 print("fit",sol.status,sol.iterations,sol.obj_val,sol.solve_time,flush=True)

 s=np.array(sol.x)
 print("margin",s[names.index('margin')],"pack",s[names.index('pack')])
 V=np.einsum('i,ijk->jk',s,U)
 # Choose independent columns among weights away from a sign boundary.
 idx=[i for i,n in enumerate(names) if n not in ('pack','margin','corner','cluster') and (i>=ns or s[i]>.0001)]
 _,_,piv=qr(lhs[:,idx],pivoting=True,mode="economic")
 pivots=[(list(map(tuple,D)).index(names[idx[i]][0]),names[idx[i]][1]) for i in piv[:33]]
 with open(sys.argv[1] if path is None else path,'w') as f:
  extra=dict(corner=float(s[names.index("corner")])) if corner else {}
  if cluster:extra=dict(cluster=float(s[names.index("cluster")]),**extra)
  json.dump(dict(**extra,packing=float(s[names.index("pack")]),pivots=pivots,weights=V.tolist()),f)
  f.write('\n')

if __name__=='__main__':
 solve(6,64)
