import time, lpcore as L
n,M=246,64
C=L.all_classes(n,M); print(len(C))
t=time.time(); w,o=L.lp_dual(n,range(1,n+1),C); print("root",o,time.time()-t)
t=time.time(); w,o=L.lp_dual(n,range(1,n+1),C); 
c=C[1000]; cov=set(L.pts_of(n,c)); P=[x for x in range(1,n+1) if x not in cov]
C2=[d for d in C if d[1]!=c[1] and not cov.intersection(L.pts_of(n,d))]
t=time.time(); w,o=L.lp_dual(n,P,C2); print("probe",o,time.time()-t)
w,o=L.lp_dual(245,range(1,246),L.all_classes(245,64)); print("245",o, L.certificate(245,range(1,246),L.all_classes(245,64)) is not None)
