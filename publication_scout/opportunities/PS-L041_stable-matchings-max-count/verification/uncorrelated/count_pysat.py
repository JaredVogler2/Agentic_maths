"""Count stable matchings via an independent CNF encoding + PySAT enumeration with blocking clauses."""
import sys, time
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from sm_parse import parse, ranks

def build(n, mpref, wpref):
    pool = IDPool()
    x = lambda m, w: pool.id(('x', m, w))
    for m in range(n):
        for w in range(n):
            x(m, w)
    cls = []
    for m in range(n):
        enc = CardEnc.equals([x(m, w) for w in range(n)], 1, vpool=pool, encoding=EncType.pairwise)
        cls += enc.clauses
    for w in range(n):
        enc = CardEnc.equals([x(m, w) for m in range(n)], 1, vpool=pool, encoding=EncType.pairwise)
        cls += enc.clauses
    mr, wr = ranks(mpref), ranks(wpref)
    for m in range(n):
        for w in range(n):
            c = [x(m, w)]
            c += [x(m, w2) for w2 in range(n) if mr[m][w2] < mr[m][w]]   # m has someone he prefers to w
            c += [x(m2, w) for m2 in range(n) if wr[w][m2] < wr[w][m]]   # w has someone she prefers to m
            cls.append(c)
    return pool, x, cls

def count(n, mpref, wpref, collect=False, solver='cadical153'):
    pool, x, cls = build(n, mpref, wpref)
    xs = {(m, w): x(m, w) for m in range(n) for w in range(n)}
    cnt = 0; sols = []
    with Solver(name=solver, bootstrap_with=cls) as s:
        while s.solve():
            model = set(l for l in s.get_model() if l > 0)
            part = [None] * n
            for (m, w), v in xs.items():
                if v in model:
                    part[m] = w + 1
            cnt += 1
            if collect:
                sols.append(tuple(part))
            s.add_clause([-xs[(m, part[m] - 1)] for m in range(n)])
    return cnt, sols

if __name__ == '__main__':
    for p in sys.argv[1:]:
        n, mp, wp = parse(p)
        t = time.time(); c, _ = count(n, mp, wp)
        print(f"{p}\tn={n}\tpysat_count={c}\ttime={time.time()-t:.2f}s", flush=True)
