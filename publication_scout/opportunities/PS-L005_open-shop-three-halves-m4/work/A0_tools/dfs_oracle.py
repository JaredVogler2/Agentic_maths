"""Oracle 2 (independent of CP-SAT): exact decision procedure "is there a schedule with makespan <= T?"

Pure Python. Enumerates semi-active schedules: operations are placed in order of non-decreasing start time,
each at start = max(machine ready time, job ready time). Every semi-active schedule is generated this way
(replay a schedule in start-time order), and every instance has an optimal semi-active schedule, so the
search is complete. Zero-length operations are irrelevant and dropped.
Pruning: for every machine/job, ready time + remaining work must be <= T. Memoisation on the state
(set of placed ops, machine ready vector, job ready vector, last start) avoids repeated subtrees.
Only used on small instances.
"""
import sys

sys.setrecursionlimit(10000)


def feasible(P, T, node_limit=5_000_000, want_schedule=False):
    m, n = len(P), len(P[0])
    ops = [(i, j, P[i][j]) for i in range(m) for j in range(n) if P[i][j] > 0]
    K = len(ops)
    mrem = [sum(P[i]) for i in range(m)]
    jrem = [sum(P[i][j] for i in range(m)) for j in range(n)]
    if max(mrem + jrem + [0]) > T:
        return (False, None) if want_schedule else False
    mready = [0] * m
    jready = [0] * n
    seen = set()
    nodes = [0]
    sched = {}

    def rec(mask, last):
        nodes[0] += 1
        if nodes[0] > node_limit:
            raise RuntimeError("node limit")
        if mask == (1 << K) - 1:
            return True
        key = (mask, tuple(mready), tuple(jready), last)
        if key in seen:
            return False
        for k in range(K):
            if mask >> k & 1:
                continue
            i, j, p = ops[k]
            s = max(mready[i], jready[j])
            if s < last:
                continue
            e = s + p
            if e > T:
                continue
            # place
            om, oj = mready[i], jready[j]
            mready[i] = e
            jready[j] = e
            mrem[i] -= p
            jrem[j] -= p
            ok = True
            # bound: every machine / job must finish its remaining work by T, starting no earlier than s
            for a in range(m):
                if mrem[a] and max(mready[a], s) + mrem[a] > T:
                    ok = False
                    break
            if ok:
                for b in range(n):
                    if jrem[b] and max(jready[b], s) + jrem[b] > T:
                        ok = False
                        break
            if ok and rec(mask | (1 << k), s):
                sched[(i, j)] = s
                mready[i], jready[j] = om, oj
                mrem[i] += p
                jrem[j] += p
                return True
            mready[i], jready[j] = om, oj
            mrem[i] += p
            jrem[j] += p
        seen.add(key)
        return False

    res = rec(0, 0)
    if want_schedule:
        return res, (dict(sched) if res else None)
    return res


def optimum(P, want_schedule=False):
    loads = [sum(r) for r in P]
    lens = [sum(P[i][j] for i in range(len(P))) for j in range(len(P[0]))]
    T = max(loads + lens)
    while True:
        ok, sc = feasible(P, T, want_schedule=True)
        if ok:
            return (T, sc) if want_schedule else T
        T += 1
