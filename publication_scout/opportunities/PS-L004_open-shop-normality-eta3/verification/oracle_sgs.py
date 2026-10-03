"""Exact normality oracle 3: definition-level exhaustive search, Python standard library only, no solver.

Written from verification/SPEC.md section 6.3. It decides whether an integer O3||Cmax instance has a feasible
schedule of makespan <= T = max(Lmax, dmax).

Search space (SPEC.md Lemma L2): orderings of the positive operations, each operation placed by the serial "append"
rule at  start = max(free time of its machine, free time of its job)  over the operations placed before it, and only
orderings whose start times are nondecreasing. L2 shows: a schedule of makespan <= T exists iff some such ordering
places every operation with start + p <= T.
Pruning (each valid for every completion of the current prefix, SPEC.md 6.3):
  P1 an operation may be appended only if its start >= t (t = start of the last placed operation) and start + p <= T;
  P2 machine bound: max(mfree_i, t) + (remaining load of machine i) <= T for every machine i;
  P3 job bound: max(jfree_j, t) + (remaining work of job j) <= T for every job j;
  P4 memo: a state (placed set, machine free times, job free times, t) that has failed once fails again.
normal(inst) -> (True, {(machine, job): start}) | (False, None) | (None, None) if the node budget is exhausted.
"""
import sys


def normal(inst, node_budget=50_000_000):
    T = max(max(sum(j[i] for j in inst) for i in range(3)), max(sum(j) for j in inst))
    ops = [(i, j, p) for j, job in enumerate(inst) for i, p in enumerate(job) if p > 0]
    nop = len(ops)
    nj = len(inst)
    full = (1 << nop) - 1
    failed = set()
    nodes = [0]
    order = []          # (op index, start) of the current prefix
    sys.setrecursionlimit(10000)

    def rec(placed, mfree, jfree, t, rem_m, rem_j):
        if placed == full:
            return True
        nodes[0] += 1
        if nodes[0] > node_budget:
            raise TimeoutError
        key = (placed, mfree, jfree, t)
        if key in failed:
            return False
        for i in range(3):                                   # P2
            if max(mfree[i], t) + rem_m[i] > T:
                failed.add(key)
                return False
        for j in range(nj):                                  # P3
            if rem_j[j] and max(jfree[j], t) + rem_j[j] > T:
                failed.add(key)
                return False
        for k in range(nop):
            if placed >> k & 1:
                continue
            i, j, p = ops[k]
            s = mfree[i] if mfree[i] > jfree[j] else jfree[j]
            if s < t or s + p > T:                           # P1
                continue
            mf = list(mfree); mf[i] = s + p
            jf = list(jfree); jf[j] = s + p
            rm = list(rem_m); rm[i] -= p
            rj = list(rem_j); rj[j] -= p
            order.append((k, s))
            if rec(placed | (1 << k), tuple(mf), tuple(jf), s, tuple(rm), tuple(rj)):
                return True
            order.pop()
        failed.add(key)
        return False

    rem_m = tuple(sum(j[i] for j in inst) for i in range(3))
    rem_j = tuple(sum(j) for j in inst)
    try:
        ok = rec(0, (0, 0, 0), (0,) * nj, 0, rem_m, rem_j)
    except TimeoutError:
        return None, None
    if not ok:
        return False, None
    return True, {(ops[k][0], ops[k][1]): s for k, s in order}


if __name__ == "__main__":
    from common import parse, check_schedule, target
    inst = parse(sys.argv[1])
    r, st = normal(inst)
    print(r, st if r is None or not r else check_schedule(inst, st, target(inst)))
