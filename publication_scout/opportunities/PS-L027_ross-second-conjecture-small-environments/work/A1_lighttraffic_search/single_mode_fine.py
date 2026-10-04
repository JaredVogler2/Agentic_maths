import numpy as np, math
from single_mode import rise, pd
best=(0,0)
for phi in np.linspace(-0.2,0.05,101):
    # scan d upward on a grid instead of bisection (feasible set may not be an interval)
    ds=np.linspace(0.10,0.25,151); feas=[d for d in ds if pd(d,phi) and rise(d,phi)>1e-13]
    if feas and max(feas)>best[0]: best=(max(feas),phi)
print("max feasible d (grid 0.001) %.4f at phi %.4f"%best)
for n in range(3,40):
    if math.tan(math.pi/n)<best[0]: print("smallest n with tan(pi/n) < d_max:",n,math.tan(math.pi/n)); break
