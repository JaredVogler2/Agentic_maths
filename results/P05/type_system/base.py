"""CP-SAT search for an IRDCS of [1, n] whose moduli satisfy a predicate (exploratory base search)."""
from ortools.sat.python import cp_model

def solve(n, pred, time_limit=60.0, workers=1, seed=0, hint=None):
    m = cp_model.CpModel()
    y = {}
    for mod in range(2, n):
        if not pred(mod):
            continue
        for a in range(1, mod + 1):
            if a + mod <= n:
                y[a, mod] = m.NewBoolVar('')
    cover = [[] for _ in range(n + 1)]
    for (a, mod), var in y.items():
        for x in range(a, n + 1, mod):
            cover[x].append(var)
    for x in range(1, n + 1):
        if not cover[x]:
            return 'INFEASIBLE', None
        m.AddExactlyOne(cover[x])
    bym = {}
    for (a, mod), var in y.items():
        bym.setdefault(mod, []).append(var)
    for vs in bym.values():
        m.AddAtMostOne(vs)
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = time_limit
    s.parameters.num_workers = workers
    s.parameters.random_seed = seed
    st = s.Solve(m)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return 'SAT', sorted([k for k, var in y.items() if s.Value(var)], key=lambda t: t[1])
    return ('INFEASIBLE' if st == cp_model.INFEASIBLE else 'UNKNOWN'), None

def check(n, classes, pred):
    seen = [0] * (n + 1)
    mods = [m for _, m in classes]
    assert len(set(mods)) == len(mods)
    for a, m in classes:
        assert 1 <= a <= m and m >= 2 and pred(m)
        pts = list(range(a, n + 1, m))
        assert len(pts) >= 2
        for x in pts:
            seen[x] += 1
    assert all(seen[x] == 1 for x in range(1, n + 1))
    return True
