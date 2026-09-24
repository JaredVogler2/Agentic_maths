"""Sanity check of the encoding in endtoend_t15.py: when the K9 constraint is dropped, case (1,0,0) is SAT; extract
the model, rebuild G, and test 9-colourability with an independent backtracking colourer."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from endtoend_t15 import build_cnf
from lemmas_t15 import dg7, adjacency, partitions, cliques
from pysat.solvers import Solver

def is_colourable(n, E, k):
    A = adjacency(list(range(n)), E)
    order = sorted(range(n), key=lambda v: -len(A[v]))
    col = {}
    def rec(j):
        if j == n: return True
        v = order[j]; used = {col[u] for u in A[v] if u in col}
        for c in range(min(k, max(col.values(), default=-1) + 2)):
            if c not in used:
                col[v] = c
                if rec(j + 1): return True
                del col[v]
        return False
    return rec(0)

ER, _ = dg7(1)
import sys as _s
mode = _s.argv[1] if len(_s.argv) > 1 else 'noK9'
cnf, _, _ = (build_cnf(ER, k9=False, fact_a=False, case=(1, 0)) if mode == 'noK9' else build_cnf(ER, emax=int(mode), k9=True, fact_a=False))
with Solver(name='cadical195', bootstrap_with=cnf.clauses) as s:
    assert s.solve(); model = set(l for l in s.get_model() if l > 0)
# variables x were created first: ids 1..63 in order (a, v) for a in [w]+I, v in V, then (w, i)
E = set(ER)
for z in (13, 14):
    for v in range(13): E.add((v, z))
E.add((13, 14))
idx = 1
for a in [15, 16, 17, 18]:
    for v in range(15):
        if idx in model: E.add((v, a))
        idx += 1
for i in [16, 17, 18]:
    if idx in model: E.add((15, i))
    idx += 1
deg = [sum(1 for e in E if v in e) for v in range(19)]
A = adjacency(list(range(19)), E)
print('edges', len(E), 'deg w,I:', deg[15:], 'min deg', min(deg), 'omega>=9?', bool(cliques(list(range(19)), A, 9)))
print('N(w)=', sorted(A[15]), ' N(i)=', [sorted(A[i]) for i in (16, 17, 18)])
print('9-colourable:', is_colourable(19, E, 9))
