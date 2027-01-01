"""Exact small witness checks and an arithmetic sweep across limiting regimes."""
from collections import Counter
from itertools import product
from math import comb, isqrt
from pathlib import Path
from random import Random
import json

OUTPUT = Path(__file__).resolve().parents[1] / "evidence/sharing/regimes.json"


def parameters(m, q, D, P, g):
    u = m-g
    Q = q+(g+u-1)//u
    assert Q*m >= g*(Q+1)
    r = min(D//2, m//(3*(Q+1)))
    groups = min(g, m//(2*((Q+1)*D+P)))
    return Q, r, groups


def direct(m, q, D, P, g, kind, stats):
    Q, r, groups = parameters(m, q, D, P, g)
    if kind == "mixed":
        if r < 2:
            return
        sizes = [r]*(m//r)
        sizes[-1] += m%r
        active = [(sizes[0], 1), (sizes[1], r-1)]
        others = sizes[2:]
        common = P
        H = (Q+1)*(r-1)-Q
        goal = r
    else:
        if groups == 0:
            return
        goal = groups*D
        active = [(D, D)]*groups
        others = [min(D, m-goal-k) for k in range(0, m-goal, D)]
        common = 0
        H = P+(Q+1)*D
    # At most eight lost jobs are needed in this explicit vector sweep.
    if goal > 8:
        return
    assert max(others) <= D
    assert all(size <= D and 1 <= early <= size for size, early in active)
    C = (Q+1)*(m-goal) + common*sum(a>b for a, b in active)+P*len(others)
    static = len(active)*(common+H)+P*len(others)
    assert Q*m+static <= C
    assert (Q+1)*g+static <= C
    # Smallest late static price possible with a given total count omitted
    # from the pure late groups, by group-wise count optimization.
    price = {0: 0}
    for size in others:
        prev, price = price, {}
        for lost, val in prev.items():
            for i in range(min(size+1, goal-lost)):
                key = lost+i
                price[key] = min(price.get(key, C+1), val+P*(i<size))
    options = []
    for size, early in active:
        options.append([(e, l) for e in range(early+1) for l in range(size-early+1)])
    for omitted in product(*options):
        lost = goal-1-sum(e+l for e, l in omitted)
        if lost not in price:
            continue
        base = price[lost]+(Q+1)*(sum(others)-lost)
        # Maximize over every count of extending early users in each group.
        delta = {0: 0}
        for (size, early), (e, l) in zip(active, omitted):
            late = size-early-l
            prev, delta = delta, {}
            for used, val in prev.items():
                for returned in range(min(early-e, g-used)+1):
                    inc = ((Q+1)*(late+returned) + common*(late+returned > 0)
                           + H*(returned > 0))
                    k = used+returned
                    delta[k] = max(delta.get(k, 0), val+inc)
        assert base+max(delta.values()) > C
        stats["omission_profiles"] += 1
    stats[kind] += 1
    stats["represented_subsets"] += comb(m, goal-1)


def run():
    rng = Random(122121)
    profiles = Counter()
    for m in (14, 21, 32, 48, 64):
        for q, D, P, g in product((1, 2), (1, 2, 3, 4, 8, 12), (0, 1, 8, 81), (1, 2, 4, m//2)):
            for kind in ("mixed", "early"):
                direct(m, q, D, P, g, kind, profiles)
    scales = Counter()
    for j in range(30000):
        m = rng.randrange(2, 10**rng.randint(1, 9))
        q = rng.choice((1, 3, rng.randint(1, m)))
        D = rng.choice((1, rng.randint(1, m), min(8, m)))
        P = rng.choice((0, 1, m*m, rng.randint(0, m)))
        g = rng.choice((1, m-1, rng.randint(1, m-1)))
        Q, r, groups = parameters(m, q, D, P, g)
        c = (q+1)*D+P
        y_ceil = (m*D+c-1)//c
        root_ceil = 1+isqrt((g*D*D*m-1)//c)
        upper_scale = min(m-g, (m+q)//(q+1), D+min(y_ceil, root_ceil))
        lower = max(1, r, D*groups, isqrt(2*g*D*D*m//c)-4*g*D)
        assert 1 <= lower <= min(m-g, (m+q)//(q+1))
        assert upper_scale <= 1024*lower
        scales["integer_comparisons"] += 1
        scales["close_to_joint_limit"] += int(g == m-1)
        scales["square_root"] += int(m > 64*g*c)
        scales["floor_above_population"] += int(P > m)
    return dict(constructed=dict(profiles), arithmetic=dict(scales))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    assert run() == json.loads(OUTPUT.read_text())
    print("PASS all-parameter scale and mixed-group witnesses")
