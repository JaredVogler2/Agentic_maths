"""Independent optimizer checks for RESERVES.md with every award explicit.

Synthetic prices only. Tested with SciPy 1.17 and NumPy 2.3.5.
"""
import csv
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix


def optimize(x, y, price, one_mode):
    """Five minute optimization. Price columns energy, RU, RD, RRS, ECRS, NS."""
    t = len(price)
    # Each interval has charge, discharge, five products and a binary switch.
    # Inventory occupies a separate block of t+1 continuous variables.
    m = 9*t+1
    obj = np.zeros(m)
    integer = np.zeros(m)
    hi = np.full(m, 100.)
    lo = np.zeros(m)
    hi[8*t:] = 400
    hi[8*t] = lo[8*t] = x
    hi[-1] = lo[-1] = y
    mat = lil_matrix((6*t, m))
    rhs = np.zeros(6*t)
    lhs = np.full(6*t, -np.inf)
    for i, row in enumerate(price):
        j, h, s = 8*i, 6*i, 8*t+i
        obj[j:j+7] = np.array([row[0], -row[0], *(-row[1:])])/12
        mat[h, [s,s+1,j,j+1]] = [1,-1,.88/12,-1/12]
        lhs[h] = 0
        mat[h+1, [j+1,j+2,j+4,j+5,j+6]] = 1
        mat[h+2, [j,j+3]] = 1
        rhs[h+1:h+3] = 100
        mat[h+3, [j+6,s]] = [4,-1]
        hi[j+7] = 1
        if one_mode:
            integer[j+7] = 1
            mat[h+4, [j,j+7]] = [1,-100]
            mat[h+5, [j+1,j+7]] = [1,100]
            rhs[h+5] = 100
    mat = mat.tocsr()
    sol = milp(obj, bounds=Bounds(lo, hi), integrality=integer,
               constraints=LinearConstraint(mat,lhs,rhs), options={"mip_rel_gap":1e-10})
    if not sol.success:
        raise RuntimeError(sol.message)
    activity = mat @ sol.x
    assert np.max(activity-rhs) < 1e-5 and np.max(lhs-activity) < 1e-5
    return -sol.fun


def bounds(s0, s1, n, cap):
    # Compare two stores charging as fast as possible.
    initial_gap = s1 - s0
    lower = -cap*initial_gap
    upper = initial_gap*(2+cap)/.88
    for _ in range(n):
        upper += cap/48*(s1-s0)
        s0, s1 = [min(400, x+88/12) for x in (s0,s1)]
    return lower, upper


def panel_checks(mode):
    with open("results/reserve_inputs.csv") as file:
        records = list(csv.DictReader(file))
    count = 0
    for name in ("W7", "W5R"):
        panels = sorted({r["panel"] for r in records if r["run"] == name})
        for end in (4, 270, 400):
            for cap in (.23, .25):
                net = 0.
                for panel in panels:
                    rows = [r for r in records if r["run"]==name and r["panel"]==panel]
                    x,y = sorted(rows, key=lambda r:r["policy"])
                    v0,v1 = [float(r["liquidation_usd"]) for r in (x,y)]
                    close = max(v0,v1)/end
                    a,b = [min(400,v/close) for v in (v0,v1)]
                    if a < b:
                        row, goal = [2,0,cap,0,0,cap], 400
                        expected = bounds(a,b,60,cap)[1]
                    else:
                        row, goal = [0,cap,0,0,0,0], 0
                        expected = -bounds(b,a,60,cap)[0]
                    prices = np.tile(row, (60,1))
                    delta = optimize(b,goal,prices,mode)-optimize(a,goal,prices,mode)
                    assert abs(delta-expected)<1e-6
                    net += close*delta+sum(float(y[k])-float(x[k])
                                           for k in ("energy_usd","as_usd"))
                    count += 1
                if name == "W7":
                    assert net < -74.12 if cap==.23 else net > 80.31
                else:
                    assert net > 0
    return count


def path_checks(mode):
    rng = np.random.default_rng(2839)
    for j in range(40):
        n = int(rng.integers(2,21))
        cap = rng.uniform(.01,1)
        prices = rng.uniform(size=(n,6))*[2,cap,cap,cap,cap,cap]
        y = rng.uniform(0,400)
        a,b = sorted(rng.uniform(max(0,y-88*n/12), min(400,y+100*n/12), size=2))
        delta = optimize(b,y,prices,mode)-optimize(a,y,prices,mode)
        lower, upper = bounds(a,b,n,cap)
        assert lower-1e-6 <= delta <= upper+1e-6
    # Negative prices with zero reserves.
    for j in range(1,9):
        prices = np.tile([-.25,0,0,0,0,0], (j,1))
        diff = optimize(201,200,prices,mode)-optimize(199,200,prices,mode)
        assert -.5/.88-1e-6 <= diff <= -.5+1e-6
    return 40, 8


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    for exclusive in [False, True]:
        n = panel_checks(exclusive)
        m,k = path_checks(exclusive)
        obj = optimize(200,200,np.array([[-1.,0,0,0,0,0]]),exclusive)
        assert abs(obj-(0 if exclusive else 1)) < 1e-8
        print("MILP" if exclusive else "LP", "extrema", n, "variable paths", m,
              "negative pairs", k, "single negative slot USD", int(round(obj)))
