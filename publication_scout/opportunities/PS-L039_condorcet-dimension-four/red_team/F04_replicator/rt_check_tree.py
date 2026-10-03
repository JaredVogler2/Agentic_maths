#!/usr/bin/env python3
"""Red-team replicator for F04 (PS-L039). Written 2026-10-03 WITHOUT reading the discovery agent's
search2.py or verification/check_tree.py. Only the tree JSON node format was inspected.

Semantics derived from Geist (arXiv:1402.4303v2) Sec. 1: X is a Condorcet winning set (CWS) iff for every
y not in X, |{i : exists x in X with x R_i y}| > n/2.  For strict rankings the complement of
"exists x in X above y" is "y above every x in X", so X is NOT a CWS iff some y has
share(y above all of X) >= 1/2.  Dimension >= 4 (m >= 4) iff every 3-set W has a challenger c with
P_x(c,W) := x({s : c above all of W in s}) >= 1/2.  (CWS is upward closed, so no 1- or 2-set CWS either.)

Proof object checked here: every challenger map f extending the root assignment is covered by some
leaf; a cert leaf at path-map g refutes every f extending g via a nonnegative integer combination y of
  'p' rows (W,c) in g :  P_x(c,W) >= 1/2              (implied by f extending g)
  'a' rows (W)        :  sum_{c notin W} P_x(c,W) >= 1/2  (implied for every W by P_x(f(W),W) >= 1/2 and P >= 0)
with 2 * max_s sum_r y_r a_r(s) < sum_r y_r   (then no probability vector x satisfies all rows).
Iso leaf (target j, sigma): sound if pi(h_j) subset of g for pi in {sigma, sigma^-1}, and node j is
already established (fixpoint iteration, so cyclic references are never accepted).

Representation difference vs. a prefix-class / LP-row approach: here every ranking is a position vector
(numpy int array, all m! permutations), and the row indicator is pos[c] < min(pos[W]).  Arithmetic is
exact int64 with an explicit overflow guard.
"""
import itertools, json, sys
import numpy as np


def rankings(m):
    perms = np.array(list(itertools.permutations(range(m))), dtype=np.int64)  # perms[s][r] = candidate at rank r
    pos = np.empty_like(perms)
    for s in range(len(perms)):
        pos[s, perms[s]] = np.arange(m)
    return pos  # pos[s][c] = rank of candidate c in ranking s (0 = top)


class Checker:
    def __init__(self, m):
        self.m = m
        self.pos = rankings(m)
        self.N = len(self.pos)
        self.cache = {}

    def ind(self, c, W):
        key = (c, W)
        if key not in self.cache:
            mn = self.pos[:, list(W)].min(axis=1)
            self.cache[key] = (self.pos[:, c] < mn).astype(np.int64)
        return self.cache[key]

    def agg(self, W):
        key = ('a', W)
        if key not in self.cache:
            v = np.zeros(self.N, dtype=np.int64)
            for c in range(self.m):
                if c not in W:
                    v += self.ind(c, W)
            self.cache[key] = v
        return self.cache[key]

    def check_cert(self, cert, g):
        m = self.m
        tot = 0
        acc = np.zeros(self.N, dtype=np.int64)
        maxw = 0
        for row in cert:
            kind, W, c, y = row
            if not isinstance(y, int) or isinstance(y, bool) or y < 0:
                return False, 'bad weight %r' % (y,)
            W = tuple(sorted(W))
            if len(W) != 3 or len(set(W)) != 3 or not all(0 <= w < m for w in W):
                return False, 'bad W %r' % (W,)
            maxw = max(maxw, y)
            if kind == 'p':
                if not (0 <= c < m) or c in W:
                    return False, 'bad challenger'
                if g.get(W) != c:
                    return False, 'p-row (%r,%r) not in path map' % (W, c)
                acc += y * self.ind(c, W)
            elif kind == 'a':
                acc += y * self.agg(W)
            else:
                return False, 'bad kind'
            tot += y
        if maxw * len(cert) * m > 2 ** 60:
            return False, 'overflow guard'
        if tot <= 0:
            return False, 'zero certificate'
        mx = int(acc.max())
        return (2 * mx < tot), 'max=%d sum=%d' % (mx, tot)


def relabel(h, pi):
    return {tuple(sorted(pi[w] for w in W)): pi[c] for W, c in h.items()}


def verify(tree, verbose=True):
    m = tree['m']
    assert tree['k'] == 3
    ck = Checker(m)
    root_map = {}
    for W, c in tree['root_assign']:
        root_map[tuple(sorted(W))] = c
    # root assignment must be WLOG: only allowed form is a single ({0,1,2}->3)-type fixing
    assert root_map == {(0, 1, 2): 3}, root_map
    nodes = {}   # id -> (node, pathmap)
    errors = []
    stats = {'internal': 0, 'cert': 0, 'iso': 0, 'rankings_per_cert': ck.N}

    def walk(n, g):
        nid = n['id']
        if nid in nodes:
            errors.append('duplicate id %d' % nid)
        nodes[nid] = (n, dict(g))
        if 'children' in n:
            stats['internal'] += 1
            W = tuple(sorted(n['W']))
            if len(set(W)) != 3 or W in g:
                errors.append('node %d branches on assigned/bad W %r' % (nid, W))
            need = {c for c in range(m) if c not in W}
            have = {int(k) for k in n['children']}
            if have != need:
                errors.append('node %d incomplete branching %r vs %r' % (nid, have, need))
            for k, ch in n['children'].items():
                g2 = dict(g); g2[W] = int(k)
                walk(ch, g2)
        elif 'cert' in n:
            stats['cert'] += 1
        elif 'iso' in n:
            stats['iso'] += 1
        else:
            errors.append('node %d has no type' % nid)

    walk(tree['tree'], root_map)
    valid = {}
    # cert leaves
    for nid, (n, g) in nodes.items():
        if 'cert' in n:
            ok, msg = ck.check_cert(n['cert'], g)
            valid[nid] = ok
            if not ok:
                errors.append('cert %d failed: %s' % (nid, msg))
    # fixpoint for internal + iso
    changed = True
    while changed:
        changed = False
        for nid, (n, g) in nodes.items():
            if valid.get(nid):
                continue
            if 'children' in n:
                if all(valid.get(ch['id']) for ch in n['children'].values()):
                    valid[nid] = True; changed = True
            elif 'iso' in n:
                j = n['iso']
                if j in nodes and valid.get(j):
                    sigma = list(n['sigma'])
                    if sorted(sigma) != list(range(m)):
                        continue
                    inv = [0] * m
                    for a, b in enumerate(sigma):
                        inv[b] = a
                    hj = nodes[j][1]
                    for pi in (sigma, inv):
                        img = relabel(hj, pi)
                        if all(g.get(W) == c for W, c in img.items()):
                            valid[nid] = True; changed = True
                            break
    for nid, (n, g) in nodes.items():
        if not valid.get(nid):
            errors.append('node %d not established' % nid)
    ok = valid.get(tree['tree']['id'], False) and not errors
    if verbose:
        print('m=%d nodes=%d internal=%d cert=%d iso=%d rankings/cert=%d -> %s' % (
            m, len(nodes), stats['internal'], stats['cert'], stats['iso'], ck.N, 'ACCEPT' if ok else 'REJECT'))
        for e in errors[:5]:
            print('  ', e)
    return ok, stats


if __name__ == '__main__':
    for p in sys.argv[1:]:
        verify(json.load(open(p)))
