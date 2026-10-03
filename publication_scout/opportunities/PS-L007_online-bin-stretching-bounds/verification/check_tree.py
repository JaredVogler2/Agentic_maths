#!/usr/bin/env python3
"""PS-L007 definition-level checker for Online Bin Stretching adversary trees (standard library only).

Definition checked (game G(m, S, T)): the adversary sends positive integer items; after every item the multiset of
all items sent so far must fit into m bins of capacity S (offline feasibility). The online algorithm puts each item
into one of m bins and must keep every bin load <= T - 1. The adversary wins if some item cannot be placed.
A winning adversary strategy proves: every deterministic online algorithm has stretching factor >= T/S.

The tree file is NOT trusted: loads and items are recomputed along every edge from the root (all loads 0, no items).
For every node: x in [1, S]; items + x fits offline (checked here by a configuration-set DP, a different algorithm
from the solver's DFS); every bin the algorithm may legally use (load + x <= T-1) leads to a stored child whose
recomputed state matches; a node with no legal bin is a leaf (adversary wins there). Every reachable node is checked.
Also runs negative controls (mutated trees must be rejected).
"""
import sys, random

def parse(path):
    hdr = None; nodes = {}
    for line in open(path):
        line = line.strip()
        if not line: continue
        if line.startswith('#'):
            hdr = dict(kv.split('=') for kv in line[1:].split()); continue
        nid, loads, items, x, ch = line.split('|')
        children = {}
        if ch:
            for c in ch.split(';'):
                k, v = c.rsplit(':', 1)
                children[tuple(int(t) for t in k.split(','))] = int(v)
        nodes[int(nid)] = dict(loads=tuple(int(t) for t in loads.split(',')),
                               items=tuple(int(t) for t in items.split(',')) if items else (),
                               x=int(x), children=children)
    return int(hdr['m']), int(hdr['S']), int(hdr['T']), nodes

_fc = {}
def fits(items, m, S):
    """configuration-set DP: set of sorted offline bin-load vectors reachable by packing items one by one"""
    key = (tuple(sorted(items)), m, S)
    if key in _fc: return _fc[key]
    if sum(items) > m * S:
        _fc[key] = False; return False
    confs = {tuple([0] * m)}
    for it in sorted(items, reverse=True):
        new = set()
        for c in confs:
            for i in range(m):
                if c[i] + it <= S:
                    l = list(c); l[i] += it; new.add(tuple(sorted(l)))
        confs = new
        if not confs: break
    _fc[key] = bool(confs)
    return _fc[key]

def check(m, S, T, nodes, verbose=True):
    """returns (ok, message, stats)"""
    if 0 not in nodes: return False, 'no root', {}
    stack = [(0, tuple([0] * m), ())]
    seen = {}
    n_checks = 0; leaves = 0; edges = 0
    while stack:
        nid, loads, items = stack.pop()
        if nid not in nodes: return False, f'missing node {nid}', {}
        nd = nodes[nid]
        st = (loads, tuple(sorted(items, reverse=True)))
        if nid in seen:
            if seen[nid] != st: return False, f'node {nid} reached with two different states', {}
            continue
        seen[nid] = st
        n_checks += 1
        if nd['loads'] != loads or tuple(nd['items']) != st[1]:
            return False, f'node {nid}: stored state differs from recomputed state', {}
        x = nd['x']
        if not (1 <= x <= S): return False, f'node {nid}: item {x} out of range', {}
        new_items = items + (x,)
        if not fits(new_items, m, S): return False, f'node {nid}: item {x} illegal (items do not fit offline)', {}
        expected = set()
        for i in range(m):
            if loads[i] + x <= T - 1:
                l = list(loads); l[i] += x
                expected.add(tuple(sorted(l, reverse=True)))
        if not expected:
            leaves += 1
            if nd['children']: return False, f'node {nid}: leaf with children', {}
            continue
        if set(nd['children'].keys()) != expected:
            return False, f'node {nid}: algorithm responses not exactly covered', {}
        for nl, cid in nd['children'].items():
            edges += 1
            stack.append((cid, nl, new_items))
    stats = dict(nodes_checked=n_checks, leaves=leaves, edges=edges)
    if n_checks == 0 or leaves == 0: return False, 'checked nothing', stats
    return True, 'VALID', stats

def main():
    path = sys.argv[1]
    m, S, T, nodes = parse(path)
    ok, msg, st = check(m, S, T, nodes)
    print(f'{path}: m={m} S={S} T={T} -> {msg} {st}')
    if not ok: sys.exit(1)
    # negative controls
    rng = random.Random(1)
    rejected = 0; trials = 0
    import copy
    # N1: raise T by one (more room for the algorithm) -> must be rejected
    trials += 1; ok1, msg1, _ = check(m, S, T + 1, nodes); rejected += (not ok1)
    print(f'  N1 T+1: {"rejected" if not ok1 else "ACCEPTED(BAD)"} ({msg1})')
    # N2: per-node mutations of the item size
    ids = sorted(nodes)
    for k in range(min(20, len(ids))):
        nid = rng.choice(ids); nd2 = copy.deepcopy(nodes)
        nd2[nid]['x'] = max(1, nd2[nid]['x'] - 1) if nd2[nid]['x'] > 1 else 2
        trials += 1; ok2, msg2, _ = check(m, S, T, nd2); rejected += (not ok2)
    # N3: delete one child edge
    internal = [i for i in ids if nodes[i]['children']]
    for k in range(min(20, len(internal))):
        nid = rng.choice(internal); nd2 = copy.deepcopy(nodes)
        kk = rng.choice(sorted(nd2[nid]['children'])); del nd2[nid]['children'][kk]
        trials += 1; ok3, msg3, _ = check(m, S, T, nd2); rejected += (not ok3)
    # N4: shrink capacity S by one (offline feasibility or item range must break somewhere)
    trials += 1; ok4, msg4, _ = check(m, S - 1, T, nodes); rejected += (not ok4)
    print(f'  N4 S-1: {"rejected" if not ok4 else "accepted"} ({msg4})')
    print(f'  negative controls: {rejected}/{trials} mutated trees rejected')
    if rejected != trials:
        print('  NOTE: some mutations accepted (a mutation can be harmless only if it still yields a valid strategy)')

if __name__ == '__main__':
    main()
