import time, random
from nested_dp import make_solver, gpta_best, pairwise_adaptive
random.seed(1)
lo, hi = 0.2929, 0.3819
for N in range(3, 11):
    q = [1 - random.uniform(lo, hi) for _ in range(N)]
    t=time.time(); V,f=make_solver(q, one=1.0); o=V(f,0); t1=time.time()-t
    t=time.time(); w=pairwise_adaptive(q, one=1.0); t2=time.time()-t
    t=time.time(); g=gpta_best(q, one=1.0)[0] if N<=8 else float('nan'); t3=time.time()-t
    print(N, f"opt={o:.12f} t={t1:.2f}s  adapt={w:.12f} t={t2:.2f}s  gpta*={g:.12f} t={t3:.2f}s", flush=True)
