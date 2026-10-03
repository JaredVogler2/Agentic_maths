#!/usr/bin/env python3
"""check3.py -- third independent exact checker for k-player undirected Shapley (fair cost sharing) network design games
(PS-A03).  Standard library only; it shares no code with the search code or with the two pilot checkers.

Model (Disser-Feldmann-Klimm-Mihalak, TCS 562 (2015), Sec. 1): undirected simple graph, edge costs c_e > 0, player i
chooses a simple s_i-t_i path; a profile is a pure Nash equilibrium (NE) if no player has a *strictly* cheaper simple path
given the other players' paths (fair share c_e / n_e).  PoS = min NE social cost / OPT.

Algorithms (chosen to differ from pilot pos_exact.py [networkx paths, enumeration of all deviations, OPT = min over
profiles, Fractions] and pilot verify_independent.py [recursive DFS paths, Dijkstra best responses, OPT by brute force over
all edge subsets, Fractions]):
  * arithmetic: exact integers.  All costs are multiplied by L = lcm(cost denominators) * lcm(1..k), so every fair share
    and every Rosenthal-potential term is an integer (divisibility is asserted, not assumed);
  * simple paths: breadth-first extension of partial paths (end vertex, visited-vertex mask, edge mask); the number of
    paths per player is cross-checked by an independent counting DP over (visited set, end vertex) states;
  * OPT: Dreyfus-Wagner Steiner-tree DP over subsets of terminals (Floyd-Warshall distances), minimised over all set
    partitions of the players (a minimum Steiner forest is a disjoint union of Steiner trees, one per group of pairs);
    cross-checked against the minimum social cost over all profiles;
  * Nash condition: Bellman-Ford-Moore shortest path with weights L*c_e / (n_e^{-i} + 1); the best-response value depends
    only on the other players' paths and is cached per (player, opponents' paths).  With positive weights a shortest
    walk is a simple path, so "dist < own share" <=> a strictly improving simple-path deviation exists.

Usage:  python3 check3.py instance.json [more.json ...]      (JSON: players [[s,t],..], edges {"u|v": cost}, PoS "a/b")
Exit code 0 iff every instance is well formed and its exact PoS equals the claimed "PoS" field (if present).
"""
import sys
import json
import itertools
from fractions import Fraction
from math import gcd


class InstanceError(ValueError):
    pass


def _lcm(a, b):
    return a * b // gcd(a, b)


def parse_instance(J):
    """Validate and index an instance dict.  Returns (V, E, costs(Fraction), players as vertex-index pairs)."""
    if 'players' not in J or 'edges' not in J:
        raise InstanceError('missing players/edges')
    V, idx, E, costs, seen = [], {}, [], [], set()
    for key, val in J['edges'].items():
        parts = key.split('|')
        if len(parts) != 2:
            raise InstanceError(f'bad edge key {key!r}')
        u, v = parts
        if u == v:
            raise InstanceError(f'self-loop {key!r}')
        c = Fraction(str(val)) if not isinstance(val, (int, Fraction)) else Fraction(val)
        if c <= 0:
            raise InstanceError(f'non-positive cost on {key!r}: {val}')
        for x in (u, v):
            if x not in idx:
                idx[x] = len(V)
                V.append(x)
        a, b = idx[u], idx[v]
        if (min(a, b), max(a, b)) in seen:
            raise InstanceError(f'parallel edge {key!r}')
        seen.add((min(a, b), max(a, b)))
        E.append((a, b))
        costs.append(c)
    players = []
    for p in J['players']:
        if len(p) != 2:
            raise InstanceError(f'bad player {p!r}')
        s, t = p
        if s not in idx or t not in idx:
            raise InstanceError(f'player terminal not in graph: {p!r}')
        if s == t:
            raise InstanceError(f'player with s = t: {p!r}')
        players.append((idx[s], idx[t]))
    if not players:
        raise InstanceError('no players')
    return V, E, costs, players


def enumerate_paths_bfs(n, adj, s, t):
    """All simple s-t paths as edge bitmasks, by breadth-first extension of partial paths."""
    out = []
    frontier = [(s, 1 << s, 0)]
    while frontier:
        nxt = []
        for (v, vmask, emask) in frontier:
            for (w, ei) in adj[v]:
                if vmask >> w & 1:
                    continue
                if w == t:
                    out.append(emask | (1 << ei))
                else:
                    nxt.append((w, vmask | (1 << w), emask | (1 << ei)))
        frontier = nxt
    return out


def count_paths_dp(n, adj, s, t):
    """Number of simple s-t paths by DP over (visited-set, end-vertex); independent of the enumerator."""
    cnt = {(1 << s, s): 1}
    total = 0
    for size in range(1, n + 1):
        layer = [(k, c) for k, c in cnt.items() if bin(k[0]).count('1') == size]
        for (mask, v), c in layer:
            if v == t:
                total += c
                continue            # a simple s-t path stops at t
            for (w, _ei) in adj[v]:
                if not mask >> w & 1:
                    key = (mask | (1 << w), w)
                    cnt[key] = cnt.get(key, 0) + c
    return total


def floyd_warshall(n, E, C):
    INF = None
    d = [[INF] * n for _ in range(n)]
    for v in range(n):
        d[v][v] = 0
    for (a, b), c in zip(E, C):
        if d[a][b] is None or c < d[a][b]:
            d[a][b] = d[b][a] = c
    for m in range(n):
        for i in range(n):
            if d[i][m] is None:
                continue
            for j in range(n):
                if d[m][j] is None:
                    continue
                x = d[i][m] + d[m][j]
                if d[i][j] is None or x < d[i][j]:
                    d[i][j] = x
    return d


def steiner_tree_costs(n, dist, terms):
    """Dreyfus-Wagner: ST[D] = min cost of a tree spanning terminal subset D (bitmask over `terms`)."""
    T = len(terms)
    S = {}
    for j, x in enumerate(terms):
        S[1 << j] = [dist[x][v] for v in range(n)]
    for D in range(1, 1 << T):
        if D & (D - 1) == 0:
            continue
        merge = [None] * n
        sub = (D - 1) & D
        while sub:
            other = D ^ sub
            if sub < other:          # each unordered split once
                A, B = S[sub], S[other]
                for u in range(n):
                    if A[u] is None or B[u] is None:
                        continue
                    x = A[u] + B[u]
                    if merge[u] is None or x < merge[u]:
                        merge[u] = x
            sub = (sub - 1) & D
        row = [None] * n
        for v in range(n):
            best = None
            for u in range(n):
                if merge[u] is None or dist[v][u] is None:
                    continue
                x = dist[v][u] + merge[u]
                if best is None or x < best:
                    best = x
            row[v] = best
        S[D] = row
    ST = {}
    for D in range(1, 1 << T):
        if D & (D - 1) == 0:
            ST[D] = 0
        else:
            j = (D & -D).bit_length() - 1        # lowest terminal in D
            ST[D] = S[D ^ (1 << j)][terms[j]]
    return ST


def set_partitions(items):
    if not items:
        yield []
        return
    first, rest = items[0], items[1:]
    for part in set_partitions(rest):
        for i in range(len(part)):
            yield part[:i] + [[first] + part[i]] + part[i + 1:]
        yield [[first]] + part


def steiner_forest_opt(n, E, C, players):
    dist = floyd_warshall(n, E, C)
    terms = sorted({x for p in players for x in p})
    tpos = {x: j for j, x in enumerate(terms)}
    ST = steiner_tree_costs(n, dist, terms)
    best = None
    for part in set_partitions(list(range(len(players)))):
        tot = 0
        for block in part:
            D = 0
            for i in block:
                D |= (1 << tpos[players[i][0]]) | (1 << tpos[players[i][1]])
            if ST[D] is None:
                tot = None
                break
            tot += ST[D]
        if tot is not None and (best is None or tot < best):
            best = tot
    return best


def bellman_ford(n, E, W, s, t):
    d = [None] * n
    d[s] = 0
    for _ in range(n - 1):
        changed = False
        for (a, b), w in zip(E, W):
            if d[a] is not None and (d[b] is None or d[a] + w < d[b]):
                d[b] = d[a] + w
                changed = True
            if d[b] is not None and (d[a] is None or d[b] + w < d[a]):
                d[a] = d[b] + w
                changed = True
        if not changed:
            break
    return d[t]


def check(J, want_potential=True):
    V, E, costs, players = parse_instance(J)
    n, m, k = len(V), len(E), len(players)
    Lden = 1
    for c in costs:
        Lden = _lcm(Lden, c.denominator)
    Lk = 1
    for j in range(1, k + 1):
        Lk = _lcm(Lk, j)
    L = Lden * Lk               # every c_e * L is an integer divisible by 1..k
    C = []
    for c in costs:
        x = c * L
        assert x.denominator == 1
        C.append(int(x))
    for c in C:
        for j in range(1, k + 1):
            assert c % j == 0
    adj = [[] for _ in range(n)]
    for ei, (a, b) in enumerate(E):
        adj[a].append((b, ei))
        adj[b].append((a, ei))
    paths = []
    for (s, t) in players:
        P = enumerate_paths_bfs(n, adj, s, t)
        if len(set(P)) != len(P):
            raise AssertionError('duplicate path in enumeration')
        if len(P) != count_paths_dp(n, adj, s, t):
            raise AssertionError('path enumeration disagrees with the counting DP')
        if not P:
            raise InstanceError(f'player {V[s]}-{V[t]} has no path')
        paths.append(P)
    pbits =[[[ei for ei in range(m) if p >> ei & 1] for p in P] for P in paths]
    Hn = [None] + [sum(Fraction(1, j) for j in range(1, r + 1)) for r in range(1, k + 1)]
    br_cache = {}
    n_profiles = 0
    min_cost = None
    ne = []                     # (cost, potential, index tuple)
    all_pot = []                # (potential, cost)
    for combo in itertools.product(*[range(len(P)) for P in paths]):
        n_profiles += 1
        load = [0] * m
        for i, a in enumerate(combo):
            for ei in pbits[i][a]:
                load[ei] += 1
        cost = sum(C[ei] for ei in range(m) if load[ei])
        if min_cost is None or cost < min_cost:
            min_cost = cost
        pot = None
        if want_potential:
            pot = sum(C[ei] * Hn[load[ei]] for ei in range(m) if load[ei])
            assert pot.denominator == 1
            pot = int(pot)
            all_pot.append((pot, cost))
        is_ne = True
        for i, a in enumerate(combo):
            own = 0
            for ei in pbits[i][a]:
                assert C[ei] % load[ei] == 0
                own += C[ei] // load[ei]
            key = (i,) + combo[:i] + combo[i + 1:]
            br = br_cache.get(key)
            if br is None:
                W = []
                for ei in range(m):
                    others = load[ei] - (1 if paths[i][a] >> ei & 1 else 0)
                    assert C[ei] % (others + 1) == 0
                    W.append(C[ei] // (others + 1))
                br = bellman_ford(n, E, W, players[i][0], players[i][1])
                br_cache[key] = br
            if br < own:
                is_ne = False
                break
        if is_ne:
            ne.append((cost, pot, combo))
    opt_scaled = steiner_forest_opt(n, E, C, players)
    if opt_scaled != min_cost:
        raise AssertionError(f'Dreyfus-Wagner OPT {opt_scaled} != min over profiles {min_cost}')
    if not ne:
        raise AssertionError('no pure NE found (impossible for a potential game)')
    best = min(ne)[0]
    worst = max(ne)[0]
    res = {
        'n_vertices': n, 'n_edges': m, 'paths_per_player': [len(P) for P in paths], 'n_profiles': n_profiles,
        'scale': L, 'OPT': Fraction(opt_scaled, L), 'n_NE': len(ne), 'best_NE': Fraction(best, L),
        'worst_NE': Fraction(worst, L), 'PoS': Fraction(best, opt_scaled), 'PoA': Fraction(worst, opt_scaled),
        'best_NE_edges': sorted(sorted(sorted((V[E[ei][0]], V[E[ei][1]])) for ei in range(m)
                                       if any(paths[i][c[i]] >> ei & 1 for i in range(k)))
                                for (cc, _p, c) in ne if cc == best)[:3],
    }
    if want_potential:
        pmin = min(p for p, _ in all_pot)
        pm_costs = [c for p, c in all_pot if p == pmin]
        res['POPoS'] = Fraction(min(pm_costs), opt_scaled)
        res['POPoA'] = Fraction(max(pm_costs), opt_scaled)
    return res


def main(argv):
    ok_all = True
    for path in argv:
        J = json.load(open(path))
        try:
            r = check(J)
        except InstanceError as ex:
            print(f'{path}: REJECTED ({ex})')
            ok_all = False
            continue
        claimed = J.get('PoS')
        agree = None if claimed is None else (Fraction(str(claimed)) == r['PoS'])
        print(f"{path}: n={r['n_vertices']} m={r['n_edges']} paths={r['paths_per_player']} profiles={r['n_profiles']} "
              f"OPT={r['OPT']} #NE={r['n_NE']} bestNE={r['best_NE']} PoS={r['PoS']} ~ {float(r['PoS']):.7f} "
              f"PoA={r['PoA']} POPoS={r['POPoS']} claimed={claimed} agree={agree}")
        if agree is False:
            ok_all = False
    return 0 if ok_all else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
