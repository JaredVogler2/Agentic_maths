#!/usr/bin/env python3
"""PS-L040 pilot: LP polish of a 3-player instance on a fixed topology.
Fix (i) the target equilibrium N (best NE of the start instance), (ii) an optimal profile O, and (iii) for every other
profile P either 'cost(P) >= cost(N)' or one improving deviation (i, Q) that is valid at the start weights.
With these choices fixed, max cost(N) s.t. cost(O) = 1, cost(P) >= 1 for all P, N is a NE, and the chosen condition for
every P (deviation constraints with margin delta) is a linear program in the edge costs. Iterate: re-derive the choices at
the new weights, re-solve. delta -> 0 gives the local supremum; delta > 0 gives an instance whose PoS is attained.
Usage: python3 pos_lp_polish.py instance.json delta_as_fraction"""
import sys, json, itertools
from fractions import Fraction
import numpy as np
from scipy.optimize import linprog
from pos_exact import analyze, simple_paths, ekey
import networkx as nx


def profile_data(E, S, prof):
    cnt = np.zeros(len(E))
    for p in prof:
        for e in p:
            cnt[E.index(e)] += 1
    return cnt


def polish(J, delta, rounds=6):
    players = [tuple(p) for p in J['players']]
    E = [ekey(*k.split('|')) for k in J['edges']]
    w = np.array([float(Fraction(v)) for v in J['edges'].values()])
    w /= w.sum()
    G = nx.Graph(); G.add_edges_from(E)
    S = [simple_paths(G, s, t) for s, t in players]
    profs = list(itertools.product(*S))
    m = len(E)
    def used(prof):
        c = profile_data(E, S, prof); return c
    CNT = [used(P) for P in profs]
    def ind(p):
        v = np.zeros(m)
        for e in p: v[E.index(e)] = 1
        return v
    val = None
    for it in range(rounds):
        # evaluate current weights exactly-ish (float) to pick N, O and the choices
        costs = np.array([(c > 0) @ w for c in CNT])
        def is_ne(k):
            c = CNT[k]
            for i, p in enumerate(profs[k]):
                own = sum(w[E.index(e)] / c[E.index(e)] for e in p)
                for q in S[i]:
                    base = c - ind(p)
                    dev = sum(w[E.index(e)] / (base[E.index(e)] + 1) for e in q)
                    if dev < own - 1e-12: return False
            return True
        ne = [k for k in range(len(profs)) if is_ne(k)]
        kN = min(ne, key=lambda k: costs[k]); kO = int(np.argmin(costs))
        A_ub, b_ub = [], []
        # cost(P) >= cost(O) for all P  ->  cost(O) - cost(P) <= 0 ; with cost(O) = 1 as equality
        uO = (CNT[kO] > 0).astype(float)
        for k in range(len(profs)):
            A_ub.append(uO - (CNT[k] > 0)); b_ub.append(0.0)
        # N is a NE: own_i(N) - dev_i(Q, N) <= 0
        cN = CNT[kN]
        for i, p in enumerate(profs[kN]):
            ownv = np.array([(1.0 / cN[j] if E[j] in p else 0.0) for j in range(m)])
            for q in S[i]:
                base = cN - ind(p)
                devv = np.array([(1.0 / (base[j] + 1) if E[j] in q else 0.0) for j in range(m)])
                A_ub.append(ownv - devv); b_ub.append(0.0)
        uN = (cN > 0).astype(float)
        nchoice = 0
        for k in range(len(profs)):
            if k == kN: continue
            if costs[k] >= costs[kN] - 1e-12:
                A_ub.append(uN - (CNT[k] > 0)); b_ub.append(0.0)   # cost(N) <= cost(P)
                continue
            # pick the deviation with the largest relative improvement at current w
            c = CNT[k]; best = None
            for i, p in enumerate(profs[k]):
                ownv = np.array([(1.0 / c[j] if E[j] in p else 0.0) for j in range(m)])
                for q in S[i]:
                    base = c - ind(p)
                    devv = np.array([(1.0 / (base[j] + 1) if E[j] in q else 0.0) for j in range(m)])
                    gain = (ownv - devv) @ w
                    if best is None or gain > best[0]: best = (gain, devv - ownv)
            assert best[0] > 0, 'a cheaper profile is an equilibrium: inconsistent start'
            A_ub.append(best[1]); b_ub.append(-float(delta))           # dev - own <= -delta
            nchoice += 1
        res = linprog(-uN, A_ub=np.array(A_ub), b_ub=np.array(b_ub), A_eq=np.array([uO]), b_eq=np.array([1.0]),
                      bounds=[(0, None)] * m, method='highs')
        assert res.status == 0, res.message
        w = res.x / res.x.sum()
        val = -res.fun
        print(f'round {it}: LP value (cost(N)/cost(O)) = {val:.7f}; deviation constraints {nchoice}')
    return w, E, players


if __name__ == '__main__':
    J = json.load(open(sys.argv[1])); delta = Fraction(sys.argv[2])
    w, E, players = polish(J, float(delta))
    for scale in (10**5, 10**6):
        wi = {E[i]: max(1, int(round(w[i] * scale))) for i in range(len(E))}
        r = analyze(wi, players)
        print(f'integer instance at scale {scale}:', {f'{u}-{v}': c for (u, v), c in wi.items()})
        print('   exact PoS =', r['PoS'], '=', float(r['PoS']), '#NE', r['n_NE'])
        json.dump({'players': players, 'edges': {f'{u}|{v}': c for (u, v), c in wi.items()}, 'PoS': str(r['PoS'])},
                  open(f'instance_lp_polish_scale{scale}.json', 'w'), indent=1)
