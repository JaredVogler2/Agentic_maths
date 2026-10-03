#!/usr/bin/env python3
"""Red-team checker for Online Bin Stretching adversary trees (written without reading verification/check_tree.py's
internals beyond its file format). Offline feasibility is decided by an ILP (OR-Tools CP-SAT, 1 worker): a third
feasibility method, different from the folder solver's DFS, its checker's sorted-config DP and rt_solve's array DP.

Only the structural information of the file is used: for each node the adversary item x and the child pointer for each
algorithm response (keyed by the sorted post-placement load vector). Stored loads/items are IGNORED (not trusted);
states are recomputed from the root (empty). Every node is visited with a full independent state; DAG nodes reached by
several paths are re-checked for every distinct path-state (no memo shortcut by node id).
"""
import sys, itertools, random, copy
from ortools.sat.python import cp_model

_memo = {}
def fits(items, m, S):
    key = (tuple(sorted(items)), m, S)
    if key in _memo: return _memo[key]
    if sum(items) > m * S or any(x > S for x in items):
        _memo[key] = False; return False
    md = cp_model.CpModel()
    a = [[md.NewBoolVar('') for _ in range(m)] for _ in items]
    for i in range(len(items)): md.AddExactlyOne(a[i])
    for j in range(m): md.Add(sum(items[i] * a[i][j] for i in range(len(items))) <= S)
    sv = cp_model.CpSolver(); sv.parameters.num_workers = 1; sv.parameters.max_time_in_seconds = 60
    st = sv.Solve(md)
    assert st in (cp_model.OPTIMAL, cp_model.FEASIBLE, cp_model.INFEASIBLE), 'solver undecided'
    _memo[key] = st != cp_model.INFEASIBLE
    return _memo[key]

def parse(path):
    hdr = {}; nodes = {}
    for line in open(path):
        line = line.strip()
        if not line: continue
        if line.startswith('#'):
            for kv in line[1:].split():
                k, v = kv.split('='); hdr[k] = v
            continue
        f = line.split('|')
        ch = {}
        if f[4]:
            for c in f[4].split(';'):
                k, v = c.rsplit(':', 1); ch[tuple(int(t) for t in k.split(','))] = int(v)
        nodes[int(f[0])] = (int(f[3]), ch)
    return int(hdr['m']), int(hdr['S']), int(hdr['T']), nodes

def check(m, S, T, nodes, root=0):
    if root not in nodes: return False, 'no root', 0, 0
    visited = set(); stack = [(root, (0,) * m, ())]; n = 0; leaves = 0
    while stack:
        nid, loads, items = stack.pop()
        key = (nid, loads, tuple(sorted(items)))
        if key in visited: continue
        visited.add(key); n += 1
        if nid not in nodes: return False, f'dangling pointer {nid}', n, leaves
        x, ch = nodes[nid]
        if not (1 <= x <= S): return False, f'node {nid}: item {x} out of [1,S]', n, leaves
        ni = items + (x,)
        if not fits(ni, m, S): return False, f'node {nid}: offline infeasible after item {x}', n, leaves
        resp = {}
        for i in range(m):
            if loads[i] + x <= T - 1:
                l = list(loads); l[i] += x; resp[tuple(sorted(l, reverse=True))] = True
        if not resp:
            leaves += 1
            if ch: return False, f'node {nid}: leaf has children', n, leaves
            continue
        for r in resp:
            if r not in ch: return False, f'node {nid}: response {r} uncovered', n, leaves
            stack.append((ch[r], r, ni))
        if set(ch) - set(resp): return False, f'node {nid}: spurious child keys', n, leaves
    if leaves == 0: return False, 'no leaves', n, leaves
    return True, 'VALID', n, leaves

def main():
    rng = random.Random(20261003)
    for path in sys.argv[1:]:
        m, S, T, nodes = parse(path)
        ok, msg, n, lv = check(m, S, T, nodes)
        print(f'{path}: m={m} S={S} T={T} (claims LB {T}/{S}) -> {msg}; path-states checked={n}, leaves={lv}, '
              f'distinct offline-feasibility ILPs so far={len(_memo)}')
        if not ok: continue
        # negative controls
        res = []
        res.append(('T+1', check(m, S, T + 1, nodes)[0]))
        res.append(('S-1', check(m, S - 1, T, nodes)[0]))
        ids = sorted(nodes)
        acc_mut = []
        for k in range(30):
            nid = rng.choice(ids); nd = copy.deepcopy(nodes); x, ch = nd[nid]
            kind = rng.choice(['inc', 'dec', 'del', 'redirect'])
            if kind == 'inc': nd[nid] = (x + 1, ch)
            elif kind == 'dec': nd[nid] = (x - 1, ch)
            elif kind == 'del' and ch:
                ch = dict(ch); del ch[rng.choice(sorted(ch))]; nd[nid] = (x, ch)
            elif kind == 'redirect' and ch:
                ch = dict(ch); kk = rng.choice(sorted(ch)); ch[kk] = rng.choice(ids); nd[nid] = (x, ch)
            else:
                nd[nid] = (x + 1, ch); kind = 'inc'
            okm = check(m, S, T, nd)[0]
            res.append((f'{kind}@{nid}', okm))
            if okm: acc_mut.append(f'{kind}@{nid}')
        rej = sum(1 for _, o in res if not o)
        print(f'  negative controls: {rej}/{len(res)} rejected; T+1 {"rejected" if not res[0][1] else "ACCEPTED"}, '
              f'S-1 {"rejected" if not res[1][1] else "ACCEPTED"}; accepted mutations (need inspection): {acc_mut}')

if __name__ == '__main__':
    main()
