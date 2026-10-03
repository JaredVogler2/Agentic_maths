"""Round climbed reduced-model 20-points to small integers; exact local counts (localmodel.count_local)."""
import numpy as np, sympy as sp, json
from search_local import counts, pairs
pts = {2: [0.0982, -0.0013, -0.0969, 1.0, -0.7976, -0.8012, 0.2572, 0.3674, -0.3376],
       6: [0.0954, -0.0001, -0.0953, -1.0, -0.9472, 0.9994, 0.2613, -0.3672, -0.3099],
       7: [-0.0974, -0.0006, 0.0979, 0.9269, -0.9401, -1.0, 0.3259, 0.3673, -0.2581]}
def to_beta_pi(v):
    m1, m2, m3, dA, dB, dC, p12, p13, p23 = [sp.Rational(t) for t in v]
    beta = {(1,2): (m1-dC)/2, (3,4): (m1+dC)/2, (1,3): (m2-dB)/2, (2,4): (m2+dB)/2, (1,4): (m3+dA)/2, (2,3): (m3-dA)/2}
    piv = [(p12+p13-p23)/2, (p12+p23-p13)/2, (p13+p23-p12)/2]
    return {p: 2*beta[p] for p in beta}, [4*sp.sqrt(2)*0 + 2*sp.sqrt(2)*0 + v_ for v_ in piv]  # placeholder
res = []
for key, v in pts.items():
    for lam in [10, 15, 20, 25, 30, 40]:
        k = lam
        w = [round(t*k) for t in v[:6]] + [round(t*k**1.5) for t in v[6:]]
        # integrality: need m_i +- d_i even and p12+p13-p23 even -> scale beta by 4 and pi by 8 (homogeneity lambda=4)
        m1, m2, m3, dA, dB, dC, p12, p13, p23 = map(sp.Integer, w)
        beta = {(1,2): 2*(m1-dC), (3,4): 2*(m1+dC), (1,3): 2*(m2-dB), (2,4): 2*(m2+dB), (1,4): 2*(m3+dA), (2,3): 2*(m3-dA)}
        piv = [4*(p12+p13-p23), 4*(p12+p23-p13), 4*(p13+p23-p12)]
        c = counts(beta, piv)
        print(key, k, c, json.dumps({f'{p[0]}{p[1]}': int(beta[p]) for p in pairs}), [int(t) for t in piv], flush=True)
