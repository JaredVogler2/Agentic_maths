import numpy as np
from scipy.optimize import fsolve
s=np.sqrt
confs={
 'pentagon':[np.exp(2j*np.pi*k/5) for k in range(5)],
 'centered_square':[0]+[s(5/4)*1j**k for k in range(4)],
 'collinear':[0,s((5+s(10))/4),-s((5+s(10))/4),s((5-s(10))/4),-s((5-s(10))/4)],
 'E_minus':[0.2615246239,-0.8103785650+0.6884696495j,-0.8103785650-0.6884696495j,0.6796162530+0.9344625768j,0.6796162530-0.9344625768j],
 'E_plus':[1.1018678585,-0.3757025983+1.2413092565j,-0.3757025983-1.2413092565j,-0.1752313310+0.4245426706j,-0.1752313310-0.4245426706j],
}
def F(x):
    z=x[0::2]+1j*x[1::2]; out=[]
    for i in range(5):
        v=sum(1/(z[i]-z[j]) for j in range(5) if j!=i)-2*np.conj(z[i]); out+=[v.real,v.imag]
    return np.array(out)
def hess(x):
    H=np.zeros((10,10))
    for i in range(5):
        for j in range(i+1,5):
            d=x[2*i:2*i+2]-x[2*j:2*j+2]; r2=d@d
            h=2*(np.eye(2)*r2-2*np.outer(d,d))/r2**2
            for a,b,sg in ((i,i,1),(j,j,1),(i,j,-1),(j,i,-1)):
                H[2*a:2*a+2,2*b:2*b+2]+=sg*h
    return H-4*np.eye(10)   # Hessian of log Delta - 2Q
J2=np.array([[0,-1],[1,0]])
for name,z in confs.items():
    x=np.ravel([[c.real,c.imag] for c in np.array(z,dtype=complex)])
    for _ in range(20):
        Jm=np.array([(F(x+1e-7*e)-F(x-1e-7*e))/2e-7 for e in np.eye(10)]).T
        x=x+np.linalg.lstsq(Jm,-F(x),rcond=None)[0]
    H=hess(x)
    tx=np.tile([1,0],5); ty=np.tile([0,1],5); rot=np.ravel([J2@x[2*i:2*i+2] for i in range(5)])
    Qm,_=np.linalg.qr(np.column_stack([tx,ty,x,rot,np.eye(10)])); T=Qm[:,4:]
    ev=np.linalg.eigvalsh(T.T@H@T)
    # linearised dynamics in rotating frame: xdot = Jbig * H x  (H Hessian of the rotating-frame Hamiltonian, up to positive constant)
    Jb=np.kron(np.eye(5),J2); lam=np.linalg.eigvals(Jb@H)
    z=x[0::2]+1j*x[1::2]; Delta=np.prod([abs(z[i]-z[j])**2 for i in range(5) for j in range(i+1,5)])
    print(f"{name:16s} |F|={np.abs(F(x)).max():.1e} Q={x@x:.6f} Delta={Delta:.6f} index(#pos eig of Hess logDelta|shape)={int((ev>1e-8).sum())} shapeHessEig={np.round(np.sort(ev),4)} maxRe(lin eig)={np.max(lam.real):.4f}")
print("checked",len(confs),"configurations")
