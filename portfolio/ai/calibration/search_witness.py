"""Optional discovery run using SciPy/HiGHS. The exact checks require neither."""
from math import lcm
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp, root, minimize
from scipy.special import expit, xlogy
from network import cells, Panel, M, E, CUTS


def solve(a, rhs, upper):
    r = milp(c=np.ones(len(upper)), integrality=1, bounds=Bounds(0, upper),
             constraints=LinearConstraint(a, rhs, np.inf), options={'mip_rel_gap': 0})
    if not r.success:
        raise RuntimeError(r.message)
    return np.rint(r.x).astype(int)


def search(data):
    p = Panel(data)
    by_q = {q: Panel([r for r in data if r.q == q]) for q in range(81, 161)}
    scale = lcm(*[2*r.count for r in data if r.count])
    a = np.array([[scale*x.gap(s) for x in by_q.values()] for s in CUTS], dtype=float)
    deletion = solve(a, a.sum(axis=1), np.ones(len(by_q)))
    gone = [q for q, b in zip(by_q, deletion) if b]
    d = Panel([r for r in data if r.q not in gone])
    assert len(gone) == 21 and d.complete()[0] == 0
    print('One deletion witness:', gone)
    incidence = np.array([[int(u in s) - int(v in s) for u, v in E] for s in CUTS])
    rhs = np.array([scale*p.gap(s) for s in CUTS], dtype=float)
    counts = np.array([p.inc[e] for e in E])
    x = solve(np.c_[incidence, -incidence]*(scale//2), rhs, np.tile(counts, 2))
    edits = {e: int(x[i]-x[i+len(E)]) for i, e in enumerate(E)}
    assert sum(map(abs, edits.values())) == 151 and Panel(data, edits=edits).complete()[0] == 0
    print('One edit witness:', edits)


def projection_search(data):
    p = Panel(data)
    D = np.array([[int(k == u)-int(k == v) for u, v in E] for k in M])
    N = np.array([p.n[e] for e in E])
    base = (D < 0)@N
    ref = np.array([p.j[k] for k in M], float)
    obs = np.array([p.fixed[e] for e in E], float)
    cap = np.array([p.cap[e] for e in E], float)

    def fit(score):
        def residual(v):
            return (base + D@(N*expit(np.append(v, 0)@D)) - score)[:-1]
        r = root(residual, np.zeros(5), tol=1e-12)
        assert np.linalg.norm(r.fun, np.inf) < 1e-8
        return np.append(r.x, 0)

    theta = fit(ref)
    pp = expit(theta@D)

    def objective(z):
        beta = fit(base+D@(obs+z))
        qq = expit(beta@D)
        return N@(xlogy(qq, qq/pp)+xlogy(1-qq, (1-qq)/(1-pp))), (beta-theta)@D

    result = minimize(objective, cap/2, jac=True, method='L-BFGS-B',
                      bounds=list(zip(cap*0, cap)), options={'gtol':1e-11, 'ftol':1e-14})
    assert abs(result.fun-12.57023214) < 1e-7
    print('Exploratory KL sum:', result.fun)
    print('Log strength differences:', theta-fit(base+D@(obs+result.x)))
    print('Missing points awarded to first model:', dict(zip(E, result.x.round(6).tolist())))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    search(cells())
    projection_search(cells())
