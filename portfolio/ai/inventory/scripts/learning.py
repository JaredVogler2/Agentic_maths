"""Finite implementation and exact checks of the grid learner in LEARNING.md.

All quantities use ticks of stock. If one tick is delta, divide inputs by
delta and multiply reported inventory costs and orders by delta. The
reference solver is intended for small examples. Python 3.10+, standard
library only. No probability draws.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
import json


def states(cap, lead):
    if not lead:
        yield ()
    else:
        for x in range(cap+1):
            for v in states(cap-x, lead-1):
                yield (x, *v)


def step(s, order, d):
    x, *v = s
    v.append(order)
    v[0] += max(0, x-d)
    return tuple(v)


def cost(s, d, h, p):
    return h*max(0, s[0]-d)+p*max(0, d-s[0])


def solve_system(rows):
    """Gauss-Jordan elimination for exact policy evaluation."""
    for j in range(len(rows)):
        pivot = next(i for i in range(j, len(rows)) if rows[i][j])
        rows[j], rows[pivot] = rows[pivot], rows[j]
        pivot = rows[j][j]
        v = rows[j] = [F(a, pivot) for a in rows[j]]
        for i, row in enumerate(rows):
            if i == j or not row[j]:
                continue
            w = row[j]
            rows[i] = [a-w*b if b else a for a, b in zip(row, v, strict=True)]
    return [row[-1] for row in rows]


def solve(lead, k, model, h, p, beta, *, position_cap=None):
    """Discounted policy iteration on integer states and actions.

    model is a tuple of (integer demand, rational probability). Sparse
    laws are used only for independent checks against a finer grid.
    """
    assert lead >= 1 and k >= 1 and 0 < beta < 1 and h > 0 and p > 0
    assert sum(w for _, w in model) == 1
    assert all(0 <= d <= k and type(d) is int and w > 0 for d, w in model)
    cap = (lead+1)*k
    if position_cap is not None:
        assert type(position_cap) is int and position_cap >= 0
        cap = min(cap, position_cap)
    nodes = tuple(states(cap, lead))
    ids = {s: i for i, s in enumerate(nodes)}
    g = {s: sum(w*cost(s, d, h, p) for d, w in model) for s in nodes}
    pol = dict.fromkeys(nodes, 0)
    passes = 0
    while True:
        rows = []
        for i, s in enumerate(nodes):
            row = [F(0)]*(len(nodes)+1)
            row[i], row[-1] = F(1), g[s]
            for d, w in model:
                row[ids[step(s, pol[s], d)]] -= beta*w
            rows.append(row)
        v = dict(zip(nodes, solve_system(rows), strict=True))
        nxt = {}
        ties = 0
        for s in nodes:
            vals = [g[s]+beta*sum(w*v[step(s, z, d)] for d, w in model)
                    for z in range(cap-sum(s)+1)]
            nxt[s] = vals.index(min(vals))
            ties += int(vals.count(min(vals)) > 1)
            assert vals[pol[s]] == v[s] >= min(vals)
        passes += 1
        if nxt == pol:
            return v, pol, passes, ties
        pol = nxt


def fit(lead, k, model, h, p, beta, *, position_cap=None):
    """Return the least Bellman optimizer table for a full-support model."""
    assert set(d for d, w in model if w > 0) == set(range(k+1))
    return solve(lead, k, model, h, p, beta, position_cap=position_cap)[1]


def prefixes(s):
    val = 0
    for x in s:
        val += x
        yield val


def rounded_state(s, a):
    ticks = [0]+[(t+a)//1 for t in prefixes(s)]
    return tuple(y-x for x, y in zip(ticks, ticks[1:]))


def vertices(s):
    cuts = sorted({F(0), F(1)} | {(-x) % 1 for x in prefixes(s)})
    for l, r in zip(cuts, cuts[1:]):
        yield rounded_state(s, (l+r)/2), r-l


def interpolate(table, s):
    """The deployed order or the interpolated value at a rational state."""
    return sum(w*table[t] for t, w in vertices(s))


def sigma(a, b):
    return max(sum(x-y for x, y in zip(a[j:], b[j:], strict=True)) for j in range(len(a)+1))


def audit_table(pol, k):
    """Check all directed pairs and successor consistency at fractional states."""
    count = arcs = shifts = 0
    for s, z in pol.items():
        for t in pol:
            assert pol[t]-z <= sigma(s, t)
            count += 1
    lead = len(next(iter(pol)))
    cap = max(map(sum, pol))
    # Staggered offsets keep all these fractional states inside the cap.
    for s in pol:
        if sum(s) > cap-1:
            continue
        raw = tuple(F(x)+F(i+1, 2*lead*(lead+1)) for i, x in enumerate(s))
        z = interpolate(pol, raw)
        assert 0 <= z <= cap-sum(raw)
        for d in (F(0), F(1, 3), F(k)-F(1, 2), F(k)):
            after = step(raw, z, d)
            u = min(raw[0], d)
            cuts = sorted({F(0), F(1), (-d)%1, (-u)%1, (-sum(raw)-z)%1}
                          | {(-x)%1 for x in prefixes(raw)})
            for l, r in zip(cuts, cuts[1:]):
                a = (l+r)/2
                node = rounded_state(raw, a)
                assert sum(node)+pol[node] == (sum(raw)+z+a)//1
                successor = step(node, pol[node], (d+a)//1)
                assert rounded_state(after, (a+u)%1) == successor
                arcs += 1
            shifts += 1
    return {"ordered_pairs": count, "fractional_successors": shifts, "offset_cells": arcs}


def fine_retest(lead, k, model, h, p, beta, v, pol):
    """Solve from scratch on a grid with twice the resolution."""
    fine_model = tuple((2*d, w) for d, w in model)
    val, _, _, _ = solve(lead, 2*k, fine_model, h, p, beta, position_cap=2*max(map(sum, pol)))
    checks = 0
    for s, y in val.items():
        coarse = tuple(F(x, 2) for x in s)
        assert y == 2*interpolate(v, coarse)
        issued = 2*interpolate(pol, coarse)
        assert issued.denominator == 1
        bell = sum(w*(cost(s, d, h, p)+beta*val[step(s, int(issued), d)])
                   for d, w in fine_model)
        assert y == bell
        checks += 1
    return checks


def omega(law, model):
    def stop(ps, x):
        return sum(w*max(0, x-d) for d, w in ps)
    curve = [stop(law, d)-stop(model, d) for d in {0} | {x for x, w in law+model}]
    return max(curve)-min(curve)


def transfer(lead, k, h, p, model, beta, policy, true_units, true, horizon):
    """Re-evaluate the stationary deployed policy and competing prefix optima.

    true uses integer demands in a separate unit with true_units per tick.
    Each competing optimum is obtained by a backward dynamic program, not
    discounted policy iteration. Cumulative rounding makes the integer
    grid exact even against unrestricted real orders on the fine law.
    """
    scale = true_units
    cap = max(map(sum, policy))*scale
    fine = tuple(states(cap, lead))
    origin = (0,)*lead
    prefix = dict.fromkeys(fine, F(0))
    deploy = dict.fromkeys(fine, F(0))
    issued = {}
    for s in fine:
        z = scale*interpolate(policy, tuple(F(x, scale) for x in s))
        assert z.denominator == 1 and 0 <= z <= cap-sum(s)
        issued[s] = int(z)
    law = tuple((F(x, scale), w) for x, w in true)
    diff = omega(law, model)
    G = (p+h*lead)*max(map(sum, policy))
    bound = (p+h*(lead+1))*diff+(1-beta)*G
    for t in range(1, horizon+1):
        def trial(s, z, val):
            return sum(w*(cost(s, d, h, p)+val[step(s, z, d)]) for d, w in true)
        prefix = {s: min(trial(s, z, prefix) for z in range(cap-sum(s)+1)) for s in fine}
        deploy = {s: trial(s, issued[s], deploy) for s in fine}
        excess = (deploy[origin]-prefix[origin])/(scale*t)
        assert 0 <= excess <= bound+F(G, t)
    return {"horizon": horizon, "omega": str(diff), "per_date_excess": str(excess),
            "per_date_certificate": str(bound+F(G, horizon)), "fine_states": len(fine)}


def interlaced():
    """A misspecified grid and independently evaluated average costs."""
    k, h, p = 8, 1, 3
    beta = F(9999, 10000)
    true = tuple((i, F(1 if i in (0, k) else 2, k)) for i in range(0, k+1, 2))
    model = tuple((i, F(99*(i%2), 400)+F(1, 900)) for i in range(k+1))
    fitted = fit(1, k, model, h, p, beta)
    _, truth, _, _ = solve(1, k, true, h, p, beta)
    assert fitted[(0,)] == 5 and truth[(0,)] == 6

    def average(table, verify):
        # Average-cost equations with b(0)=0. Verify all actions for the competitor.
        nodes = tuple(table)
        assert nodes[0] == (0,)
        mat = []
        for i, s in enumerate(nodes):
            row = [F(1)]+[F(0)]*len(nodes)
            if i:
                row[i] += 1
            for d, w in true:
                row[-1] += w*cost(s, d, h, p)
                j = nodes.index(step(s, table[s], d))
                if j:
                    row[j] -= w
            mat.append(row)
        rho, *bias = solve_system(mat)
        b = dict(zip(nodes, [F(0), *bias], strict=True))
        for s, z in table.items():
            def rhs(q):
                return sum(w*(cost(s, d, h, p)+b[step(s, q, d)]) for d, w in true)
            assert rho+b[s] == rhs(z)
            if verify:
                assert rho+b[s] == min(rhs(q) for q in range(2*k-sum(s)+1))
        return rho

    deployed, optimum = average(fitted, False), average(truth, True)
    def cdf(law, x):
        return sum(w for d, w in law if d <= x)
    w1 = sum(abs(cdf(true, x)-cdf(model, x)) for x in range(k))
    osc = omega(true, model)
    charge = (1-beta)*(p+h)*2*k
    bound = (p+2*h)*osc+charge
    assert 0 < deployed-optimum <= bound < (p+2*h)*w1+charge
    return {"true_average_optimum": str(optimum), "deployment_average": str(deployed),
            "excess": str(deployed-optimum), "omega": str(osc), "w1": str(w1),
            "certificate": str(bound), "w1_certificate": str((p+2*h)*w1+charge)}


def run():
    half = ((0, F(1, 2)), (1, F(1, 2)))
    skew = ((0, F(1, 4)), (1, F(3, 4)))
    tri = ((0, F(1, 5)), (1, F(1, 2)), (2, F(3, 10)))
    cases = [
        (1, 1, half, 1, 1, F(3, 4)),
        (1, 2, tri, 2, 3, F(9, 10)),
        (2, 1, half, 1, 3, F(31, 32)),
        (2, 2, tri, 1, 4, F(49, 50)),
        (3, 1, skew, 3, 5, F(15, 16)),
    ]
    out = []
    cases = [(*params, None) for params in cases] + [
        (2, 2, tri, 1, 4, F(49, 50), 3),
        (2, 1, half, 1, 3, F(31, 32), 1),
    ]
    for L, k, model, h, p, beta, cap in cases:
        v, pol, passes, ties = solve(L, k, model, h, p, beta, position_cap=cap)
        assert set(d for d, w in model) == set(range(k+1))
        stats = audit_table(pol, k)
        stats.update(lead=L, grid_max=k, grid_states=len(pol), tied_states=ties, position_cap=cap,
                     policy_evaluations=passes, discounted_zero=str(v[(0,)*L]))
        if L == k == 1:
            assert ties > 0 and pol[(0,)] == 0
        if L == 2 and k == 1 and cap is None:
            # Independent match against the explicit minimax optimizer.
            assert all(order == max(0, min(1-s[1], 2-sum(s))) for s, order in pol.items())
        if L <= 2:
            stats["finer_bellman_checks"] = fine_retest(L, k, model, h, p, beta, v, pol)
            true = ((0, F(2, 7)), (k, F(1, 7)), (2*k, F(4, 7)))
            stats["independent_horizon"] = transfer(L, k, h, p, model, beta, pol, 2, true, 9)
        out.append(stats)
    return {"cases": out, "interlaced": interlaced()}


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    print(json.dumps(run(), indent=2, sort_keys=True))

