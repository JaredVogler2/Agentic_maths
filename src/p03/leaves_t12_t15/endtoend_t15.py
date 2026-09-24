"""End-to-end SAT check of the t=15 leaf, independent of the hand proof's case analysis.

G on 19 vertices: R' on 0..12, z1 = 13, z2 = 14 (H = K2 v R' fixed), w = 15, I = {16, 17, 18} independent.
Unknowns: all edges between {w} u I and V(H), and the three edges w-i.
Constraints (each is a necessary condition for a 10-critical, K9-free, biplanar G in the t=15 leaf):
  * d(w) >= 9, d(i) >= 9 (i in I), e(G) <= 102                         [delta >= 9, (F1)]
  * optional (--degQ): d(v) >= 9 for v in V(H)
  * no K9: no vertex of {w} u I complete to an 8-clique of H, no adjacent pair (w, i) complete to a 7-clique of H
  * (P1) i !~ z  =>  i ~ w and w !~ z;   (P2) w !~ z  =>  some i ~ w with i !~ z     [fact (a)]
  * for EVERY 9-colouring psi of H (all of them are enumerated: {z1}, {z2} + a 7-colouring of R') and every colour
    class k offered to w: either w sees class k, or some i in I sees all nine classes (w counted in class k).
    This is the exact condition "psi + (w -> k) does not extend to I", so it holds in every non-9-colourable G.
UNSAT therefore proves that no G exists for the given base.  Uses CaDiCaL (pysat); optional DRAT proof checked by
drat-trim.
"""
import itertools, sys, time, os, subprocess, argparse
from pysat.formula import IDPool, CNF
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lemmas_t15 import dg7, adjacency, partitions, cliques

DRAT = os.environ.get('DRAT_TRIM', 'drat-trim')


def blowup_complement(sizes):
    """complement of the C5 blow-up with cyclic part sizes `sizes` (parts consecutive in 0..12)."""
    parts, v = [], 0
    for s in sizes: parts.append(list(range(v, v + s))); v += s
    E = set()
    for a, b in itertools.combinations(range(13), 2):
        pa = next(j for j, P in enumerate(parts) if a in P); pb = next(j for j, P in enumerate(parts) if b in P)
        if (pb - pa) % 5 in (1, 4): continue          # complement edge (consecutive parts) -> non-edge of R'
        E.add((a, b))
    return E


def build_cnf(ER, emax=102, degQ=False, k9=True, fact_a=True, lex=True, case=None):
    V = list(range(15)); w = 15; I = [16, 17, 18]; Z = [13, 14]
    EH = set(ER)
    for z in Z:
        for v in range(13): EH.add((v, z))
    EH.add((13, 14))
    AH = adjacency(V, EH)
    pool = IDPool(); x = {}
    for a in [w] + I:
        for v in V: x[(a, v)] = pool.id(('x', a, v))
    for i in I: x[(w, i)] = pool.id(('x', w, i))
    cnf = CNF()
    def card(lits, k, kind):
        if kind == 'ge' and k <= 0: return
        f = {'ge': CardEnc.atleast, 'le': CardEnc.atmost}[kind]
        cnf.extend(f(lits=lits, bound=k, vpool=pool, encoding=EncType.totalizer).clauses)
    card([x[(w, v)] for v in V] + [x[(w, i)] for i in I], 9, 'ge')
    for i in I: card([x[(i, v)] for v in V] + [x[(w, i)]], 9, 'ge')
    card(list(x.values()), emax - len(EH), 'le')
    if case is not None:   # force a = sum_i (d(i)-9) and b = d_{G-I}(w) - 6 exactly
        ca, cb = case
        cnf.extend(CardEnc.equals(lits=[x[(i, v)] for i in I for v in V] + [x[(w, i)] for i in I], bound=27 + ca,
                                  vpool=pool, encoding=EncType.totalizer).clauses)
        cnf.extend(CardEnc.equals(lits=[x[(w, v)] for v in V], bound=6 + cb, vpool=pool,
                                  encoding=EncType.totalizer).clauses)
    if degQ:
        for v in V: card([x[(a, v)] for a in [w] + I], 9 - len(AH[v]), 'ge')
    if k9:
        for C in cliques(V, AH, 8):
            for a in [w] + I: cnf.append([-x[(a, v)] for v in C])
        for C in cliques(V, AH, 7):
            for i in I: cnf.append([-x[(w, i)]] + [-x[(w, v)] for v in C] + [-x[(i, v)] for v in C])
    if fact_a:
        for z in Z:
            for i in I:
                cnf.append([x[(i, z)], x[(w, i)]]); cnf.append([x[(i, z)], -x[(w, z)]])       # (P1)
            ts = []
            for i in I:
                t = pool.id(('t', i, z)); ts.append(t)
                cnf.append([-t, x[(w, i)]]); cnf.append([-t, -x[(i, z)]])
            cnf.append([x[(w, z)]] + ts)                                                        # (P2)
    if lex:   # I-vertices are interchangeable in every constraint: sort their rows lexicographically (sound)
        rows = [[x[(w, i)]] + [x[(i, v)] for v in V] for i in I]
        for r1, r2 in ((rows[0], rows[1]), (rows[1], rows[2])):
            eq_prev = None
            for k, (a, b) in enumerate(zip(r1, r2)):
                e = pool.id(('eq', id(r1), k))
                if eq_prev is None:
                    cnf.append([a, -b]); cnf.extend([[-e, -a, b], [-e, a, -b]])
                else:
                    cnf.append([-eq_prev, a, -b]); cnf.extend([[-e, eq_prev], [-e, -a, b], [-e, a, -b]])
                eq_prev = e
    # all 9-colourings of H
    AR = adjacency(list(range(13)), ER)
    cols = [P + (frozenset([13]), frozenset([14])) for P in partitions(list(range(13)), AR, 7)]
    assert all(len(P) == 9 for P in cols)
    for P in cols:       # each is a proper colouring of H (z's are singletons, R'-classes independent)
        for C in P: assert not any(AH[u] & C for u in C)
    ycache = {}
    def y(a, C):
        key = (a, C)
        if key not in ycache:
            ycache[key] = pool.id(('y', a, tuple(sorted(C))))
            cnf.append([-ycache[key]] + [x[(a, v)] for v in C])
        return ycache[key]
    for t, P in enumerate(cols):
        for k, Ck in enumerate(P):
            clause = [y(w, Ck)]
            for i in I:
                b = pool.id(('b', t, k, i)); clause.append(b)
                cnf.append([-b, y(i, Ck), x[(w, i)]])
                for j, Cj in enumerate(P):
                    if j != k: cnf.append([-b, y(i, Cj)])
            cnf.append(clause)
    return cnf, len(cols), len(EH)


def solve(cnf, proof_base=None):
    if proof_base is None:
        with Solver(name='cadical195', bootstrap_with=cnf.clauses) as s:
            r = s.solve(); return r, None
    cnf.to_file(proof_base + '.cnf')
    with Solver(name='glucose4', bootstrap_with=cnf.clauses, with_proof=True) as s:
        r = s.solve()
        if r: return r, None
        with open(proof_base + '.drup', 'w') as f:
            for line in s.get_proof(): f.write(line + '\n')
    out = subprocess.run([DRAT, proof_base + '.cnf', proof_base + '.drup'], capture_output=True, text=True, timeout=170)
    v = [l for l in out.stdout.split('\n') if l.startswith('s ')]
    return r, v


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', default='dg7')           # dg7 | dg7e | blowup
    ap.add_argument('--m', type=int, default=1)
    ap.add_argument('--e', type=int, nargs=2, default=None)
    ap.add_argument('--sizes', type=int, nargs=5, default=None)
    ap.add_argument('--degQ', action='store_true'); ap.add_argument('--noK9', action='store_true')
    ap.add_argument('--nofacta', action='store_true'); ap.add_argument('--proof', default=None)
    ap.add_argument('--nolex', action='store_true')
    ap.add_argument('--emax', type=int, default=102); ap.add_argument('--case', type=int, nargs=2, default=None)
    ar = ap.parse_args()
    t0 = time.time()
    if ar.base == 'dg7':
        ER, _ = dg7(ar.m); tag = f'DG7_m{ar.m}'
    elif ar.base == 'dg7e':
        ER, _ = dg7(ar.m); ER = set(ER) | {tuple(sorted(ar.e))}; tag = f'DG7_m{ar.m}+{tuple(ar.e)}'
    else:
        ER = blowup_complement(ar.sizes); tag = f'blowup{tuple(ar.sizes)}'
    cnf, ncol, eH = build_cnf(ER, emax=ar.emax, degQ=ar.degQ, k9=not ar.noK9, fact_a=not ar.nofacta, lex=not ar.nolex,
                              case=tuple(ar.case) if ar.case else None)
    t1 = time.time()
    r, v = solve(cnf, ar.proof)
    print(f'{tag}: e(H)={eH}, {ncol} colourings of H, {len(cnf.clauses)} clauses, '
          f'case(a,b)={ar.case} emax={ar.emax} degQ={ar.degQ} K9={not ar.noK9} fact_a={not ar.nofacta}: '
          f'{"SAT" if r else "UNSAT"}'
          + (f' drat-trim {v}' if v else '') + f' (build {t1-t0:.1f}s, solve {time.time()-t1:.1f}s, lex={not ar.nolex})', flush=True)
