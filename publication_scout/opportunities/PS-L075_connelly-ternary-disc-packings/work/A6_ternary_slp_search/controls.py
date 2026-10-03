"""Positive controls for slp.py: can random-start SLP recover known optima?"""
import time, json, sys
from slp import optimise
C = [  # name, radii, target
 ('case73 r8-r7 (1,s,s)', [1, .263653565491468, .263653565491468], 0.9245447280),
 ('case78 b2 (3x1,3xs)', [1]*3+[.545069126933276]*3, 0.9115878318),
 ('case123 b2 (3x1,3xs)', [1]*3+[.545480109184479]*3, 0.9113578451),
 ('case82 tri (1,r,s)', [1, 2/3, 1/3], 0.916298),
 ('case87 tri (1,r,r,s)', [1, .750644, .750644, .356276], 0.91349),
 ('case134 tri (1,r,s,s)', [1, .787693, .240919, .240919], 0.920396),
 ('case127 tri (1,r,r,s,s)', [1, .591038, .591038, .426704, .426704], 0.913218),
]
nst = int(sys.argv[1]) if len(sys.argv) > 1 else 16
for name, R, tgt in C:
    t0 = time.time(); ds = [optimise(R, s)[0] for s in range(nst)]
    hits = sum(d > tgt - 1e-6 for d in ds)
    print(json.dumps(dict(control=name, target=tgt, best=round(float(max(ds)), 9), hits=int(hits), starts=nst, sec=round(time.time()-t0, 1))), flush=True)
